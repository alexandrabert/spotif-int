"""Signalement d'un son par les utilisateurs, traité par la modération."""

import logging
from collections import defaultdict
from datetime import datetime
from typing import Any, List, Optional, cast

from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import field_validator
from sqlalchemy import delete
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.orm import joinedload
from sqlmodel import Session, SQLModel, col, select

from api.sons import _apply_fallback_covers, _get_visible_son
from core.auth import get_current_user, require_admin
from core.db import get_session
from models.models import Musique, Organisation, Signalement, User

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/sons", tags=["Signalements"])

MOTIFS = {
    "mauvaise_info": "Mauvais titre ou mauvaise organisation",
    "son": "Problème de son (coupé, trop faible, illisible)",
    "droits": "Droits d'auteur",
    "autre": "Autre",
}
COMMENTAIRE_MAX = 300


class SignalementIn(SQLModel):
    motif: str
    commentaire: Optional[str] = None

    @field_validator("motif")
    @classmethod
    def _motif_connu(cls, value: str) -> str:
        if value not in MOTIFS:
            raise ValueError("Motif inconnu")
        return value

    @field_validator("commentaire")
    @classmethod
    def _clean(cls, value: Optional[str]) -> Optional[str]:
        value = " ".join((value or "").split())
        if len(value) > COMMENTAIRE_MAX:
            raise ValueError(f"Commentaire trop long ({COMMENTAIRE_MAX} caractères maximum)")
        return value or None


class SignalementDetail(SQLModel):
    motif: str
    libelle: str
    commentaire: Optional[str] = None
    date: datetime


class SonSignale(SQLModel):
    musique: Musique
    nb: int
    signalements: List[SignalementDetail]


@router.get("/signalements/motifs")
def motifs() -> dict[str, str]:
    return MOTIFS


@router.post("/{son_id}/signalement", status_code=204)
def signaler(
    son_id: int,
    payload: SignalementIn,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    """Signale un son en ligne. Signaler à nouveau remplace son propre signalement (pas de doublon)."""
    _get_visible_son(session, son_id)
    values = dict(user_id=current_user.id, musique_id=son_id, motif=payload.motif,
                  commentaire=payload.commentaire, date=datetime.utcnow())
    statement = sqlite_insert(Signalement).values(**values)
    session.execute(statement.on_conflict_do_update(
        index_elements=["user_id", "musique_id"],
        set_={"motif": statement.excluded.motif, "commentaire": statement.excluded.commentaire,
              "date": statement.excluded.date},
    ))
    session.commit()
    logger.info("Son %s signalé (%s)", son_id, payload.motif)
    return Response(status_code=204)


@router.get("/admin/signalements", response_model=List[SonSignale])
def sons_signales(
    session: Session = Depends(get_session),
    _admin: User = Depends(require_admin),
):
    """Modération : sons signalés, les plus signalés d'abord. Les auteurs des signalements ne sont pas affichés."""
    rows = session.exec(select(Signalement).order_by(col(Signalement.date).desc())).all()
    par_son: dict[int, list[Signalement]] = defaultdict(list)
    for row in rows:
        par_son[row.musique_id].append(row)
    if not par_son:
        return []
    musiques = {
        m.id: m
        for m in session.exec(
            select(Musique)
            .options(joinedload(cast(Any, Musique.organisation)).joinedload(cast(Any, Organisation.parent)))
            .where(col(Musique.id).in_(par_son.keys()))
        ).all()
    }
    _apply_fallback_covers(list(musiques.values()))
    result = [
        SonSignale(
            musique=musiques[son_id],
            nb=len(items),
            signalements=[
                SignalementDetail(motif=s.motif, libelle=MOTIFS.get(s.motif, s.motif), commentaire=s.commentaire, date=s.date)
                for s in items
            ],
        )
        for son_id, items in par_son.items()
        if son_id in musiques
    ]
    return sorted(result, key=lambda r: -r.nb)


@router.delete("/{son_id}/signalements", status_code=204)
def ignorer_signalements(
    son_id: int,
    session: Session = Depends(get_session),
    _admin: User = Depends(require_admin),
):
    """Modération : le son est conforme, on efface ses signalements."""
    if session.get(Musique, son_id) is None:
        raise HTTPException(status_code=404, detail="Musique introuvable")
    session.execute(delete(Signalement).where(col(Signalement.musique_id) == son_id))
    session.commit()
    return Response(status_code=204)
