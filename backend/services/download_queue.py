"""
File de téléchargement des MP3 (liens YouTube / SoundCloud), exécutée en arrière-plan.

Avant : le téléchargement se faisait pendant la requête HTTP. Avec 20 personnes
sur la page d'accueil, le même son pouvait être téléchargé 20 fois en parallèle
et toutes les pages restaient bloquées pendant ce temps.

Maintenant : la requête répond tout de suite, le son est mis en file (une seule
fois), et il devient jouable dès que le téléchargement est terminé.

La même file normalise ensuite le volume de chaque son (téléchargé ou envoyé),
pour que tous les sons aient le même niveau sonore.
"""

import fcntl
import logging
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from sqlmodel import Session, col, select

from models.models import Musique, StatutMusique
from services import uploads
from services.audio_dowloader import DOWNLOAD_DIR, download_audio
from services.audio_normalizer import normalize_to_mp3, probe_duration
from services.links import is_downloadable_link

logger = logging.getLogger(__name__)

# 2 téléchargements max en même temps pour ne pas saturer le serveur
_executor = ThreadPoolExecutor(max_workers=2, thread_name_prefix="yt-download")
_pending: set[int] = set()
_pending_lock = threading.Lock()

# Verrous fichiers : avec plusieurs workers uvicorn (processus séparés),
# un seul processus télécharge un son donné.
LOCK_DIR = Path(__file__).resolve().parents[1] / "data" / ".locks"
LOCK_DIR.mkdir(parents=True, exist_ok=True)


def _audio_missing(musique: Musique) -> bool:
    """Pas de fichier, ou fichier local introuvable (ex. serveur neuf sans les sons de démo)."""
    url = (musique.audio_url or "").strip()
    if not url:
        return True
    if url.startswith(("http://", "https://")):
        return False
    return _local_audio_path(url) is None


def needs_download(musique: Musique) -> bool:
    # Uniquement les sons validés : un lien refusé par la modération n'occupe jamais le serveur
    if musique.status != StatutMusique.VALIDEE:
        return False
    # Fichier absent ou perdu : on le (re)télécharge depuis le lien s'il y en a un.
    # Domaine vérifié en parsant l'URL (avant : "youtube.com" n'importe où dans le texte suffisait)
    return _audio_missing(musique) and is_downloadable_link(musique.lien_ext)


def needs_normalize(musique: Musique) -> bool:
    """Son avec un fichier local, pas encore normalisé (les sons refusés ne coûtent rien)."""
    if musique.audio_normalise or musique.status == StatutMusique.REFUSEE:
        return False
    url = (musique.audio_url or "").strip()
    return bool(url) and not url.startswith(("http://", "https://"))


def _local_audio_path(audio_url: str) -> Path | None:
    """Chemin du fichier sur le disque, uniquement dans le dossier media/."""
    url = audio_url.strip().lstrip("/")
    prefix = "media/uploads/audio/"
    if url.startswith(prefix):
        path = uploads.AUDIO_DIR / url[len(prefix):]
    elif url.startswith("media/"):
        path = uploads.MEDIA_ROOT / url[len("media/"):]
    else:
        return None
    allowed = (uploads.MEDIA_ROOT.resolve(), uploads.AUDIO_DIR.resolve())
    if not any(path.resolve().is_relative_to(root) for root in allowed):  # « ../ » dans le chemin
        return None
    return path if path.is_file() else None


def ensure_duration(session: Session, musique: Musique) -> float | None:
    """Durée du son, mesurée une seule fois (puis lue en base). None si pas de fichier local."""
    if musique.duree:
        return musique.duree
    path = _local_audio_path(musique.audio_url or "")
    if path is None:
        return None
    duration = probe_duration(path)
    if duration:
        musique.duree = duration
        session.add(musique)
        session.commit()
    return duration


