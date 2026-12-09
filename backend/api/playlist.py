"""Playlists personnelles : création, renommage, suppression, ajout / retrait de sons."""

import logging
from typing import Any, List, Optional, cast

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from pydantic import field_validator
from sqlalchemy import delete, func, literal_column
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.orm import joinedload
from sqlmodel import Session, SQLModel, col, select

from api.sons import _apply_fallback_covers
from core.auth import get_current_user
from core.db import get_session
from models.models import Musique, Organisation, Playlist, PlaylistMusique, StatutMusique, StatutOrganisation, User

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/playlists", tags=["Playlists"])

NOM_MAX = 60
MAX_PLAYLISTS_PER_USER = 50
MAX_SONS_PER_PLAYLIST = 500


class PlaylistNom(SQLModel):
    nom: str

    @field_validator("nom")
    @classmethod
    def _clean(cls, value: str) -> str:
        value = " ".join(value.split())  # espaces multiples / retours à la ligne
        if not value:
            raise ValueError("Donne un nom à la playlist")
        if len(value) > NOM_MAX:
            raise ValueError(f"Nom trop long ({NOM_MAX} caractères maximum)")
        return value


class PlaylistPublic(SQLModel):
    id: int
    nom: str
    nb_sons: int
    cover: Optional[str] = None  # cover du dernier son ajouté
    # Pochettes des 4 premières musiques (ordre de la page playlist) : mosaïque 2x2 dans le profil
    covers: List[str] = []
    contient: Optional[bool] = None  # renseigné si ?son_id=... (menu « Ajouter à une playlist »)


def _visible_songs():
    """Sons qu'un utilisateur peut écouter : validés, non supprimés, organisation publique."""
    return (
        select(Musique)
        .join(PlaylistMusique)
        .join(Organisation)
        .where(
            Musique.status == StatutMusique.VALIDEE,
            Musique.date_suppression == None,  # noqa: E711
            Organisation.status == StatutOrganisation.PUBLIC,
        )
    )


def _get_own_playlist(session: Session, playlist_id: int, user: User) -> Playlist:
    playlist = session.get(Playlist, playlist_id)
    # 404 aussi pour la playlist d'un autre : on ne révèle pas qu'elle existe
    if not playlist or playlist.user_id != user.id:
        raise HTTPException(status_code=404, detail="Playlist introuvable")
    return playlist


def _check_unique_name(session: Session, user: User, nom: str, exclude_id: Optional[int] = None) -> None:
    statement = select(Playlist.id).where(Playlist.user_id == user.id, func.lower(Playlist.nom) == nom.lower())
    if exclude_id is not None:
        statement = statement.where(Playlist.id != exclude_id)
    if session.exec(statement).first() is not None:
        raise HTTPException(status_code=409, detail="Tu as déjà une playlist avec ce nom")


def _to_public(session: Session, playlist: Playlist, son_id: Optional[int] = None) -> PlaylistPublic:
    songs = list(
        session.exec(
            _visible_songs()
            .options(joinedload(cast(Any, Musique.organisation)).joinedload(cast(Any, Organisation.parent)))
            .where(PlaylistMusique.playlist_id == playlist.id)
            .order_by(literal_column("playlistmusique.rowid").desc())
        ).all()
    )
    _apply_fallback_covers(songs)
    contient = None
    if son_id is not None:
        contient = (
            session.exec(
                select(PlaylistMusique).where(
                    PlaylistMusique.playlist_id == playlist.id, PlaylistMusique.musique_id == son_id
                )
            ).first()
            is not None
        )
    return PlaylistPublic(
        id=playlist.id or 0,
        nom=playlist.nom,
        nb_sons=len(songs),
        cover=songs[0].cover if songs else None,
        covers=[song.cover for song in songs[:4] if song.cover],
        contient=contient,
    )


