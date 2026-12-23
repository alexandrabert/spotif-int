"""Vedettes automatiques : la dernière musique publiée (et la précédente si les deux sont des listes)."""

from datetime import UTC, datetime, timedelta

import pytest
from conftest import bearer, make_token
from sqlmodel import Session, select

from core import db
from models.models import Musique, Organisation, StatutMusique, TypeOrganisation

# Dans le futur : ces musiques sont forcément les plus récentes de la base de test
FUTUR = datetime(2100, 1, 1, tzinfo=UTC)


def org_id(type_: TypeOrganisation, index: int = 0) -> int:
    with Session(db.engine) as session:
        orgs = session.exec(select(Organisation).where(Organisation.type == type_).order_by(Organisation.id)).all()
        return orgs[index].id  # type: ignore[return-value]


def org_named(nom: str) -> int:
    with Session(db.engine) as session:
        return session.exec(select(Organisation.id).where(Organisation.nom == nom)).one()  # type: ignore[return-value]


@pytest.fixture
def publish():
    """Publie des musiques de test (de la plus ancienne à la plus récente) et les retire ensuite."""
    created: list[int] = []

    def _publish(*organisations: int) -> list[int]:
        with Session(db.engine) as session:
            for organisation in organisations:
                son = Musique(
                    titre=f"Vedette test {len(created)}",
                    organisation_id=organisation,
                    uploader_id=1,
                    status=StatutMusique.VALIDEE,
                    date_publication=FUTUR + timedelta(minutes=len(created)),
                )
                session.add(son)
                session.commit()
                created.append(son.id)  # type: ignore[arg-type]
        return created[-len(organisations):]

    yield _publish
    with Session(db.engine) as session:
        for son_id in created:
            son = session.get(Musique, son_id)
            if son:
                session.delete(son)
        session.commit()


def ids(client, path, headers=None) -> list[int]:
    response = client.get(path, headers=headers)
    assert response.status_code == 200
    return [m["id"] for m in response.json()]


def test_la_derniere_musique_publiee_est_en_vedette(client, publish):
    _, derniere = publish(org_id(TypeOrganisation.club), org_id(TypeOrganisation.association))
    assert ids(client, "/sons/vedettes") == [derniere]


def test_deux_musiques_de_listes_a_la_suite_sont_toutes_les_deux_en_vedette(client, publish):
    avant, derniere = publish(org_named("Hypnøs"), org_named("Irkall"))
    assert ids(client, "/sons/vedettes") == [derniere, avant]


def test_les_mandats_de_club_ne_comptent_pas_comme_des_listes(client, publish):
    """Le crew d'INTv a un mandat annuel, mais pas de campagne : une seule vedette."""
    _, derniere = publish(org_named("Pinia Crewlada"), org_named("Irkall"))
    assert [m["id"] for m in client.get("/sons/vedettes").json()] == [derniere]


def test_une_seule_vedette_si_la_precedente_n_est_pas_une_liste(client, publish):
    _, derniere = publish(org_id(TypeOrganisation.club), org_id(TypeOrganisation.liste))
    assert ids(client, "/sons/vedettes") == [derniere]


def test_une_seule_vedette_si_la_derniere_n_est_pas_une_liste(client, publish):
    _, derniere = publish(org_id(TypeOrganisation.liste), org_id(TypeOrganisation.club))
    assert ids(client, "/sons/vedettes") == [derniere]


def test_les_vedettes_ne_sont_pas_dans_les_derniers_ajouts(client, publish):
    avant, derniere = publish(org_named("Hypnøs"), org_named("Irkall"))
    recent = ids(client, "/sons/recent")
    assert avant not in recent and derniere not in recent
    assert len(recent) == 7


def test_les_derniers_ajouts_commencent_apres_l_unique_vedette(client, publish):
    troisieme, avant, derniere = publish(*[org_id(TypeOrganisation.club)] * 3)
    assert ids(client, "/sons/vedettes") == [derniere]
    assert ids(client, "/sons/recent")[:2] == [avant, troisieme]


def test_la_publication_compte_a_la_validation_pas_a_la_proposition(client, admin_headers):
    with Session(db.engine) as session:
        # Proposée il y a longtemps, validée maintenant : elle passe en premier
        son = Musique(
            titre="Validée tard", organisation_id=org_id(TypeOrganisation.club), uploader_id=1,
            status=StatutMusique.EN_ATTENTE, date_creation=datetime(2000, 1, 1, tzinfo=UTC),
        )
        session.add(son)
        session.commit()
        son_id = son.id
    try:
        assert client.patch(f"/sons/{son_id}", data={"status": "validee"}, headers=admin_headers).status_code == 200
        assert ids(client, "/sons/vedettes") == [son_id]

        # Masquer puis republier ne change pas la date de première publication
        with Session(db.engine) as session:
            publiee = session.get(Musique, son_id).date_publication  # type: ignore[union-attr]
        client.patch(f"/sons/{son_id}", data={"status": "masquee"}, headers=admin_headers)
        client.patch(f"/sons/{son_id}", data={"status": "validee"}, headers=admin_headers)
        with Session(db.engine) as session:
            assert session.get(Musique, son_id).date_publication == publiee  # type: ignore[union-attr]
    finally:
        with Session(db.engine) as session:
            session.delete(session.get(Musique, son_id))
            session.commit()


def test_plus_de_gestion_manuelle_des_vedettes(client, admin_headers):
    assert client.get("/sons/admin/vedettes", headers=admin_headers).status_code in (404, 405, 422)
    assert client.put("/sons/1/vedette", headers=admin_headers).status_code in (404, 405)
    assert client.delete("/sons/1/vedette", headers=admin_headers).status_code in (404, 405)
    user = bearer(make_token(sub="uuid-fan", username="fan"))
    assert client.get("/sons/vedettes", headers=user).status_code == 200
