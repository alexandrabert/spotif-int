import logging
from typing import List, Any, cast
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from sqlalchemy.orm import joinedload
from core.db import get_session
from models.models import Musique, Playlist, PlaylistMusique, User
from core.auth import get_current_user

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/playlists", tags=["Playlists"])

@router.get("/list", response_model=List[Playlist])
def get_my_playlists(
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """Récupère la liste des noms de playlists de l'utilisateur connecté"""
    statement = select(Playlist).where(Playlist.user_id == current_user.id)
    return session.exec(statement).all()

@router.get("/{playlist_id}/sons", response_model=List[Musique])
def get_playlist_songs(
    playlist_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    """Récupère tous les titres contenus dans une playlist de l'utilisateur connecté"""
    # On vérifie si la playlist existe et appartient bien à l'utilisateur
    playlist = session.get(Playlist, playlist_id)
    if not playlist or playlist.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Playlist non trouvée")

    # On récupère les musiques avec leurs organisations (pour le logo/nom)
    statement = (
        select(Musique)
        .join(PlaylistMusique)
        .where(PlaylistMusique.playlist_id == playlist_id)
        .options(joinedload(cast(Any, Musique.organisation))) # Pour avoir le nom de l'asso
    )
    
    result = session.exec(statement).all()
    return list(result)