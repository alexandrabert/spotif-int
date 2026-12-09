"""
Tâches de fond (rattrapage des MP3, rappels des admins) : un seul worker uvicorn s'en charge.

En production, uvicorn lance 4 processus. Avant, chacun relançait ces tâches au démarrage.
Le premier qui obtient le verrou fichier les prend ; les autres ne font que répondre aux
requêtes. Si ce worker s'arrête, le verrou est libéré et le worker relancé par uvicorn le reprend.
"""

import fcntl
from typing import IO

from services.download_queue import LOCK_DIR

_lock_file: IO[str] | None = None


def acquire() -> bool:
    """True si ce processus est (ou devient) celui qui fait les tâches de fond."""
    global _lock_file
    if _lock_file is not None:
        return True
    lock_file = (LOCK_DIR / "taches-de-fond.lock").open("w")
    try:
        fcntl.flock(lock_file, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        lock_file.close()
        return False
    _lock_file = lock_file
    return True


def release() -> None:
    global _lock_file
    if _lock_file is not None:
        _lock_file.close()  # libère aussi le verrou
        _lock_file = None