def _normalize(session: Session, musique_id: int) -> None:
    musique = session.get(Musique, musique_id)
    if musique is None or not needs_normalize(musique):
        return
    old_url = musique.audio_url or ""
    source = _local_audio_path(old_url)
    if source is None:
        logger.warning("Fichier audio introuvable pour le son %s : %s", musique_id, old_url)
        return

    # Nouveau fichier toujours dans uploads/ : les sons de démonstration (media/seeds, suivis par git) restent intacts
    uploads.AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    destination = uploads.AUDIO_DIR / f"{uuid.uuid4().hex}.mp3"
    changed = normalize_to_mp3(source, destination)

    session.expire_all()
    musique = session.get(Musique, musique_id)
    if musique is None or musique.audio_url != old_url:  # supprimé ou remplacé entre-temps
        destination.unlink(missing_ok=True)
        return
    if changed:
        musique.audio_url = f"media/uploads/audio/{destination.name}"
        musique.duree = probe_duration(destination)  # le fichier vient d'être écrit : on en profite
    musique.audio_normalise = True  # silencieux : rien à corriger, on ne réessaie pas
    session.add(musique)
    session.commit()
    if changed and not session.exec(select(Musique.id).where(Musique.audio_url == old_url)).first():
        uploads.delete_audio(old_url)
    logger.info("Volume normalisé pour le son %s", musique_id)


def _download(musique_id: int) -> None:
    # Import local pour éviter un import circulaire (core.db importe les modèles)
    from core.db import engine

    lock_file = (LOCK_DIR / f"{musique_id}.lock").open("w")
    try:
        try:
            fcntl.flock(lock_file, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return  # un autre processus s'en occupe déjà
        with Session(engine) as session:
            musique = session.get(Musique, musique_id)
            if musique is None:
                return
            if needs_download(musique):
                _download_step(session, musique)
            _normalize(session, musique_id)
    except Exception as exc:  # noqa: BLE001 (une erreur ne doit jamais arrêter la file)
        logger.warning("Traitement audio impossible pour %s: %s", musique_id, exc)
    finally:
        lock_file.close()  # libère aussi le verrou
        with _pending_lock:
            _pending.discard(musique_id)


def _download_step(session: Session, musique: Musique) -> None:
    musique_id = musique.id
    # L'id dans le nom garantit un fichier unique par son (même titre = pas d'écrasement)
    filename = download_audio(musique.lien_ext or "", f"{musique.titre} {musique_id}")
    session.expire_all()
    current = session.get(Musique, musique_id)
    if current is None:  # son supprimé par la modération pendant le téléchargement
        (DOWNLOAD_DIR / filename).unlink(missing_ok=True)
        return
    current.audio_url = f"media/uploads/audio/{filename}"
    current.audio_normalise = False  # nouveau fichier : volume à normaliser
    current.duree = None  # et durée à mesurer
    session.add(current)
    session.commit()
    logger.info("MP3 téléchargé pour le son %s", musique_id)


def schedule_download(musique: Musique) -> None:
    """Met le son en file (téléchargement du MP3 et/ou normalisation du volume), sans doublon."""
    if musique.id is None or not (needs_download(musique) or needs_normalize(musique)):
        return
    with _pending_lock:
        if musique.id in _pending:
            return
        _pending.add(musique.id)
    _executor.submit(_download, musique.id)


STALE_PART_SECONDS = 10 * 60


def remove_stale_partial_files() -> None:
    """Fichiers « .part » abandonnés (serveur arrêté pendant une normalisation) : supprimés."""
    now = time.time()
    for part in uploads.AUDIO_DIR.glob(".*.part"):
        try:
            if now - part.stat().st_mtime > STALE_PART_SECONDS:  # un autre worker peut être en train d'écrire
                part.unlink(missing_ok=True)
        except OSError:
            pass


def schedule_missing_downloads() -> None:
    """Au démarrage : met en file les sons sans MP3 ou pas encore normalisés (sans bloquer le lancement)."""
    from core.db import engine

    remove_stale_partial_files()

    with Session(engine) as session:
        tracks = session.exec(
            select(Musique).where(
                col(Musique.date_suppression).is_(None),
                Musique.status != StatutMusique.REFUSEE,
            )
        ).all()
        for track in tracks:
            schedule_download(track)
    _executor.submit(_fill_missing_durations)


def _fill_missing_durations() -> None:
    """Sons existants sans durée (ajoutés avant la mesure) : mesurés une fois, en arrière-plan."""
    from core.db import engine

    try:
        with Session(engine) as session:
            tracks = session.exec(
                select(Musique).where(col(Musique.duree).is_(None), col(Musique.date_suppression).is_(None))
            ).all()
            for track in tracks:
                if not needs_normalize(track):  # sinon la normalisation s'en charge
                    ensure_duration(session, track)
    except Exception as exc:  # noqa: BLE001 (tâche de fond : jamais d'arrêt du serveur)
        logger.warning("Mesure des durées impossible : %s", exc)


def shutdown() -> None:
    """À l'arrêt du serveur : annule les téléchargements en attente."""
    _executor.shutdown(wait=False, cancel_futures=True)
