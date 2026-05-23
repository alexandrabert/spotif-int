import logging
from typing import List, Optional, Any, cast
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlmodel import Session, select, col
from core.db import get_session
from sqlalchemy.orm import joinedload


# Import de tes modèles
from models.models import Musique, Organisation, TypeOrganisation, StatutOrganisation

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/organisations", tags=["Organisations"])

# --- FONCTION UTILITAIRE ---

def get_org_and_children_ids(session: Session, org_id: int) -> List[int]:
    """Récupère récursivement l'ID d'une organisation et de tous ses enfants."""
    org = session.get(Organisation, org_id)
    if not org:
        return []

    ids: List[int] = []
    queue = [org]

    while queue:
        current = queue.pop(0)
        if current.id is not None:
            ids.append(current.id)

        for enfant in current.enfants:
            queue.append(enfant)
    return ids

# --- LOGIQUE INTERNE ---

def _fetch_organisations_avec_musique(session: Session) -> List[Organisation]:
    """
    Retourne les Assos/Clubs publics qui ont au moins une musique valide.
    """
    statement = (
        select(Organisation)
        .join(Musique) # Jointure automatique via la relation
        .where(
            # L'organisation doit être valide
            col(Organisation.type).in_([TypeOrganisation.association, TypeOrganisation.club]),
            Organisation.date_suppression == None,
            Organisation.status == StatutOrganisation.PUBLIC,
            # ET la musique liée ne doit pas être supprimée
            Musique.date_suppression == None
        )
        .distinct()
    )
    return list(session.exec(statement).all())

# --- ROUTES ---
@router.get("/{org_id}", response_model=Organisation) 
async def getOrganisationById(org_id: int, session: Session = Depends(get_session) # <--- LA CORRECTION EST ICI
):
    """
    Récupère une organisation par son ID.
    """
    organisation = session.get(Organisation, org_id)
    
    if not organisation:
        raise HTTPException(status_code=404, detail="Organisation introuvable")
        
    return organisation

@router.get("/categories", response_model=List[Organisation])
async def lister_categories(session: Session = Depends(get_session)):
    """
    Liste les Assos et Clubs publics ayant au moins un titre.
    Utilisé pour la navigation par catégories.
    """
    return _fetch_organisations_avec_musique(session)

@router.get("/parents", response_model=List[Organisation])
async def get_organisations_parentes(session: Session = Depends(get_session)):
    """
    Liste les organisations racines (sans parents) de type Association.
    Utilisé pour le premier champ du formulaire d'ajout.
    """
    statement = select(Organisation).where(
        Organisation.parent_id == None,
        col(Organisation.type) == TypeOrganisation.association,
        Organisation.date_suppression == None
    )
    return session.exec(statement).all()

@router.get("/{parent_id}/enfants", response_model=List[Organisation])
async def get_enfants_par_type(
    parent_id: int, 
    type_filtre: Optional[TypeOrganisation] = Query(None, description="Filtrer par club, mandat ou liste"),
    session: Session = Depends(get_session)
):
    """
    Retourne les enfants d'une organisation. 
    Permet de filtrer par type pour charger dynamiquement les listes du formulaire.
    """
    statement = select(Organisation).where(
        Organisation.parent_id == parent_id,
        Organisation.date_suppression == None
    )
    
    if type_filtre:
        statement = statement.where(col(Organisation.type) == type_filtre)
        
    return session.exec(statement).all()

@router.get("/all-org", response_model=List[Organisation])
async def get_all_organisations(session: Session = Depends(get_session)):
    """
    Retourne toutes les organisations (sans filtrage).
    Utilisé pour les pages d'administration.
    """
    statement = (
        select(Organisation)
        .options(
            joinedload(cast(Any, Organisation.parent))
        )
        .where(Organisation.date_suppression == None)
        .order_by(col(Organisation.nom).asc())
    )
    return session.exec(statement).all()