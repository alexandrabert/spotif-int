import logging
import random
import unicodedata
from typing import Any, cast

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile
from sqlalchemy import delete as sa_delete
from sqlalchemy import update as sa_update
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.engine import CursorResult
from sqlalchemy.orm import joinedload
from sqlmodel import Session, SQLModel, col, func, select

from core.auth import get_current_user, get_token_claims, is_admin, require_admin
from core.db import get_session
from services.audio_dowloader import LinkError, check_link
from services.download_queue import schedule_download, schedule_missing_downloads
from services.links import is_allowed_link
from services.organisations import is_campaign_org
from services.uploads import delete_audio, delete_cover, save_audio, save_cover

logger = logging.getLogger(__name__)
router = APIRouter()

# Import de tes modèles depuis ton fichier principal (à adapter selon l'arborescence)
from models.models import (
    EcouteEnCours,
    LikedMusique,
    ListenHistory,
    Musique,
    Organisation,
    PlaylistMusique,
    Signalement,
    StatutMusique,
    StatutOrganisation,
    TypeOrganisation,
    User,
    Vedette,
    utc_now,
)

router = APIRouter(prefix="/sons", tags=["Sons"])

# Date de mise en ligne ; les sons publiés avant l'ajout de la colonne gardent leur date de proposition
PUBLICATION_DATE = func.coalesce(col(Musique.date_publication), col(Musique.date_creation))
RECENT_COUNT = 7

def normalize_text(text: str) -> str:
    """Normalise le texte en supprimant les accents et en mettant en minuscules"""
    if not text:
        return ""
    # Décomposer les caractères accentués
    nfkd_form = unicodedata.normalize('NFKD', text)
    # Filtrer les accents
    return ''.join([c for c in nfkd_form if not unicodedata.combining(c)]).lower()


def _coerce_status(value: str | None) -> StatutMusique | None:
    if value is None:
        return None

    mapping = {
        "en_attente": StatutMusique.EN_ATTENTE,
        "validee": StatutMusique.VALIDEE,
        "refusee": StatutMusique.REFUSEE,
        "masquee": StatutMusique.MASQUEE
    }
    return mapping.get(value.lower(), None)


def _apply_fallback_covers(musiques: list[Musique]):
    """
    Applique la règle : Cover Musique > Logo Organisation > Logo Parent.
    Modifie les objets en place avant l'envoi au frontend.
    """
    for m in musiques:
        if not m.cover and m.organisation:  # pas de cover sur la musique
            if m.organisation.logo:
                m.cover = m.organisation.logo
            elif m.organisation.parent and m.organisation.parent.logo:
                m.cover = m.organisation.parent.logo
    return musiques