@router.get("/list", response_model=List[PlaylistPublic])
def get_my_playlists(
    son_id: Optional[int] = Query(None, description="Indique pour chaque playlist si elle contient ce son"),
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    """Playlists de l'utilisateur connecté, de la plus récente à la plus ancienne."""
    playlists = session.exec(
        select(Playlist).where(Playlist.user_id == current_user.id).order_by(col(Playlist.id).desc())
    ).all()
    return [_to_public(session, p, son_id) for p in playlists]


@router.post("", response_model=PlaylistPublic, status_code=201)
def create_playlist(
    payload: PlaylistNom,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    count = session.exec(select(func.count()).select_from(Playlist).where(Playlist.user_id == current_user.id)).one()
    if count >= MAX_PLAYLISTS_PER_USER:
        raise HTTPException(status_code=429, detail=f"{MAX_PLAYLISTS_PER_USER} playlists maximum")
    _check_unique_name(session, current_user, payload.nom)
    playlist = Playlist(nom=payload.nom, user_id=current_user.id or 0)
    session.add(playlist)
    session.commit()
    session.refresh(playlist)
    return _to_public(session, playlist)


@router.patch("/{playlist_id}", response_model=PlaylistPublic)
def rename_playlist(
    playlist_id: int,
    payload: PlaylistNom,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    playlist = _get_own_playlist(session, playlist_id, current_user)
    _check_unique_name(session, current_user, payload.nom, exclude_id=playlist.id)
    playlist.nom = payload.nom
    session.add(playlist)
    session.commit()
    session.refresh(playlist)
    return _to_public(session, playlist)


@router.delete("/{playlist_id}", status_code=204)
def delete_playlist(
    playlist_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    playlist = _get_own_playlist(session, playlist_id, current_user)
    session.execute(delete(PlaylistMusique).where(col(PlaylistMusique.playlist_id) == playlist.id))
    session.delete(playlist)
    session.commit()
    return Response(status_code=204)


@router.get("/{playlist_id}", response_model=PlaylistPublic)
def get_playlist(
    playlist_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    return _to_public(session, _get_own_playlist(session, playlist_id, current_user))


@router.get("/{playlist_id}/sons", response_model=List[Musique])
def get_playlist_songs(
    playlist_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    """Sons de la playlist, du dernier ajouté au premier (les sons retirés du site n'apparaissent pas)."""
    _get_own_playlist(session, playlist_id, current_user)
    statement = (
        _visible_songs()
        .options(joinedload(cast(Any, Musique.organisation)).joinedload(cast(Any, Organisation.parent)))
        .where(PlaylistMusique.playlist_id == playlist_id)
        .order_by(literal_column("playlistmusique.rowid").desc())
    )
    return _apply_fallback_covers(list(session.exec(statement).all()))


@router.put("/{playlist_id}/sons/{son_id}", response_model=PlaylistPublic)
def add_song(
    playlist_id: int,
    son_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    """Ajoute un son (sans effet s'il y est déjà)."""
    playlist = _get_own_playlist(session, playlist_id, current_user)
    son = session.get(Musique, son_id)
    if not son or son.status != StatutMusique.VALIDEE or son.date_suppression is not None:
        raise HTTPException(status_code=404, detail="Musique introuvable")
    count = session.exec(
        select(func.count()).select_from(PlaylistMusique).where(PlaylistMusique.playlist_id == playlist.id)
    ).one()
    if count >= MAX_SONS_PER_PLAYLIST:
        raise HTTPException(status_code=429, detail=f"{MAX_SONS_PER_PLAYLIST} musiques maximum par playlist")
    session.execute(
        sqlite_insert(PlaylistMusique).values(playlist_id=playlist.id, musique_id=son_id).on_conflict_do_nothing()
    )
    session.commit()
    return _to_public(session, playlist, son_id)


@router.delete("/{playlist_id}/sons/{son_id}", response_model=PlaylistPublic)
def remove_song(
    playlist_id: int,
    son_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    playlist = _get_own_playlist(session, playlist_id, current_user)
    session.execute(
        delete(PlaylistMusique).where(
            col(PlaylistMusique.playlist_id) == playlist.id, col(PlaylistMusique.musique_id) == son_id
        )
    )
    session.commit()
    return _to_public(session, playlist, son_id)
