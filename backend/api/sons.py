import logging
from pathlib import Path
import shutil
from typing import List, Optional, Any, cast
import unicodedata
from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile
from fastapi._compat import Undefined
from sqlmodel import Session, select, col, func
from core.db import init_db, get_session
from sqlalchemy.orm import joinedload
import random

from services.audio_dowloader import download_audio_with_custom_name
from services.image_processor import process_image_file


logger = logging.getLogger(__name__)
router = APIRouter()

# Import de tes modèles depuis ton fichier principal (à adapter selon l'arborescence)
from models.models import Musique, Organisation, PlaylistMusique, StatutMusique, TypeOrganisation, Vedette, StatutOrganisation  # noqa: E402

router = APIRouter(prefix="/sons", tags=["Sons"])
MEDIA_ROOT = Path(__file__).resolve().parents[1] / "media"
UPLOAD_ROOT = MEDIA_ROOT / "uploads"
AUDIO_DIR = UPLOAD_ROOT / "audio"
COVER_DIR = UPLOAD_ROOT / "covers"
AUDIO_DIR.mkdir(parents=True, exist_ok=True)
COVER_DIR.mkdir(parents=True, exist_ok=True)

def _public_media_path(value: Optional[str]) -> Optional[str]:
    """Normalise un chemin backend pour qu'il soit lisible depuis le navigateur."""
    if value is None or value == "":
        return None

    cleaned = value.replace("\\", "/").strip()
    if cleaned.startswith("/"):
        cleaned = cleaned[1:]

    if cleaned.startswith("media/"):
        return cleaned
    if cleaned.startswith("uploads/"):
        return f"media/{cleaned}"
    if cleaned.startswith("audio/"):
        return f"media/{cleaned}"
    if cleaned.startswith("covers/"):
        return f"media/{cleaned}"
    if cleaned.startswith("http://") or cleaned.startswith("https://"):
        return cleaned
    return f"media/{cleaned}"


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


def _save_uploaded_file(upload_file: Optional[UploadFile], target_dir: Path) -> Optional[str]:
    if upload_file is None:
        return None

    filename_value = getattr(upload_file, "filename", None)
    if not filename_value:
        return None

    filename = Path(filename_value).name
    if not filename:
        return None

    target_dir.mkdir(parents=True, exist_ok=True)
    ext = Path(filename).suffix.lower()
    if ext in {".png", ".jpg", ".jpeg", ".svg"}:
        try:
            saved_name = process_image_file(upload_file.file, filename, target_dir)
            if not saved_name:
                return None
            return _public_media_path(f"uploads/{target_dir.name}/{saved_name}")
        except Exception:
            target_path = target_dir / filename
            upload_file.file.seek(0)
            with target_path.open("wb") as destination:
                shutil.copyfileobj(upload_file.file, destination)
            return _public_media_path(f"uploads/{target_dir.name}/{filename}")

    target_path = target_dir / filename
    upload_file.file.seek(0)
    with target_path.open("wb") as destination:
        shutil.copyfileobj(upload_file.file, destination)

    return _public_media_path(f"uploads/{target_dir.name}/{filename}")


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

    
def _ensure_mp3_for_youtube_track(musique: Musique, session: Session) -> Musique:
    """Télécharge automatiquement le MP3 quand la piste a seulement un lien YouTube."""
    if musique.audio_url and musique.audio_url.strip():
        return musique

    lien = (musique.lien_ext or "").strip()
    if not lien or "youtube.com" not in lien and "youtu.be" not in lien and "youtube-nocookie.com" not in lien:
        return musique

    try:
        filename = download_audio_with_custom_name(lien, musique.titre)
        musique.audio_url = f"uploads/audio/{filename}"
        session.add(musique)
        session.commit()
        session.refresh(musique)
    except Exception as exc:
        logger.warning("Téléchargement MP3 impossible pour %s: %s", musique.id, exc)

    return musique


def sync_missing_youtube_mp3s(session: Session) -> None:
    """Récupère les morceaux sans MP3 et tente un téléchargement depuis YouTube."""
    statements = select(Musique).where(
        Musique.audio_url == None,
        Musique.date_suppression == None,
    )
    tracks = session.exec(statements).all()

    for track in tracks:
        _ensure_mp3_for_youtube_track(track, session)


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
    print("Requête SQL générée :", statement)

    result = session.exec(statement.order_by(col(Musique.date_creation).desc()).limit(limit)).all()
    result = [_ensure_mp3_for_youtube_track(musique, session) for musique in result]
    for musique in result:
        logger.debug("_fetch_musiques: track=%s id=%s audio_url=%s", musique.titre, musique.id, musique.audio_url)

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
async def get_sons_par_organisation(org_id: int, session: Session = Depends(get_session)):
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
            Organisation.status == StatutOrganisation.PUBLIC
        )
    )
    
    result = session.exec(statement).all()
    return _apply_fallback_covers(list(result))

@router.get("/{id}", response_model=List[Musique])
async def get_musique_par_id(id: int, session: Session = Depends(get_session)):
    """Récupère une musique par son ID"""
    statement = (
        select(Musique)
        .join(Organisation)
        .options(
            joinedload(cast(Any, Musique.organisation))
            .joinedload(cast(Any, Organisation.parent))
        )
        .where(
            Musique.id == id,
            Musique.date_suppression == None,
            Organisation.status == StatutOrganisation.PUBLIC
        )
    )
    
    result = session.exec(statement).first()
    if not result:
        raise HTTPException(status_code=404, detail="Musique non trouvée")

    result = _ensure_mp3_for_youtube_track(result, session)
    
    return _apply_fallback_covers([result])[0]

@router.patch("/{son_id}", response_model=Musique)
async def update_son(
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
):
    db_son = session.get(Musique, son_id)
    if not db_son:
        raise HTTPException(status_code=404, detail="Son introuvable")

    if titre is not None:
        db_son.titre = titre
    if organisation_id is not None:
        db_son.organisation_id = organisation_id
    if lien_ext is not None:
        db_son.lien_ext = lien_ext
    if liked is not None:
        db_son.liked = liked
    if vues is not None:
        db_son.vues = vues

    coerced_status = _coerce_status(status)
    if coerced_status is not None:
        db_son.status = coerced_status

    audio_filename = _save_uploaded_file(audio_file, AUDIO_DIR)
    if audio_filename is not None:
        db_son.audio_url = audio_filename

    cover_filename = _save_uploaded_file(cover_file, COVER_DIR)
    if cover_filename is not None:
        db_son.cover = f"/covers/{cover_filename}"

    session.add(db_son)
    session.commit()
    session.refresh(db_son)
    return db_son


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

