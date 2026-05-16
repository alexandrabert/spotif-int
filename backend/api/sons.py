import logging
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select, col

logger = logging.getLogger(__name__)
router = APIRouter()

# Import de tes modèles depuis ton fichier principal (à adapter selon l'arborescence)
from models.models import Musique, Organisation, PlaylistMusique, engine, StatutMusique  # noqa: E402

router = APIRouter(prefix="/sons", tags=["Sons"])


# Dépendance pour obtenir la session de la base de données
def get_session():
    with Session(engine) as session:
        yield session


# Fonction utilitaire pour récupérer un ID d'organisation et tous les IDs de ses enfants
def get_org_and_children_ids(session: Session, org_id: int) -> List[int]:
    org = session.get(Organisation, org_id)
    if not org:
        return []

    ids: List[int] = []  # Déclaration explicite pour Pyright
    queue = [org]

    while queue:
        current = queue.pop(0)
        # On vérifie que l'ID n'est pas None (Pyright est content)
        if current.id is not None:
            ids.append(current.id)

        for enfant in current.enfants:
            queue.append(enfant)

    return ids


def _fetch_musiques(
    session: Session,
    organisation_id: Optional[int] = None,
    playlist_id: Optional[int] = None,
    titre: Optional[str] = None,
    limit: int = 50,
    sort_recent: bool = False
):
    statement = select(Musique).where(Musique.date_suppression is None and Musique.statut == StatutMusique.VALIDEE)
    
    if playlist_id:
        statement = statement.join(PlaylistMusique).where(PlaylistMusique.playlist_id == playlist_id)
    
    if organisation_id:
        ids = get_org_and_children_ids(session, organisation_id)
        statement = statement.where(col(Musique.organisation_id).in_(ids))
        
    if titre:
        statement = statement.where(col(Musique.titre).icontains(titre))
        
    if sort_recent:
        statement = statement.order_by(col(Musique.date_creation).desc())
        
    return session.exec(statement.limit(limit)).all()

# --- ROUTES DÉDIÉES AUX PAGES ---

@router.get("/recent", response_model=List[Musique])
def get_derniers_titres(session: Session = Depends(get_session)):
    """Utilisé par la Home Page (Top 5)"""
    return _fetch_musiques(session, limit=5, sort_recent=True)

@router.get("/recherche", response_model=List[Musique])
def rechercher_titres(
    q: str = Query(..., min_length=2), 
    org_id: Optional[int] = None,
    session: Session = Depends(get_session)
):
    """Utilisé par la page Recherche"""
    return _fetch_musiques(session, titre=q, organisation_id=org_id)

@router.get("/organisation/{org_id}", response_model=List[Musique])
def get_par_organisation(org_id: int, session: Session = Depends(get_session)):
    """Utilisé par la page Profil Association"""
    return _fetch_musiques(session, organisation_id=org_id)

@router.get("/playlist/{playlist_id}", response_model=List[Musique])
def get_par_playlist(playlist_id: int, session: Session = Depends(get_session)):
    """Utilisé par la page Playlist"""
    return _fetch_musiques(session, playlist_id=playlist_id)