# Fonction utilitaire pour récupérer un ID d'organisation et tous les IDs de ses enfants
def get_filtered_org_children_ids(session: Session, parent_id: int) -> list[int]:
    # On utilise select pour forcer le chargement des enfants si besoin
    parent = session.exec(
        select(Organisation)
        .options(joinedload(cast(Any, Organisation.enfants)))
        .where(Organisation.id == parent_id)
    ).first()
    
    if not parent or parent.id is None:
        return []

    ids: list[int] = [parent.id]
    for enfant in parent.enfants:
        if enfant.id is not None and enfant.type in [TypeOrganisation.mandat, TypeOrganisation.liste, TypeOrganisation.crew]:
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
    org_id: int | None = None,
    playlist_id: int | None = None,
    titre: str | None = None,
    limit: int = 50,
):
    statement = (
        select(Musique)
        .join(Organisation)
        .options(
                joinedload(cast(Any, Musique.organisation))
                .joinedload(cast(Any, Organisation.parent)))
        .where(
            col(Musique.date_suppression).is_(None),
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
        
    # Les plus récemment publiés d'abord
    result = session.exec(statement.order_by(PUBLICATION_DATE.desc(), col(Musique.id).desc()).limit(limit)).all()
    result = [_ensure_mp3_for_youtube_track(musique, session) for musique in result]
    for musique in result:
        logger.debug("_fetch_musiques: track=%s id=%s audio_url=%s", musique.titre, musique.id, musique.audio_url)

    return _apply_fallback_covers(list(result))


# --- ROUTES DÉDIÉES AUX PAGES ---
@router.get("/recent", response_model=list[Musique])
def get_derniers_titres(session: Session = Depends(get_session)):
    """Accueil : les 7 dernières musiques publiées, sans celles déjà en vedette au-dessus."""
    latest = _fetch_musiques(session, limit=RECENT_COUNT + 2)
    featured = {m.id for m in _pick_vedettes(latest)}
    return [m for m in latest if m.id not in featured][:RECENT_COUNT]

@router.get("/recherche", response_model=list[Musique])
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
            col(Musique.date_suppression).is_(None),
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

@router.get("/all", response_model=list[Musique])
def get_all_sons(session: Session = Depends(get_session)) -> list[Musique]:
    """Récupère tous les sons validés"""
    return _fetch_musiques(session)

@router.get("/aleatoire", response_model=list[Musique])
def get_musiques_aleatoires(tracks: list[Musique] = Depends(get_all_sons)):
    """Récupère tous les sons validés et les retourne dans un ordre aléatoire"""
    tracks_list = list(tracks)
    random.shuffle(tracks_list)
    return tracks_list # Renvoyer tous les sons triés aléatoirement


def _is_list_song(musique: Musique) -> bool:
    """Musique d'une liste de campagne ou du mandat qu'elle est devenue (BDE, ASINT...)."""
    org = musique.organisation
    return bool(org and is_campaign_org(org.type, org.parent.type if org.parent else None))


def _pick_vedettes(latest: list[Musique]) -> list[Musique]:
    """
    Vedettes = la dernière musique publiée. Si elle vient d'une liste et que la précédente
    aussi (ex. deux listes du BDE en campagne), les deux sont en vedette.
    """
    if not latest:
        return []
    first = latest[0]
    if len(latest) > 1 and _is_list_song(first) and _is_list_song(latest[1]):
        return [first, latest[1]]
    return [first]


@router.get("/vedettes", response_model=list[Musique])
def get_vedettes(session: Session = Depends(get_session)):
    """Accueil : vedettes choisies automatiquement (voir _pick_vedettes)."""
    return _pick_vedettes(_fetch_musiques(session, limit=2))

@router.get("/organisation/{org_id}", response_model=list[Musique])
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
            col(Musique.date_suppression).is_(None),
            Musique.status == StatutMusique.VALIDEE,
            Organisation.status == StatutOrganisation.PUBLIC
        )
    )
    
    result = session.exec(statement).all()
    return _apply_fallback_covers(list(result))

# --- PROPOSITION D'UN SON (utilisateurs connectés) ---
TITRE_MIN, TITRE_MAX = 2, 120
MAX_PENDING_PER_USER = 5  # propositions en attente max par personne (anti-spam, disque)


