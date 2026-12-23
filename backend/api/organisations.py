import logging
from typing import Any, cast

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile
from sqlalchemy.orm import joinedload, selectinload
from sqlmodel import Session, SQLModel, col, func, select

from core.auth import require_admin
from core.db import get_session

# Import de tes modèles
from models.models import (
    Organisation,
    StatutOrganisation,
    TypeOrganisation,
    User,
)
from services import uploads
from services.organisations import HierarchyError, can_have_logo, check_hierarchy

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/organisations", tags=["Organisations"])

# --- FONCTION UTILITAIRE ---

def get_org_and_children_ids(session: Session, org_id: int) -> list[int]:
    """Récupère récursivement l'ID d'une organisation et de tous ses enfants."""
    org = session.get(Organisation, org_id)
    if not org:
        return []

    ids: list[int] = []
    queue = [org]

    while queue:
        current = queue.pop(0)
        if current.id is not None:
            ids.append(current.id)

        queue.extend(current.enfants)
    return ids

# --- LOGIQUE INTERNE ---
def _fetch_organisations_avec_musique(session: Session) -> list[Organisation]:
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
            col(Organisation.date_suppression).is_(None),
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
    status: StatutOrganisation | None = None


# --- ROUTES ---
@router.get("/list", response_model=list[Organisation])
def lister_categories(session: Session = Depends(get_session)):
    """
    Liste les Assos et Clubs publics ayant au moins un titre.
    Utilisé pour la navigation par catégories.
    """
    return _fetch_organisations_avec_musique(session)



@router.get("/all-org", response_model=list[Organisation])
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
        .where(col(Organisation.date_suppression).is_(None))
        .order_by(col(Organisation.nom).asc())
    )
    return session.exec(statement).all()

@router.get("/parents", response_model=list[Organisation])
def get_organisations_parentes(session: Session = Depends(get_session)):
    """
    Liste les organisations racines (sans parents) de type Association.
    Utilisé pour le premier champ du formulaire d'ajout.
    """
    statement = select(Organisation).where(
        col(Organisation.parent_id).is_(None),
        col(Organisation.type) == TypeOrganisation.association,
        Organisation.status == StatutOrganisation.PUBLIC,
        col(Organisation.date_suppression).is_(None)
    )
    return session.exec(statement).all()


@router.get("/choix", response_model=list[Organisation])
def get_organisations_pour_formulaire(session: Session = Depends(get_session)):
    """
    Toutes les organisations publiques (même sans son), pour le formulaire d'ajout :
    racines (parent_id = null) dans le 1er menu, enfants (clubs, listes...) dans le 2e.
    """
    statement = (
        select(Organisation)
        .where(Organisation.status == StatutOrganisation.PUBLIC, col(Organisation.date_suppression).is_(None))
        .order_by(col(Organisation.nom).asc())
    )
    return session.exec(statement).all()


_NO_LOGO = "Un(e) {} de club n'a pas de logo : celui de son parent s'affiche"


@router.post("", response_model=Organisation, status_code=201)
def create_organisation(
    nom: str = Form(..., min_length=2, max_length=60),
    type: TypeOrganisation = Form(...),
    parent_id: int | None = Form(None),
    lien: str | None = Form(None, max_length=300),
    logo_file: UploadFile | None = File(None),
    session: Session = Depends(get_session),
    _admin: User = Depends(require_admin),
):
    """
    Ajoute une organisation (admin) : asso, club, liste, mandat ou crew, avec son parent.
    Mandats de club et crews n'ont pas de logo : celui de leur parent s'affiche.
    """
    nom = nom.strip()
    if len(nom) < 2:
        raise HTTPException(status_code=422, detail="Le nom doit faire au moins 2 caractères")
    if session.exec(select(Organisation.id).where(func.lower(Organisation.nom) == nom.lower())).first():
        raise HTTPException(status_code=409, detail=f"« {nom} » existe déjà")

    parent = None
    if parent_id is not None:
        parent = session.get(Organisation, parent_id)
        if parent is None or parent.date_suppression is not None:
            raise HTTPException(status_code=404, detail="Organisation parente introuvable")

    lien = (lien or "").strip() or None
    if lien and not lien.startswith(("https://", "http://")):
        raise HTTPException(status_code=422, detail="Le lien doit commencer par https://")

    org = Organisation(nom=nom, type=type, parent_id=parent_id, lien=lien)
    try:
        check_hierarchy(org, parent)
    except HierarchyError as error:
        raise HTTPException(status_code=400, detail=str(error))

    if logo_file is not None and logo_file.filename:
        if not can_have_logo(type, parent.type if parent else None):
            raise HTTPException(status_code=400, detail=_NO_LOGO.format(type.value))
        org.logo = uploads.save_logo(logo_file)

    session.add(org)
    session.commit()
    session.refresh(org)
    return org


@router.put("/{org_id}/logo", response_model=Organisation)
def replace_logo(
    org_id: int,
    logo_file: UploadFile = File(...),
    session: Session = Depends(get_session),
    _admin: User = Depends(require_admin),
):
    """Change le logo d'une organisation (ex. logos des nouvelles listes en novembre)."""
    org = session.get(Organisation, org_id)
    if org is None or org.date_suppression is not None:
        raise HTTPException(status_code=404, detail="Organisation introuvable")
    if not can_have_logo(org.type, org.parent.type if org.parent else None):
        raise HTTPException(status_code=400, detail=_NO_LOGO.format(org.type.value))
    old_logo = org.logo
    org.logo = uploads.save_logo(logo_file)
    session.add(org)
    session.commit()
    session.refresh(org)
    uploads.delete_logo(old_logo)
    return org


@router.post("/{org_id}/elire", response_model=Organisation)
def elire_liste(
    org_id: int,
    session: Session = Depends(get_session),
    _admin: User = Depends(require_admin),
):
    """Après l'élection : la liste gagnante devient le mandat de son asso (elle garde son nom, son logo et ses sons)."""
    org = session.get(Organisation, org_id)
    if org is None or org.date_suppression is not None:
        raise HTTPException(status_code=404, detail="Organisation introuvable")
    if org.type != TypeOrganisation.liste:
        raise HTTPException(status_code=400, detail="Seule une liste de campagne peut être élue")
    org.type = TypeOrganisation.mandat
    session.add(org)
    session.commit()
    session.refresh(org)
    return org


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

@router.get("/{parent_id}/enfants", response_model=list[Organisation])
def get_enfants_par_type(
    parent_id: int, 
    type_filtre: TypeOrganisation | None = Query(None, description="Filtrer par club, mandat ou liste"),
    session: Session = Depends(get_session)
):
    """
    Retourne les enfants d'une organisation. 
    Permet de filtrer par type pour charger dynamiquement les listes du formulaire.
    """
    statement = select(Organisation).where(
        Organisation.parent_id == parent_id,
        Organisation.status == StatutOrganisation.PUBLIC,
        col(Organisation.date_suppression).is_(None)
    )
    
    if type_filtre:
        statement = statement.where(col(Organisation.type) == type_filtre)
        
    return session.exec(statement).all()