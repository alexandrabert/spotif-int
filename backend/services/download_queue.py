"""
File de téléchargement des MP3 (liens YouTube / SoundCloud), exécutée en arrière-plan.

Avant : le téléchargement se faisait pendant la requête HTTP. Avec 20 personnes
sur la page d'accueil, le même son pouvait être téléchargé 20 fois en parallèle
et toutes les pages restaient bloquées pendant ce temps.

Maintenant : la requête répond tout de suite, le son est mis en file (une seule
fois), et il devient jouable dès que le téléchargement est terminé.
"""

import fcntl
import logging
import threading
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

from sqlmodel import Session, select

from models.models import Musique, StatutMusique
from services.audio_dowloader import download_audio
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


def needs_download(musique: Musique) -> bool:
    if musique.audio_url and musique.audio_url.strip():
        return False
    # Uniquement les sons validés : un lien refusé par la modération n'occupe jamais le serveur
    if musique.status != StatutMusique.VALIDEE:
        return False
    # Domaine vérifié en parsant l'URL (avant : "youtube.com" n'importe où dans le texte suffisait)
    return is_downloadable_link(musique.lien_ext)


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
            if musique is None or not needs_download(musique):
                return
            # L'id dans le nom garantit un fichier unique par son (même titre = pas d'écrasement)
            filename = download_audio(musique.lien_ext or "", f"{musique.titre} {musique_id}")
            musique.audio_url = f"media/uploads/audio/{filename}"
            session.add(musique)
            session.commit()
            logger.info("MP3 téléchargé pour le son %s", musique_id)
    except Exception as exc:
        logger.warning("Téléchargement MP3 impossible pour %s: %s", musique_id, exc)
    finally:
        lock_file.close()  # libère aussi le verrou
        with _pending_lock:
            _pending.discard(musique_id)


def schedule_download(musique: Musique) -> None:
    """Met le son en file de téléchargement s'il n'a pas encore de MP3 (sans doublon)."""
    if musique.id is None or not needs_download(musique):
        return
    with _pending_lock:
        if musique.id in _pending:
            return
        _pending.add(musique.id)
    _executor.submit(_download, musique.id)


def schedule_missing_downloads() -> None:
    """Au démarrage : met en file tous les sons validés sans MP3 (sans bloquer le lancement)."""
    from core.db import engine

    with Session(engine) as session:
        tracks = session.exec(
            select(Musique).where(
                Musique.date_suppression == None,  # noqa: E711
                Musique.status == StatutMusique.VALIDEE,
            )
        ).all()
        for track in tracks:
            schedule_download(track)


def shutdown() -> None:
    """À l'arrêt du serveur : annule les téléchargements en attente."""
    _executor.shutdown(wait=False, cancel_futures=True)
