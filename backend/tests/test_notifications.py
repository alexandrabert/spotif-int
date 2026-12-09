"""Rappels annuels des administrateurs (juin, septembre, novembre)."""

from datetime import date

import pytest
from sqlmodel import Session, delete, select

from conftest import bearer, make_token
from core.db import engine
from models.models import Notification, Organisation, StatutOrganisation
from services.notifications import run_scheduled


@pytest.fixture(autouse=True)
def _intv_visible_et_sans_notification():
    def reset():
        with Session(engine) as session:
            session.exec(delete(Notification))
            intv = session.exec(select(Organisation).where(Organisation.nom == "INTv")).one()
            intv.status = StatutOrganisation.PUBLIC
            session.add(intv)
            session.commit()
    reset()
    yield
    reset()


def intv_status() -> StatutOrganisation:
    with Session(engine) as session:
        return session.exec(select(Organisation).where(Organisation.nom == "INTv")).one().status


def run(day: date) -> None:
    with Session(engine) as session:
        run_scheduled(session, day)


def notifications(client, admin_headers) -> list[dict]:
    response = client.get("/notifications", headers=admin_headers)
    assert response.status_code == 200
    return response.json()


def test_reservees_aux_admins(client):
    user = bearer(make_token(sub="uuid-curieux", username="curieux"))
    assert client.get("/notifications", headers=user).status_code == 403
    assert client.get("/notifications").status_code == 401


def test_novembre_rappel_logos_une_seule_fois(client, admin_headers):
    run(date(2026, 11, 2))
    run(date(2026, 11, 20))  # redémarrage dans le mois : pas de doublon
    liste = notifications(client, admin_headers)
    assert [n["titre"] for n in liste] == ["Logos des listes de campagne"]
    assert "SVG" in liste[0]["message"] and liste[0]["action_libelle"] is None

    assert client.post(f"/notifications/{liste[0]['id']}/traiter", headers=admin_headers).status_code == 200
    assert notifications(client, admin_headers) == []
    run(date(2026, 11, 28))  # déjà traitée cette année : ne revient pas
    assert notifications(client, admin_headers) == []
    run(date(2027, 11, 1))  # l'année suivante : nouveau rappel
    assert len(notifications(client, admin_headers)) == 1


def test_juin_desactive_intv_puis_septembre_propose_de_le_reactiver(client, admin_headers):
    run(date(2027, 6, 1))
    assert intv_status() == StatutOrganisation.PRIVE
    assert "INTv" in notifications(client, admin_headers)[0]["titre"]

    run(date(2027, 9, 1))
    rappel = next(n for n in notifications(client, admin_headers) if n["action_libelle"])
    assert rappel["action_libelle"] == "Réactiver INTv"
    response = client.post(f"/notifications/{rappel['id']}/action", headers=admin_headers)
    assert response.status_code == 200 and response.json()["traitee"]
    assert intv_status() == StatutOrganisation.PUBLIC


def test_juin_ne_remasque_pas_intv_reactive_a_la_main(client, admin_headers):
    run(date(2027, 6, 1))
    with Session(engine) as session:
        intv = session.exec(select(Organisation).where(Organisation.nom == "INTv")).one()
        intv.status = StatutOrganisation.PUBLIC
        session.add(intv)
        session.commit()
    run(date(2027, 6, 15))
    assert intv_status() == StatutOrganisation.PUBLIC


def test_septembre_sans_rappel_si_intv_deja_actif(client, admin_headers):
    run(date(2027, 9, 3))
    assert notifications(client, admin_headers) == []


def test_action_absente(client, admin_headers):
    run(date(2026, 11, 2))
    simple = notifications(client, admin_headers)[0]
    assert client.post(f"/notifications/{simple['id']}/action", headers=admin_headers).status_code == 400
    assert client.post("/notifications/999999/traiter", headers=admin_headers).status_code == 404
