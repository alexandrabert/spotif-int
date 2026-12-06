"""Visibilité des sons (statut VALIDEE) et GET /sons/{id}."""

import pytest
from sqlmodel import Session, select

import core.db as db
from models.models import Musique, StatutMusique, User


@pytest.fixture
def son_en_attente():
    with Session(db.engine) as session:
        modele = session.exec(select(Musique).where(Musique.status == StatutMusique.VALIDEE)).first()
        uploader = session.exec(select(User)).first()
        son = Musique(
            titre="Son pas encore validé",
            organisation_id=modele.organisation_id,
            uploader_id=uploader.id,
            status=StatutMusique.EN_ATTENTE,
        )
        session.add(son)
        session.commit()
        session.refresh(son)
        yield son
        session.delete(son)
        session.commit()


def test_get_son_par_id_renvoie_un_objet(client):
    with Session(db.engine) as session:
        son = session.exec(select(Musique).where(Musique.status == StatutMusique.VALIDEE)).first()
    response = client.get(f"/sons/{son.id}")
    assert response.status_code == 200
    assert response.json()["id"] == son.id  # un objet, plus une liste (ancienne erreur 500)


def test_son_en_attente_invisible_du_public(client, son_en_attente):
    assert client.get(f"/sons/{son_en_attente.id}").status_code == 404
    ids = [s["id"] for s in client.get(f"/sons/organisation/{son_en_attente.organisation_id}").json()]
    assert son_en_attente.id not in ids


def test_son_en_attente_visible_des_admins(client, admin_headers, son_en_attente):
    assert client.get(f"/sons/{son_en_attente.id}", headers=admin_headers).status_code == 200
    ids = [s["id"] for s in client.get("/sons/admin/all", headers=admin_headers).json()]
    assert son_en_attente.id in ids
