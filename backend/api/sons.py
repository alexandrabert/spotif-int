import logging
from typing import List, Optional, Any, cast
import unicodedata
from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile
from sqlmodel import Session, select, col
from core.db import get_session
from core.auth import get_token_claims, is_admin, require_admin
from sqlalchemy import update as sa_update
from sqlalchemy.orm import joinedload
import random

from services.download_queue import schedule_download, schedule_missing_downloads
from services.links import is_allowed_link
from services.uploads import save_audio, save_cover


logger = logging.getLogger(__name__)
router = APIRouter()

# Import de tes modèles depuis ton fichier principal (à adapter selon l'arborescence)
from models.models import Musique, Organisation, PlaylistMusique, User, StatutMusique, TypeOrganisation, Vedette, StatutOrganisation  # noqa: E402

router = APIRouter(prefix="/sons", tags=["Sons"])

def normalize_text(text: str) -> str:
    """Normalise le texte en supprimant les accents et en mettant en minuscules"""
    if not text:
        return ""
    # Décomposer les caractères accentués
    nfkd_form = unicodedata.normalize('NFKD', text)
    # Filtrer les accents
    return ''.join([c for c in nfkd_form if not unicodedata.combining(c)]).lower()


def _coerce_status(value: Optional[str]) -> Optional[StatutMusique]:
    if value is None:
        return None

    mapping = {
        "en_attente": StatutMusique.EN_ATTENTE,
        "validee": StatutMusique.VALIDEE,
        "refusee": StatutMusique.REFUSEE,
        "masquee": StatutMusique.MASQUEE
    }
    return mapping.get(value.lower(), None)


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

    
def _ensure_mp3_for_youtube_track(musique: Musique, session: Session) -> Musique:
    """Si la piste n'a qu'un lien YouTube, son MP3 est téléchargé en arrière-plan (sans bloquer la requête)."""
    schedule_download(musique)
    return musique


def sync_missing_youtube_mp3s(session: Session) -> None:
    """Met en file les morceaux sans MP3 (appelé au démarrage, non bloquant)."""
    schedule_missing_downloads()


