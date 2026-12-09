"""
Notifications des administrateurs : rappels annuels créés automatiquement.

- Novembre : ajouter les logos (SVG) des nouvelles listes de campagne.
- Juin : INTv est désactivé (masqué) pour l'été, avec une notification.
- Septembre : rappel pour réactiver INTv (bouton dans la modération).

Chaque rappel a une clé unique par année : il n'est créé qu'une fois, même si le
serveur redémarre souvent ou tourne avec plusieurs workers.
"""

import logging
import threading
from datetime import date
from typing import Optional

from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, func, select

from models.models import Notification, Organisation, StatutOrganisation

logger = logging.getLogger(__name__)

INTV_NOM = "INTv"
CHECK_INTERVAL_S = 6 * 3600  # vérification toutes les 6 h (le mois peut changer sans redémarrage)

_stop = threading.Event()
_thread: Optional[threading.Thread] = None


def _find_org(session: Session, nom: str) -> Optional[Organisation]:
    return session.exec(select(Organisation).where(func.lower(Organisation.nom) == nom.lower())).first()


def _create(session: Session, notification: Notification) -> bool:
    """Crée la notification si sa clé n'existe pas encore. Renvoie True si elle vient d'être créée."""
    if session.exec(select(Notification.id).where(Notification.cle == notification.cle)).first():
        return False
    session.add(notification)
    try:
        session.commit()
    except IntegrityError:  # un autre worker l'a créée au même moment
        session.rollback()
        return False
    logger.info("Notification admin créée : %s", notification.cle)
    return True


def run_scheduled(session: Session, today: Optional[date] = None) -> None:
    """Crée les rappels du mois en cours (sans effet s'ils existent déjà)."""
    today = today or date.today()
    year = today.year

    if today.month == 11:
        _create(session, Notification(
            cle=f"logos-listes-{year}",
            titre="Logos des listes de campagne",
            message="Les listes de campagne sont connues : ajoute leurs logos en SVG (sinon en PNG).",
        ))

    if today.month == 6:
        intv = _find_org(session, INTV_NOM)
        created = _create(session, Notification(
            cle=f"intv-desactivation-{year}",
            titre="INTv désactivé pour l'été",
            message="Fin d'année : le club INTv a été masqué. Il faudra le réactiver en septembre.",
        ))
        # Désactivé une seule fois par an : si un admin le réactive en juin, on ne le remasque pas
        if created and intv and intv.status != StatutOrganisation.PRIVE:
            intv.status = StatutOrganisation.PRIVE
            session.add(intv)
            session.commit()
            logger.info("INTv masqué automatiquement (juin)")

    if today.month == 9:
        intv = _find_org(session, INTV_NOM)
        if intv and intv.status == StatutOrganisation.PRIVE:
            _create(session, Notification(
                cle=f"intv-reactivation-{year}",
                titre="Réactiver INTv",
                message="C'est la rentrée : le club INTv est toujours masqué.",
                action=f"reactiver-org:{intv.id}",
                action_libelle="Réactiver INTv",
            ))


def apply_action(session: Session, notification: Notification) -> None:
    """Exécute l'action proposée par une notification (puis la marque comme traitée)."""
    action = notification.action or ""
    if action.startswith("reactiver-org:"):
        org = session.get(Organisation, int(action.split(":", 1)[1]))
        if org:
            org.status = StatutOrganisation.PUBLIC
            session.add(org)
    else:
        raise ValueError("Cette notification n'a pas d'action")


def _loop() -> None:
    from core.db import engine

    while not _stop.is_set():
        try:
            with Session(engine) as session:
                run_scheduled(session)
        except Exception:  # le serveur doit continuer à tourner quoi qu'il arrive
            logger.exception("Vérification des notifications impossible")
        _stop.wait(CHECK_INTERVAL_S)


def start() -> None:
    global _thread
    if _thread is None:
        _stop.clear()
        _thread = threading.Thread(target=_loop, name="notifications", daemon=True)
        _thread.start()


def stop() -> None:
    global _thread
    _stop.set()
    _thread = None
