"""Remplacement manuel du fichier d'un son, et re-téléchargement des fichiers disparus."""

from sqlmodel import Session

from core import db
from models.models import Musique, StatutMusique
from services import uploads
from services.download_queue import needs_download

YOUTUBE = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
MP3 = ("meilleur.mp3", b"ID3" + b"\0" * 2000, "audio/mpeg")


def new_song(audio_url: str | None, **kwargs) -> int:
    with Session(db.engine) as session:
        son = Musique(titre="Son à remplacer", organisation_id=2, uploader_id=1,
                      status=StatutMusique.VALIDEE, audio_url=audio_url, **kwargs)
        session.add(son)
        session.commit()
        return son.id


def get_song(son_id: int) -> Musique:
    with Session(db.engine) as session:
        return session.get(Musique, son_id)


def uploaded_file(name: str) -> str:
    uploads.AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    (uploads.AUDIO_DIR / name).write_bytes(b"ID3")
    return f"media/uploads/audio/{name}"


def test_remplacement_supprime_l_ancien_fichier_et_garde_les_infos(client, admin_headers):
    old = uploaded_file("ancien.mp3")
    son_id = new_song(old, lien_ext=YOUTUBE)
    avant = get_song(son_id)

    response = client.patch(f"/sons/{son_id}", files={"audio_file": MP3}, headers=admin_headers)
    assert response.status_code == 200

    apres = get_song(son_id)
    assert apres.audio_url != old
    assert not (uploads.AUDIO_DIR / "ancien.mp3").exists()
    assert (apres.titre, apres.date_creation, apres.date_publication, apres.lien_ext) == (
        avant.titre, avant.date_creation, avant.date_publication, avant.lien_ext
    )


def test_fichier_partage_par_un_autre_son_conserve(client, admin_headers):
    shared = uploaded_file("partage.mp3")
    son_id = new_song(shared)
    new_song(shared)
    assert client.patch(f"/sons/{son_id}", files={"audio_file": MP3}, headers=admin_headers).status_code == 200
    assert (uploads.AUDIO_DIR / "partage.mp3").exists()


def test_son_de_demo_jamais_supprime(tmp_path):
    seed = tmp_path / "seed.mp3"
    seed.write_bytes(b"ID3")
    uploads.delete_audio(str(seed))
    uploads.delete_audio("media/seeds/audio/x.mp3")
    uploads.delete_audio("media/uploads/audio/../../seeds/audio/x.mp3")
    assert seed.exists()


def test_fichier_video_accepte(client, admin_headers):
    son_id = new_song(None)
    video = {"audio_file": ("concert.mkv", b"\x1a\x45\xdf\xa3" + b"\0" * 2000, "video/x-matroska")}
    assert client.patch(f"/sons/{son_id}", files=video, headers=admin_headers).status_code == 200
    son = get_song(son_id)
    assert son.audio_url.endswith(".mkv")
    assert son.audio_normalise is False  # converti en MP3 par la normalisation


def test_fichier_disparu_retelecharge_depuis_le_lien():
    assert needs_download(Musique(titre="x", organisation_id=2, uploader_id=1, status=StatutMusique.VALIDEE, lien_ext=YOUTUBE,
                                  audio_url="media/uploads/audio/disparu.mp3"))
    present = uploaded_file("present.mp3")
    assert not needs_download(Musique(titre="x", organisation_id=2, uploader_id=1, status=StatutMusique.VALIDEE, lien_ext=YOUTUBE, audio_url=present))
    # Sans lien, rien à retélécharger ; en attente de modération, on n'y touche pas
    assert not needs_download(Musique(titre="x", organisation_id=2, uploader_id=1, status=StatutMusique.VALIDEE,
                                      audio_url="media/uploads/audio/disparu.mp3"))
    assert not needs_download(Musique(titre="x", organisation_id=2, uploader_id=1, status=StatutMusique.EN_ATTENTE, lien_ext=YOUTUBE,
                                      audio_url="media/uploads/audio/disparu.mp3"))
