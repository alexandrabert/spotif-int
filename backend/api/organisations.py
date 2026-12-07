import logging
from typing import List, Optional, Any, cast
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlmodel import Session, select, col, SQLModel
from core.db import get_session
from core.auth import require_admin
from sqlalchemy.orm import joinedload, selectinload


# Import de tes modèles
from models.models import Musique, Organisation, User, TypeOrganisation, StatutOrganisation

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
    Retourne les Assos/Clubs racines avec leurs enfants (mandats/listes) 
    chargés, s'ils ont au moins une musique.
    """
    statement = (
        select(Organisation)
        .options(
            # On charge les enfants (mandats/listes)
            selectinload(cast(Any, Organisation.enfants)),
            # Optionnel : on charge aussi les musiques pour vérifier si elles existent
            selectinload(cast(Any, Organisation.musiques)) 
        )
        .where(
            # On ne prend que les parents racines (BDE, ASINT, etc.)
            col(Organisation.type).in_([TypeOrganisation.association, TypeOrganisation.club]),
            Organisation.date_suppression == None,
            Organisation.status == StatutOrganisation.PUBLIC
        )
    )
    
    parents = session.exec(statement).all()
    
    # On filtre pour ne garder que les parents qui ont de la musique 
    # OU dont au moins un enfant a de la musique
    result = []
    for p in parents:
        has_music = len(p.musiques) > 0
        has_child_with_music = any(len(enfant.musiques) > 0 for enfant in p.enfants)
        
        if has_music or has_child_with_music:
            result.append(p)
            
    return result


class OrganisationStatusUpdate(SQLModel):
    status: Optional[StatutOrganisation] = None


# --- ROUTES ---
@router.get("/list", response_model=List[Organisation])
def lister_categories(session: Session = Depends(get_session)):
    """
    Liste les Assos et Clubs publics ayant au moins un titre.
    Utilisé pour la navigation par catégories.
    """
    return _fetch_organisations_avec_musique(session)



@router.get("/all-org", response_model=List[Organisation])
def get_all_organisations(
    session: Session = Depends(get_session),
    _admin: User = Depends(require_admin),
):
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

@router.get("/parents", response_model=List[Organisation])
def get_organisations_parentes(session: Session = Depends(get_session)):
    """
    Liste les organisations racines (sans parents) de type Association.
    Utilisé pour le premier champ du formulaire d'ajout.
    """
    statement = select(Organisation).where(
        Organisation.parent_id == None,
        col(Organisation.type) == TypeOrganisation.association,
        Organisation.status == StatutOrganisation.PUBLIC,
        Organisation.date_suppression == None
    )
    return session.exec(statement).all()


@router.get("/choix", response_model=List[Organisation])
def get_organisations_pour_formulaire(session: Session = Depends(get_session)):
    """
    Toutes les organisations publiques (même sans son), pour le formulaire d'ajout :
    racines (parent_id = null) dans le 1er menu, enfants (clubs, listes...) dans le 2e.
    """
    statement = (
        select(Organisation)
        .where(Organisation.status == StatutOrganisation.PUBLIC, Organisation.date_suppression == None)  # noqa: E711
        .order_by(col(Organisation.nom).asc())
    )
    return session.exec(statement).all()


# ⚠️ Les routes fixes (/list, /all-org, /parents, /choix) doivent rester AVANT /{org_id}
@router.get("/{org_id}", response_model=Organisation) 
def getOrganisationById(org_id: int, session: Session = Depends(get_session) # <--- LA CORRECTION EST ICI
):
    """
    Récupère une organisation par son ID.
    """
    organisation = session.get(Organisation, org_id)
    
    if not organisation or organisation.status != StatutOrganisation.PUBLIC:
        raise HTTPException(status_code=404, detail="Organisation introuvable")
        
    return organisation

@router.patch("/{org_id}", response_model=Organisation)
def update_organisation_status(
    org_id: int,
    payload: OrganisationStatusUpdate,
    session: Session = Depends(get_session),
    _admin: User = Depends(require_admin),
):
    """
    Met à jour le statut d'une organisation.
    """
    organisation = session.get(Organisation, org_id)
    if not organisation:
        raise HTTPException(status_code=404, detail="Organisation introuvable")

    if payload.status is not None:
        organisation.status = payload.status

    session.add(organisation)
    session.commit()
    session.refresh(organisation)
    return organisation

@router.get("/{parent_id}/enfants", response_model=List[Organisation])
def get_enfants_par_type(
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
        Organisation.status == StatutOrganisation.PUBLIC,
        Organisation.date_suppression == None
    )
    
    if type_filtre:
        statement = statement.where(col(Organisation.type) == type_filtre)
        
    return session.exec(statement).all()