import logging
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import delete, literal_column, update
from sqlmodel import Session, SQLModel, col, select

from api.sons import _apply_fallback_covers
from core.auth import get_current_user, get_token_claims, is_admin, require_admin
from core.db import get_session
from models.models import (
    EcouteEnCours,
    LikedMusique,
    ListenHistory,
    Musique,
    Playlist,
    PlaylistMusique,
    Signalement,
    StatutMusique,
    User,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/users", tags=["Users"])

# Compte « fantôme » auquel on rattache les sons des comptes supprimés.
# Son keycloak_id n'est pas un UUID : personne ne peut s'y connecter ni le récupérer.
DELETED_USER_KEYCLOAK_ID = "deleted-account"
DELETED_USER_USERNAME = "compte-supprime"


class UserPublic(SQLModel):
    """Profil renvoyé au frontend. Nom, prénom et rôle viennent du token, pas de la base."""

    id: int
    username_minet: str
    prenom: str | None = None
    nom: str | None = None
    admin: bool = False


@router.get("/current", response_model=UserPublic)
def read_user_current(
    current_user: User = Depends(get_current_user),
    claims: dict[str, Any] | None = Depends(get_token_claims),
):
    """Profil de l'utilisateur connecté (compte créé automatiquement au premier login)."""
    claims = claims or {}
    return UserPublic(
        id=current_user.id or 0,
        username_minet=current_user.username_minet,
        prenom=claims.get("given_name"),
        nom=claims.get("family_name"),
        admin=is_admin(claims),
    )


@router.get("/me/likes", response_model=list[Musique])
def my_liked_songs(
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    """Playlist « Titres likés » : les sons likés encore en ligne, du plus récent au plus ancien."""
    statement = (
        select(Musique)
        .join(LikedMusique)
        .where(
            LikedMusique.user_id == current_user.id,
            Musique.status == StatutMusique.VALIDEE,
            col(Musique.date_suppression).is_(None),
        )
        # rowid SQLite = ordre d'insertion, donc ordre des likes
        .order_by(literal_column("likedmusique.rowid").desc())
    )
    return _apply_fallback_covers(list(session.exec(statement).all()))


def _get_deleted_placeholder(session: Session) -> User:
    placeholder = session.exec(select(User).where(User.keycloak_id == DELETED_USER_KEYCLOAK_ID)).first()
    if placeholder is None:
        placeholder = User(keycloak_id=DELETED_USER_KEYCLOAK_ID, username_minet=DELETED_USER_USERNAME)
        session.add(placeholder)
        session.flush()
    return placeholder


@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
def delete_my_account(
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    """
    Droit à l'effacement (RGPD) : supprime le compte et toutes ses données
    (likes, playlists, historique). Les sons proposés restent sur le site
    mais sont anonymisés (rattachés à « compte-supprime »).
    Le compte MiNET n'est pas touché : se reconnecter recrée un compte vide.
    """
    user_id = current_user.id
    placeholder = _get_deleted_placeholder(session)

    playlist_ids = select(Playlist.id).where(col(Playlist.user_id) == user_id)
    session.execute(delete(PlaylistMusique).where(col(PlaylistMusique.playlist_id).in_(playlist_ids)))
    session.execute(delete(Playlist).where(col(Playlist.user_id) == user_id))
    liked_ids = select(LikedMusique.musique_id).where(col(LikedMusique.user_id) == user_id)
    session.execute(
        update(Musique)
        .where(col(Musique.id).in_(liked_ids), col(Musique.liked) > 0)
        .values(liked=col(Musique.liked) - 1)
    )
    session.execute(delete(LikedMusique).where(col(LikedMusique.user_id) == user_id))
    session.execute(delete(ListenHistory).where(col(ListenHistory.user_id) == user_id))
    session.execute(delete(EcouteEnCours).where(col(EcouteEnCours.user_id) == user_id))
    session.execute(delete(Signalement).where(col(Signalement.user_id) == user_id))
    session.execute(update(Musique).where(col(Musique.uploader_id) == user_id).values(uploader_id=placeholder.id))
    session.execute(delete(User).where(col(User.id) == user_id))
    session.commit()
    logger.info("Compte %s supprimé à la demande de l'utilisateur", user_id)


@router.get("/{id}", response_model=UserPublic)
def get_user(
    id: str,
    session: Session = Depends(get_session),
    _admin: User = Depends(require_admin),
):
    """Récupère un utilisateur par son ID ou son username_minet (réservé aux admins)."""
    if id.isdigit():
        user = session.get(User, int(id))
    else:
        user = session.exec(select(User).where(User.username_minet == id)).first()

    if not user or user.id is None:
        raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
    return UserPublic(id=user.id, username_minet=user.username_minet)