@router.post("", response_model=Musique, status_code=201)
def proposer_son(
    titre: str = Form(...),
    organisation_id: int = Form(...),
    lien_ext: str | None = Form(None),
    audio_file: UploadFile | None = File(None),
    cover_file: UploadFile | None = File(None),
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    """
    Propose un son : il est créé « en attente » et n'apparaît qu'après validation.
    Source obligatoire : un fichier audio, ou un lien YouTube / SoundCloud
    (converti en MP3 après validation). Avec un fichier, le lien est juste affiché.
    """
    titre = " ".join(titre.split())
    if not TITRE_MIN <= len(titre) <= TITRE_MAX:
        raise HTTPException(status_code=400, detail=f"Le titre doit faire entre {TITRE_MIN} et {TITRE_MAX} caractères")

    organisation = session.get(Organisation, organisation_id)
    if (
        organisation is None
        or organisation.status != StatutOrganisation.PUBLIC
        or organisation.date_suppression is not None
    ):
        raise HTTPException(status_code=400, detail="Organisation inconnue")

    lien_ext = (lien_ext or "").strip() or None
    if lien_ext and not is_allowed_link(lien_ext):
        raise HTTPException(status_code=400, detail="Lien non accepté : seuls YouTube et SoundCloud sont autorisés")

    has_audio = audio_file is not None and bool(audio_file.filename)
    if not has_audio and not lien_ext:
        raise HTTPException(status_code=400, detail="Ajoute un fichier audio ou un lien YouTube / SoundCloud")

    pending = session.exec(
        select(func.count())
        .select_from(Musique)
        .where(
            Musique.uploader_id == current_user.id,
            Musique.status == StatutMusique.EN_ATTENTE,
            col(Musique.date_suppression).is_(None),
        )
    ).one()
    if pending >= MAX_PENDING_PER_USER:
        raise HTTPException(
            status_code=429,
            detail=f"Tu as déjà {MAX_PENDING_PER_USER} musiques en attente de validation : attends qu'elles soient traitées",
        )

    if lien_ext and not has_audio:
        # Le MP3 ne sera tiré du lien qu'après validation : on vérifie dès maintenant qu'il est convertible
        try:
            check_link(lien_ext)
        except LinkError as exc:
            raise HTTPException(status_code=400, detail=str(exc))

    # Fichiers validés (format, taille, contenu) puis enregistrés sous un nom aléatoire
    audio_url = save_audio(audio_file) if has_audio and audio_file is not None else None
    cover = save_cover(cover_file) if cover_file is not None and cover_file.filename else None

    musique = Musique(
        titre=titre,
        organisation_id=organisation_id,
        lien_ext=lien_ext,
        audio_url=audio_url,
        cover=cover,
        status=StatutMusique.EN_ATTENTE,  # jamais choisi par l'utilisateur
        uploader_id=current_user.id or 0,
    )
    session.add(musique)
    session.commit()
    session.refresh(musique)
    logger.info("Son %s proposé par l'utilisateur %s", musique.id, current_user.id)
    schedule_download(musique)  # fichier envoyé : volume normalisé en arrière-plan
    return musique


@router.get("/mine", response_model=list[Musique])
def mes_propositions(
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    """Sons proposés par l'utilisateur connecté, quel que soit leur statut."""
    statement = (
        select(Musique)
        .options(joinedload(cast(Any, Musique.organisation)).joinedload(cast(Any, Organisation.parent)))
        .where(Musique.uploader_id == current_user.id, col(Musique.date_suppression).is_(None))
        .order_by(col(Musique.date_creation).desc())
    )
    return _apply_fallback_covers(list(session.exec(statement).all()))


@router.get("/admin/all", response_model=list[Musique])
def get_all_sons_admin(
    session: Session = Depends(get_session),
    _admin: User = Depends(require_admin),
):
    """Modération : tous les sons, quel que soit leur statut (en attente, refusés, masqués...)."""
    statement = (
        select(Musique)
        .options(joinedload(cast(Any, Musique.organisation)).joinedload(cast(Any, Organisation.parent)))
        .where(col(Musique.date_suppression).is_(None))
        .order_by(col(Musique.date_creation).desc())
    )
    return _apply_fallback_covers(list(session.exec(statement).all()))


@router.get("/{id}", response_model=Musique)
def get_musique_par_id(
    id: int,
    session: Session = Depends(get_session),
    claims: dict | None = Depends(get_token_claims),
):
    """Récupère une musique par son ID (validée uniquement, sauf pour les admins)."""
    statement = (
        select(Musique)
        .join(Organisation)
        .options(
            joinedload(cast(Any, Musique.organisation))
            .joinedload(cast(Any, Organisation.parent))
        )
        .where(Musique.id == id, col(Musique.date_suppression).is_(None))
    )
    if not (claims and is_admin(claims)):
        statement = statement.where(
            Musique.status == StatutMusique.VALIDEE,
            Organisation.status == StatutOrganisation.PUBLIC,
        )

    result = session.exec(statement).first()
    if not result:
        raise HTTPException(status_code=404, detail="Musique introuvable")

    result = _ensure_mp3_for_youtube_track(result, session)
    return _apply_fallback_covers([result])[0]


@router.patch("/{son_id}", response_model=Musique)
def update_son(
    son_id: int,
    titre: str | None = Form(None),
    organisation_id: int | None = Form(None),
    lien_ext: str | None = Form(None),
    status: str | None = Form(None),
    liked: int | None = Form(None),
    vues: int | None = Form(None),
    audio_file: UploadFile | None = File(None),
    cover_file: UploadFile | None = File(None),
    remove_cover: bool = Form(False),
    session: Session = Depends(get_session),
    _admin: User = Depends(require_admin),
):
    db_son = session.get(Musique, son_id)
    if not db_son:
        raise HTTPException(status_code=404, detail="Musique introuvable")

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
    if status is not None and coerced_status is None:
        raise HTTPException(status_code=400, detail="Statut inconnu")
    if coerced_status is not None:
        db_son.status = coerced_status
        if coerced_status == StatutMusique.VALIDEE and db_son.date_publication is None:
            db_son.date_publication = utc_now()  # première mise en ligne

    # Remplacement du fichier (ex. meilleure qualité) : titre, dates, likes et vues ne changent pas.
    # Validation (format, taille, contenu) + nom unique ; erreur 413/415 sinon
    old_audio = db_son.audio_url
    if audio_file is not None and audio_file.filename:
        db_son.audio_url = save_audio(audio_file)
        db_son.audio_normalise = False  # le nouveau fichier sera normalisé
        db_son.duree = None  # et sa durée mesurée
    # Les utilisateurs ne peuvent pas changer la cover d'un son envoyé : seuls les admins, ici
    old_cover = db_son.cover
    if cover_file is not None and cover_file.filename:
        db_son.cover = save_cover(cover_file)
    elif remove_cover:
        db_son.cover = None  # le logo de l'organisation sera affiché à la place

    session.add(db_son)
    session.commit()
    session.refresh(db_son)
    if old_cover != db_son.cover:
        delete_cover(old_cover)
    # Ancien fichier effacé s'il n'est plus utilisé (jamais les sons de démo de media/seeds)
    if old_audio and old_audio != db_son.audio_url and not session.exec(
        select(Musique.id).where(Musique.audio_url == old_audio)
    ).first():
        delete_audio(old_audio)
    # Son validé avec seulement un lien YouTube : le MP3 est téléchargé maintenant
    schedule_download(db_son)
    return db_son


@router.delete("/{son_id}", status_code=204)
def delete_son(
    son_id: int,
    session: Session = Depends(get_session),
    _admin: User = Depends(require_admin),
):
    """
    Modération : supprime définitivement un son (base + fichiers envoyés).
    Il disparaît aussi des likes, playlists, historiques et vedettes.
    """
    db_son = session.get(Musique, son_id)
    if not db_son:
        raise HTTPException(status_code=404, detail="Musique introuvable")
    audio_url, cover = db_son.audio_url, db_son.cover

    for link_table in (PlaylistMusique, LikedMusique, ListenHistory, EcouteEnCours, Vedette, Signalement):
        session.execute(sa_delete(link_table).where(col(link_table.musique_id) == son_id))
    session.delete(db_son)
    session.commit()

    # Un même fichier peut servir à plusieurs sons (doublons) : on le garde dans ce cas
    if audio_url and not session.exec(select(Musique.id).where(Musique.audio_url == audio_url)).first():
        delete_audio(audio_url)
    if cover and not session.exec(select(Musique.id).where(Musique.cover == cover)).first():
        delete_cover(cover)
    logger.info("Son %s supprimé par la modération", son_id)


class LikeState(SQLModel):
    liked: bool
    likes: int


def _like_state(session: Session, son_id: int, liked: bool) -> LikeState:
    session.commit()
    db_son = session.get(Musique, son_id)
    return LikeState(liked=liked, likes=db_son.liked if db_son else 0)


def _get_visible_son(session: Session, son_id: int) -> Musique:
    db_son = session.get(Musique, son_id)
    if not db_son or db_son.status != StatutMusique.VALIDEE or db_son.date_suppression is not None:
        raise HTTPException(status_code=404, detail="Musique introuvable")
    return db_son


@router.put("/{son_id}/like", response_model=LikeState)
def like_son(
    son_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    """
    Like (= ajout aux « Titres likés »). La clé primaire (user_id, musique_id) garantit
    un seul like par personne : liker deux fois ne change rien, même en double-cliquant.
    """
    _get_visible_son(session, son_id)
    inserted = session.execute(
        sqlite_insert(LikedMusique)
        .values(user_id=current_user.id, musique_id=son_id)
        .on_conflict_do_nothing()
    )
    if cast(CursorResult, inserted).rowcount == 1:
        # Compteur mis à jour en SQL, dans la même transaction que le like
        session.execute(sa_update(Musique).where(col(Musique.id) == son_id).values(liked=col(Musique.liked) + 1))
    return _like_state(session, son_id, liked=True)


@router.delete("/{son_id}/like", response_model=LikeState)
def unlike_son(
    son_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    """Retire le like (et donc le son des « Titres likés ») ; sans effet s'il n'y en avait pas."""
    deleted = session.execute(
        sa_delete(LikedMusique).where(
            col(LikedMusique.user_id) == current_user.id, col(LikedMusique.musique_id) == son_id
        )
    )
    if cast(CursorResult, deleted).rowcount == 1:
        session.execute(
            sa_update(Musique)
            .where(col(Musique.id) == son_id, col(Musique.liked) > 0)
            .values(liked=col(Musique.liked) - 1)
        )
    return _like_state(session, son_id, liked=False)