def _fetch_musiques(
    session: Session,
    org_id: Optional[int] = None,
    playlist_id: Optional[int] = None,
    titre: Optional[str] = None,
    limit: int = 50,
    sort_recent: bool = False
):
    logger.debug("_fetch_musiques: start, limit=%s, org_id=%s, playlist_id=%s", limit, org_id, playlist_id)
    statement = (
        select(Musique)
        .join(Organisation)
        .options(
                joinedload(cast(Any, Musique.organisation))
                .joinedload(cast(Any, Organisation.parent)))
        .where(
            Musique.date_suppression == None,
            Musique.status == StatutMusique.VALIDEE,
            Organisation.status == StatutOrganisation.PUBLIC
        )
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

    result = session.exec(statement.order_by(col(Musique.date_creation).desc()).limit(limit)).all()
    result = [_ensure_mp3_for_youtube_track(musique, session) for musique in result]
    for musique in result:
        logger.debug("_fetch_musiques: track=%s id=%s audio_url=%s", musique.titre, musique.id, musique.audio_url)

    return _apply_fallback_covers(list(result))


# --- ROUTES DÉDIÉES AUX PAGES ---
@router.get("/recent", response_model=List[Musique])
def get_derniers_titres(session: Session = Depends(get_session)):
    """Utilisé par la Home Page (Top 7)"""
    return _fetch_musiques(session, limit=7, sort_recent=True)

@router.get("/recherche", response_model=List[Musique])
def rechercher_titres(
    q: str = Query(..., min_length=2), 
    session: Session = Depends(get_session)
):
    """Utilisé par la page Recherche - insensible à la casse et aux accents"""
    # Récupérer tous les titres validés
    statement = (
        select(Musique)
        .join(Organisation)
        .options(
            joinedload(cast(Any, Musique.organisation))
            .joinedload(cast(Any, Organisation.parent))
        )
        .where(
            Musique.date_suppression == None,
            Musique.status == StatutMusique.VALIDEE,
            Organisation.status == StatutOrganisation.PUBLIC
        )
    )
    
    all_musiques = session.exec(statement).all()
    
    # Normaliser la requête de recherche
    normalized_q = normalize_text(q)
    
    # Filtrer les résultats en Python avec normalisation des accents
    filtered = [
        m for m in all_musiques 
        if normalized_q in normalize_text(m.titre)
    ]
    
    return _apply_fallback_covers(filtered)

@router.get("/all", response_model=List[Musique])
def get_all_sons(session: Session = Depends(get_session)) -> List[Musique]:
    """Récupère tous les sons validés"""
    return _fetch_musiques(session)

@router.get("/aleatoire", response_model=List[Musique])
def get_musiques_aleatoires(tracks: List[Musique] = Depends(get_all_sons)):
    """Récupère tous les sons validés et les retourne dans un ordre aléatoire"""
    tracks_list = list(tracks)
    random.shuffle(tracks_list)
    return tracks_list # Renvoyer tous les sons triés aléatoirement


@router.get("/vedettes", response_model=List[Musique])
def get_vedettes(session: Session = Depends(get_session)):
    """Récupère les musiques marquées 'en vedette'"""
    # On rejoint la table Musique avec la table Vedette Pour récupérer musique_id de Vedette
    statement = (
        select(Musique)
        .join(Vedette)
        .join(Organisation)
        .options(
            joinedload(cast(Any, Musique.organisation))
            .joinedload(cast(Any, Organisation.parent))
        )
        .where(
            Musique.date_suppression == None,
            Musique.status == StatutMusique.VALIDEE,
            Organisation.status == StatutOrganisation.PUBLIC
        )
    )   
    
    result = session.exec(statement).all()
    return _apply_fallback_covers(list(result))

@router.get("/organisation/{org_id}", response_model=List[Musique])
def get_sons_par_organisation(org_id: int, session: Session = Depends(get_session)):
    """
    Affiche les titres d'une asso, incluant ses mandats/listes 
    mais excluant ses clubs enfants.
    """
    # Récupérer les IDs autorisés selon la règle métier
    allowed_ids = get_filtered_org_children_ids(session, org_id)
    
    statement = (
        select(Musique)
        .join(Organisation)
        .options(
            joinedload(cast(Any, Musique.organisation))
            .joinedload(cast(Any, Organisation.parent))
        )
        .where(
            col(Musique.organisation_id).in_(allowed_ids),
            Musique.date_suppression == None,
            Musique.status == StatutMusique.VALIDEE,
            Organisation.status == StatutOrganisation.PUBLIC
        )
    )
    
    result = session.exec(statement).all()
    return _apply_fallback_covers(list(result))

@router.get("/admin/all", response_model=List[Musique])
def get_all_sons_admin(
    session: Session = Depends(get_session),
    _admin: User = Depends(require_admin),
):
    """Modération : tous les sons, quel que soit leur statut (en attente, refusés, masqués...)."""
    statement = (
        select(Musique)
        .options(joinedload(cast(Any, Musique.organisation)).joinedload(cast(Any, Organisation.parent)))
        .where(Musique.date_suppression == None)  # noqa: E711
        .order_by(col(Musique.date_creation).desc())
    )
    return _apply_fallback_covers(list(session.exec(statement).all()))


@router.get("/{id}", response_model=Musique)
def get_musique_par_id(
    id: int,
    session: Session = Depends(get_session),
    claims: Optional[dict] = Depends(get_token_claims),
):
    """Récupère une musique par son ID (validée uniquement, sauf pour les admins)."""
    statement = (
        select(Musique)
        .join(Organisation)
        .options(
            joinedload(cast(Any, Musique.organisation))
            .joinedload(cast(Any, Organisation.parent))
        )
        .where(Musique.id == id, Musique.date_suppression == None)  # noqa: E711
    )
    if not (claims and is_admin(claims)):
        statement = statement.where(
            Musique.status == StatutMusique.VALIDEE,
            Organisation.status == StatutOrganisation.PUBLIC,
        )

    result = session.exec(statement).first()
    if not result:
        raise HTTPException(status_code=404, detail="Musique non trouvée")

    result = _ensure_mp3_for_youtube_track(result, session)
    return _apply_fallback_covers([result])[0]


@router.patch("/{son_id}", response_model=Musique)
def update_son(
    son_id: int,
    titre: Optional[str] = Form(None),
    organisation_id: Optional[int] = Form(None),
    lien_ext: Optional[str] = Form(None),
    status: Optional[str] = Form(None),
    liked: Optional[int] = Form(None),
    vues: Optional[int] = Form(None),
    audio_file: Optional[UploadFile] = File(None),
    cover_file: Optional[UploadFile] = File(None),
    session: Session = Depends(get_session),
    _admin: User = Depends(require_admin),
):
    db_son = session.get(Musique, son_id)
    if not db_son:
        raise HTTPException(status_code=404, detail="Son introuvable")

    if titre is not None:
        db_son.titre = titre
    if organisation_id is not None:
        db_son.organisation_id = organisation_id
    if lien_ext is not None:
        lien_ext = lien_ext.strip()
        if lien_ext and not is_allowed_link(lien_ext):
            raise HTTPException(status_code=400, detail="Lien non accepté : seuls YouTube et SoundCloud sont autorisés")
        db_son.lien_ext = lien_ext or None
    if liked is not None:
        db_son.liked = liked
    if vues is not None:
        db_son.vues = vues

    coerced_status = _coerce_status(status)
    if coerced_status is not None:
        db_son.status = coerced_status

    # Validation (format, taille, contenu) + nom unique ; erreur 413/415 sinon
    if audio_file is not None and audio_file.filename:
        db_son.audio_url = save_audio(audio_file)
    if cover_file is not None and cover_file.filename:
        db_son.cover = save_cover(cover_file)

    session.add(db_son)
    session.commit()
    session.refresh(db_son)
    return db_son


def _increment_likes(session: Session, son_id: int, delta: int) -> int:
    """
    Mise à jour atomique en SQL (liked = liked + 1) : avec plusieurs personnes
    qui likent en même temps, aucun like n'est perdu (contrairement à lire puis écrire).
    """
    result = session.execute(
        sa_update(Musique)
        .where(col(Musique.id) == son_id)
        .where(col(Musique.liked) + delta >= 0)
        .values(liked=col(Musique.liked) + delta)
    )
    session.commit()
    db_son = session.get(Musique, son_id)
    if not db_son:
        raise HTTPException(status_code=404, detail="Son introuvable")
    if result.rowcount == 0 and delta > 0:
        raise HTTPException(status_code=409, detail="Like non enregistré")
    return db_son.liked


@router.post("/{son_id}/like")
def like_son(son_id: int, session: Session = Depends(get_session)):
    return {"status": "success", "new_likes": _increment_likes(session, son_id, +1)}


@router.post("/{son_id}/unlike")
def unlike_son(son_id: int, session: Session = Depends(get_session)):
    return {"status": "success", "new_likes": _increment_likes(session, son_id, -1)}
