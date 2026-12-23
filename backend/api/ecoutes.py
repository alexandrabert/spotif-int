"""
Vues des musiques : seules les écoutes complètes de comptes MiNET comptent.

  1. POST /sons/{id}/ecoute              → début de la lecture : le serveur note l'heure et renvoie
                                            un ticket (un seul ticket actif par personne)
  2. POST /sons/{id}/ecoute/{ticket}/fin → fin de la lecture : la vue est comptée si

     - le ticket est celui de cette personne et de ce son (à usage unique) ;
     - le temps écoulé, mesuré par le serveur, atteint 75 % de la durée du son
       (sauter à la fin ou envoyer une fausse durée ne sert à rien) ;
     - la personne a moins de 3 vues comptées sur ce son dans les dernières 24 h.

La durée vient de la base (mesurée une seule fois par ffprobe), jamais du navigateur.
"""

import logging
import secrets
from datetime import UTC, datetime, timedelta
from typing import cast

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import delete as sa_delete
from sqlalchemy import update as sa_update
from sqlalchemy.engine import CursorResult
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, SQLModel, col, func, select

from core.auth import get_current_user
from core.db import get_session
from models.models import (
    EcouteEnCours,
    ListenHistory,
    Musique,
    StatutMusique,
    User,
    utc_now,
)
from services.download_queue import ensure_duration

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/sons", tags=["Écoutes"])

PART_MINIMALE = 0.75  # part du son à écouter réellement
VUES_MAX_PAR_JOUR = 3  # par personne et par son, sur 24 h glissantes
FENETRE = timedelta(hours=24)
TICKET_MAX_AGE = timedelta(hours=6)  # tickets jamais rendus (onglet fermé...) : supprimés


class TicketEcoute(SQLModel):
    ticket: str


class FinEcoute(SQLModel):
    comptee: bool
    vues: int


def _as_utc(value: datetime) -> datetime:
    return value if value.tzinfo else value.replace(tzinfo=UTC)


@router.post("/{son_id}/ecoute", response_model=TicketEcoute, status_code=201)
def commencer_ecoute(
    son_id: int,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    son = session.get(Musique, son_id)
    if son is None or son.status != StatutMusique.VALIDEE or son.date_suppression is not None:
        raise HTTPException(status_code=404, detail="Musique introuvable")
    ensure_duration(session, son)  # mesurée maintenant si ce n'est pas encore fait

    # Un seul ticket actif par personne : en commencer un autre annule le précédent
    session.execute(sa_delete(EcouteEnCours).where(
        (col(EcouteEnCours.user_id) == user.id) | (col(EcouteEnCours.debut) < utc_now() - TICKET_MAX_AGE)
    ))
    ticket = EcouteEnCours(id=secrets.token_urlsafe(24), user_id=cast(int, user.id), musique_id=son_id)
    session.add(ticket)
    try:
        session.commit()
    except IntegrityError:  # deux débuts simultanés du même compte
        session.rollback()
        raise HTTPException(status_code=409, detail="Une autre écoute vient de commencer")
    return TicketEcoute(ticket=ticket.id)


@router.post("/{son_id}/ecoute/{ticket}/fin", response_model=FinEcoute)
def terminer_ecoute(
    son_id: int,
    ticket: str,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    ecoute = session.get(EcouteEnCours, ticket)
    if ecoute is None or ecoute.user_id != user.id or ecoute.musique_id != son_id:
        raise HTTPException(status_code=404, detail="Écoute introuvable")
    debut = _as_utc(ecoute.debut)

    # Usage unique, même si la fin est envoyée deux fois en même temps
    deleted = cast(CursorResult, session.execute(sa_delete(EcouteEnCours).where(col(EcouteEnCours.id) == ticket)))
    session.commit()
    son = session.get(Musique, son_id)
    if deleted.rowcount != 1 or son is None:
        raise HTTPException(status_code=404, detail="Écoute introuvable")

    now = utc_now()
    duree = son.duree
    ecoute_suffisante = bool(duree) and (now - debut).total_seconds() >= PART_MINIMALE * cast(float, duree)
    vues_du_jour = session.exec(
        select(func.count()).select_from(ListenHistory).where(
            ListenHistory.user_id == user.id,
            ListenHistory.musique_id == son_id,
            col(ListenHistory.timestamp) >= now - FENETRE,
        )
    ).one()
    if not ecoute_suffisante or vues_du_jour >= VUES_MAX_PAR_JOUR:
        return FinEcoute(comptee=False, vues=son.vues)

    session.add(ListenHistory(user_id=cast(int, user.id), musique_id=son_id, timestamp=now))
    session.execute(sa_update(Musique).where(col(Musique.id) == son_id).values(vues=col(Musique.vues) + 1))
    session.commit()
    session.refresh(son)
    return FinEcoute(comptee=True, vues=son.vues)
