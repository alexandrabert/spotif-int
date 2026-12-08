"""Normalisation du volume : tous les sons ramenés à -14 LUFS."""

import subprocess
from pathlib import Path

import pytest
from sqlmodel import Session

import core.db as db
import services.uploads as uploads
from models.models import Musique, StatutMusique
from services.audio_normalizer import TARGET_I, measure
from services.download_queue import _local_audio_path, _normalize, needs_normalize


def tone(path: Path, volume_db: float, seconds: int = 5) -> None:
    """Son de test : un « la » à `volume_db` dB, encodé en MP3."""
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"sine=frequency=440:duration={seconds}",
         "-af", f"volume={volume_db}dB", "-c:a", "libmp3lame", str(path)],
        check=True,
    )


def silence(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=d=2", "-c:a", "libmp3lame", str(path)],
        check=True,
    )


def new_song(audio_url: str, **kwargs) -> int:
    with Session(db.engine) as session:
        son = Musique(titre="Son à normaliser", organisation_id=2, uploader_id=1,
                      status=StatutMusique.VALIDEE, audio_url=audio_url, **kwargs)
        session.add(son)
        session.commit()
        return son.id


def run_normalize(son_id: int) -> Musique:
    with Session(db.engine) as session:
        _normalize(session, son_id)
    with Session(db.engine) as session:
        return session.get(Musique, son_id)


def test_son_trop_bas_remonte_a_14_lufs():
    tone(uploads.AUDIO_DIR / "trop-bas.mp3", -30)
    assert float(measure(uploads.AUDIO_DIR / "trop-bas.mp3")["input_i"]) < -25
    son = run_normalize(new_song("media/uploads/audio/trop-bas.mp3"))

    assert son.audio_normalise
    assert son.audio_url != "media/uploads/audio/trop-bas.mp3" and son.audio_url.endswith(".mp3")
    nouveau = uploads.AUDIO_DIR / Path(son.audio_url).name
    assert float(measure(nouveau)["input_i"]) == pytest.approx(TARGET_I, abs=1.0)
    assert not (uploads.AUDIO_DIR / "trop-bas.mp3").exists()  # l'ancien fichier est remplacé


def test_son_trop_fort_baisse_sans_saturer():
    tone(uploads.AUDIO_DIR / "trop-fort.mp3", 0)
    son = run_normalize(new_song("media/uploads/audio/trop-fort.mp3"))
    stats = measure(uploads.AUDIO_DIR / Path(son.audio_url).name)
    assert float(stats["input_i"]) == pytest.approx(TARGET_I, abs=1.0)
    assert float(stats["input_tp"]) <= -1.0


def test_silence_laisse_tel_quel_sans_reessayer():
    silence(uploads.AUDIO_DIR / "silence.mp3")
    son = run_normalize(new_song("media/uploads/audio/silence.mp3"))
    assert son.audio_normalise and son.audio_url == "media/uploads/audio/silence.mp3"
    assert not needs_normalize(son)


def test_sons_de_demo_jamais_modifies(tmp_path):
    seed = db.BASE_DIR / "media/seeds/audio/agent_noir_pt_3_one_by_one.mp3"
    avant = seed.read_bytes()
    son = run_normalize(new_song("media/seeds/audio/agent_noir_pt_3_one_by_one.mp3"))
    assert son.audio_url.startswith("media/uploads/audio/")  # copie normalisée dans uploads/
    assert seed.read_bytes() == avant


def test_quels_sons_sont_normalises():
    son = Musique(titre="t", organisation_id=1, uploader_id=1, audio_url="media/uploads/audio/a.mp3")
    assert needs_normalize(son)
    assert not needs_normalize(Musique(titre="t", organisation_id=1, uploader_id=1, audio_url=None))
    assert not needs_normalize(Musique(titre="t", organisation_id=1, uploader_id=1, audio_url="https://cdn/x.mp3"))
    assert not needs_normalize(Musique(titre="t", organisation_id=1, uploader_id=1,
                                       audio_url="media/uploads/audio/a.mp3", status=StatutMusique.REFUSEE))
    assert not needs_normalize(Musique(titre="t", organisation_id=1, uploader_id=1,
                                       audio_url="media/uploads/audio/a.mp3", audio_normalise=True))


def test_chemins_hors_du_dossier_media_refuses():
    assert _local_audio_path("media/../../../etc/passwd") is None
    assert _local_audio_path("media/uploads/audio/../../../../etc/passwd") is None
    assert _local_audio_path("/etc/passwd") is None


def test_fichier_remplace_par_un_admin_renormalise(client, admin_headers):
    son_id = new_song("media/uploads/audio/x.mp3", audio_normalise=True)
    upload = {"audio_file": ("nouveau.mp3", b"ID3" + b"\0" * 2000, "audio/mpeg")}
    assert client.patch(f"/sons/{son_id}", files=upload, headers=admin_headers).status_code == 200
    with Session(db.engine) as session:
        assert session.get(Musique, son_id).audio_normalise is False


def test_fichiers_part_abandonnes_supprimes():
    import os
    import time

    from services.download_queue import remove_stale_partial_files

    uploads.AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    vieux = uploads.AUDIO_DIR / ".vieux.mp3.part"
    recent = uploads.AUDIO_DIR / ".recent.mp3.part"
    vieux.write_bytes(b"x")
    recent.write_bytes(b"x")
    os.utime(vieux, (time.time() - 3600, time.time() - 3600))
    remove_stale_partial_files()
    assert not vieux.exists()
    assert recent.exists()  # peut-être en cours d'écriture par un autre worker
