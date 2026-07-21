import logging
from typing import List, Optional, Any, cast
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi._compat import Undefined
from sqlmodel import Session, select, col
from core.db import init_db, get_session
from sqlalchemy.orm import joinedload
import random


logger = logging.getLogger(__name__)
router = APIRouter()

# Import de tes modèles depuis ton fichier principal (à adapter selon l'arborescence)
from models.models import Musique, Organisation, PlaylistMusique, StatutMusique, TypeOrganisation, Vedette  # noqa: E402

router = APIRouter(prefix="/sons", tags=["Sons"])

def _apply_fallback_covers(musiques: List[Musique]):
    """
    Applique la règle : Cover Musique > Logo Organisation > Logo Parent.
    Modifie les objets en place avant l'envoi au frontend.
    """
    for m in musiques:
        if not m.cover: # Si pas de cover sur la musique
            if m.organisation:
                if m.organisation.logo:
                    m.cover = m.organisation.logo
                elif m.organisation.parent and m.organisation.parent.logo:
                    m.cover = m.organisation.parent.logo
                    print("Logo: ", m.cover)
    return musiques


# Fonction utilitaire pour récupérer un ID d'organisation et tous les IDs de ses enfants
def get_filtered_org_children_ids(session: Session, parent_id: int) -> List[int]:
    # On utilise select pour forcer le chargement des enfants si besoin
    parent = session.exec(
        select(Organisation)
        .options(joinedload(cast(Any, Organisation.enfants)))
        .where(Organisation.id == parent_id)
    ).first()
    
    if not parent or parent.id is None:
        return []

    ids: List[int] = [parent.id]
    for enfant in parent.enfants:
        if enfant.id is not None and enfant.type in [TypeOrganisation.mandat, TypeOrganisation.liste]:
            ids.append(enfant.id)
            
    return ids

    
def _fetch_musiques(
    session: Session,
    org_id: Optional[int] = None,
    playlist_id: Optional[int] = None,
    titre: Optional[str] = None,
    limit: int = 50,
    sort_recent: bool = False
):
    statement = (
        select(Musique)
        .options(
                joinedload(cast(Any, Musique.organisation))
                .joinedload(cast(Any, Organisation.parent)))
        .where(Musique.date_suppression == None, Musique.status == StatutMusique.VALIDEE)
    )
    
    if playlist_id:
        statement = statement.join(PlaylistMusique).where(PlaylistMusique.playlist_id == playlist_id)
    
    if org_id:
        ids = get_filtered_org_children_ids(session, org_id)
        statement = statement.where(col(Musique.organisation_id).in_(ids))
        
    if titre:
        statement = statement.where(col(Musique.titre).icontains(titre))
        
    if sort_recent:
        statement = statement.order_by(col(Musique.date_creation).desc())
    print("Requête SQL générée :", statement)

    result = session.exec(statement.order_by(col(Musique.date_creation).desc()).limit(limit)).all()

    return _apply_fallback_covers(list(result))


# --- ROUTES DÉDIÉES AUX PAGES ---
@router.get("/recent", response_model=List[Musique])
async def get_derniers_titres(session: Session = Depends(get_session)):
    """Utilisé par la Home Page (Top 7)"""
    print("---> L'API REÇOIT UNE DEMANDE DE TITRES RECENTS")
    return _fetch_musiques(session, limit=7, sort_recent=True)

@router.get("/recherche", response_model=List[Musique])
async def rechercher_titres(
    q: str = Query(..., min_length=2), 
    session: Session = Depends(get_session)
):
    """Utilisé par la page Recherche"""
    return _fetch_musiques(session, titre=q)

@router.get("/all", response_model=List[Musique])
async def get_all_sons(session: Session = Depends(get_session)) -> List[Musique]:
    """Récupère tous les sons validés"""
    return _fetch_musiques(session)

@router.get("/aleatoire", response_model=List[Musique])
async def get_musiques_aleatoires(tracks: List[Musique] = Depends(get_all_sons)):
    """Récupère tous les sons validés et les retourne dans un ordre aléatoire"""
    tracks_list = list(tracks)
    random.shuffle(tracks_list)
    return tracks_list # Renvoyer tous les sons triés aléatoirement


@router.get("/vedettes", response_model=List[Musique])
async def get_vedettes(session: Session = Depends(get_session)):
    """Récupère les musiques marquées 'en vedette'"""
    # On rejoint la table Musique avec la table Vedette Pour récupérer musique_id de Vedette
    statement = (
        select(Musique)
        .join(Vedette)
        .options(
            joinedload(cast(Any, Musique.organisation))
            .joinedload(cast(Any, Organisation.parent))
        )
        .where(Musique.date_suppression == None, Musique.status == StatutMusique.VALIDEE)
    )   
    
    result = session.exec(statement).all()
    return _apply_fallback_covers(list(result))

@router.get("/organisation/{org_id}", response_model=List[Musique])
async def get_sons_par_organisation(org_id: int, session: Session = Depends(get_session)):
    """
    Affiche les titres d'une asso, incluant ses mandats/listes 
    mais excluant ses clubs enfants.
    """
    # Récupérer les IDs autorisés selon la règle métier
    allowed_ids = get_filtered_org_children_ids(session, org_id)
    
    statement = (
        select(Musique)
        .options(
            joinedload(cast(Any, Musique.organisation))
            .joinedload(cast(Any, Organisation.parent))
        )
        .where(
            col(Musique.organisation_id).in_(allowed_ids),
            Musique.date_suppression == None
        )
    )
    
    result = session.exec(statement).all()
    return _apply_fallback_covers(list(result))

@router.get("/{id}", response_model=List[Musique])
async def get_musique_par_id(id: int, session: Session = Depends(get_session)):
    """Récupère une musique par son ID"""
    statement = (
        select(Musique)
        .options(
            joinedload(cast(Any, Musique.organisation))
            .joinedload(cast(Any, Organisation.parent))
        )
        .where(Musique.id == id, Musique.date_suppression == None)
    )
    
    result = session.exec(statement).first()
    if not result:
        raise HTTPException(status_code=404, detail="Musique non trouvée")
    
    return _apply_fallback_covers([result])[0]

@router.post("/{son_id}/like")
async def like_son(son_id: int, session: Session = Depends(get_session)):
    # 1. On cherche le son
    db_son = session.get(Musique, son_id)
    if not db_son:
        raise HTTPException(status_code=404, detail="Son introuvable")
    
    # 2. On incrémente le compteur
    db_son.liked += 1
    
    # 3. On sauvegarde en base de données
    session.add(db_son)
    session.commit()
    session.refresh(db_son)
    
    return {"status": "success", "new_likes": db_son.liked}

@router.post("/{son_id}/unlike")
async def unlike_son(son_id: int, session: Session = Depends(get_session)):
    db_son = session.get(Musique, son_id)
    if not db_son:
        raise HTTPException(status_code=404, detail="Son introuvable")
    
    if db_son.liked > 0:
        db_son.liked -= 1
        
    session.add(db_son)
    session.commit()
    return {"status": "success", "new_likes": db_son.liked}

@router.post("/{son_id}/audio")
async def audio_son(son_id: int, session: Session = Depends(get_session)):
    db_son = session.get(Musique, son_id)
    if not db_son:
        raise HTTPException(status_code=404, detail="Son introuvable")
    
    if db_son.audio_url == Undefined:
        db_son.audio_url = "Undefined"
        
    session.add(db_son)
    session.commit()
    return {"status": "success", "audio_url": db_son.audio_url}

