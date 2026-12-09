"""Notifications des administrateurs (rappels annuels, voir services/notifications.py)."""

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, SQLModel, col, select

from core.auth import require_admin
from core.db import get_session
from models.models import Notification, User, utc_now
from services import notifications as service

router = APIRouter(prefix="/notifications", tags=["notifications"])


class NotificationPublic(SQLModel):
    id: int
    titre: str
    message: str
    action_libelle: str | None
    date_creation: datetime
    traitee: bool


def _public(n: Notification) -> NotificationPublic:
    assert n.id is not None  # lu depuis la base
    return NotificationPublic(
        id=n.id, titre=n.titre, message=n.message, action_libelle=n.action_libelle if n.action else None,
        date_creation=n.date_creation, traitee=n.date_traitement is not None,
    )


@router.get("", response_model=list[NotificationPublic])
def list_notifications(
    session: Session = Depends(get_session),
    _admin: User = Depends(require_admin),
):
    """Notifications à traiter (les plus récentes d'abord)."""
    rows = session.exec(
        select(Notification)
        .where(col(Notification.date_traitement).is_(None))
        .order_by(col(Notification.date_creation).desc())
    ).all()
    return [_public(n) for n in rows]


def _get(session: Session, notification_id: int) -> Notification:
    notification = session.get(Notification, notification_id)
    if not notification:
        raise HTTPException(status_code=404, detail="Notification introuvable")
    return notification


@router.post("/{notification_id}/traiter", response_model=NotificationPublic)
def mark_done(
    notification_id: int,
    session: Session = Depends(get_session),
    _admin: User = Depends(require_admin),
):
    """Marque la notification comme traitée (elle disparaît pour tous les admins)."""
    notification = _get(session, notification_id)
    notification.date_traitement = notification.date_traitement or utc_now()
    session.add(notification)
    session.commit()
    return _public(notification)


@router.post("/{notification_id}/action", response_model=NotificationPublic)
def run_action(
    notification_id: int,
    session: Session = Depends(get_session),
    _admin: User = Depends(require_admin),
):
    """Exécute l'action de la notification (ex. réactiver INTv), puis la marque comme traitée."""
    notification = _get(session, notification_id)
    try:
        service.apply_action(session, notification)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    notification.date_traitement = utc_now()
    session.add(notification)
    session.commit()
    return _public(notification)
