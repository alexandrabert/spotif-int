"""Ajout d'organisations par un admin (parent, type, logo) et crews d'INTv."""

import io

import pytest
from PIL import Image
from sqlalchemy import create_engine
from sqlmodel import Session, select

from core import db
from models.models import Organisation
from models.models import TypeOrganisation as T
from services import uploads


def png(size=(800, 400)) -> bytes:
    buffer = io.BytesIO()
    Image.new("RGBA", size, (255, 0, 0, 128)).save(buffer, "PNG")
    return buffer.getvalue()


def org_id(nom: str) -> int:
    with Session(db.engine) as session:
        return session.exec(select(Organisation.id).where(Organisation.nom == nom)).one()


@pytest.fixture
def cleanup():
    noms: list[str] = []
    yield noms
    with Session(db.engine) as session:
        for o in session.exec(select(Organisation).where(Organisation.nom.in_(noms))).all():  # type: ignore[attr-defined]
            session.delete(o)
        session.commit()


def create(client, headers, data: dict, logo: tuple | None = None):
    files = {"logo_file": logo} if logo else None
    return client.post("/organisations", data=data, files=files, headers=headers)


def test_pinia_crewlada_est_un_crew_d_intv():
    with Session(db.engine) as session:
        pinia = session.exec(select(Organisation).where(Organisation.nom == "Pinia Crewlada")).one()
        assert pinia.type == T.crew
        assert pinia.parent_id == org_id("INTv")


def test_bpm_et_absinthe_clubs_du_bde():
    bde = org_id("BDE et Listes")
    with Session(db.engine) as session:
        for nom in ("BPM", "Absinthe"):
            club = session.exec(select(Organisation).where(Organisation.nom == nom)).one()
            assert (club.type, club.parent_id) == (T.club, bde)


def test_ajout_liste_bde_avec_logo(client, admin_headers, cleanup):
    cleanup.append("Nouvelle Liste")
    data = {"nom": " Nouvelle Liste ", "type": "liste", "parent_id": str(org_id("BDE et Listes"))}
    response = create(client, admin_headers, data, ("logo.png", png(), "image/png"))
    assert response.status_code == 201, response.text
    body = response.json()
    assert body["nom"] == "Nouvelle Liste"
    assert body["logo"].startswith("media/uploads/logos/") and body["logo"].endswith(".webp")
    with Image.open(uploads.LOGO_DIR / body["logo"].rsplit("/", 1)[1]) as logo:
        assert logo.size == (512, 256)  # réduit sans recadrage
        assert logo.mode == "RGBA"  # transparence gardée


def test_ajout_crew_intv_sans_logo(client, admin_headers, cleanup):
    cleanup.append("Nouveau Crew")
    data = {"nom": "Nouveau Crew", "type": "crew", "parent_id": str(org_id("INTv"))}
    response = create(client, admin_headers, data)
    assert response.status_code == 201
    assert response.json()["logo"] is None

    cleanup.append("Crew avec logo")
    data = {"nom": "Crew avec logo", "type": "crew", "parent_id": str(org_id("INTv"))}
    assert create(client, admin_headers, data, ("logo.png", png(), "image/png")).status_code == 400


def test_rattachement_impossible_refuse(client, admin_headers, cleanup):
    cleanup.append("Crew perdu")
    data = {"nom": "Crew perdu", "type": "crew", "parent_id": str(org_id("BDE et Listes"))}
    assert create(client, admin_headers, data).status_code == 400
    assert create(client, admin_headers, {"nom": "Liste seule", "type": "liste"}).status_code == 400


def test_nom_deja_pris(client, admin_headers):
    assert create(client, admin_headers, {"nom": "intv", "type": "club"}).status_code == 409


def test_reserve_aux_admins(client, user_headers):
    assert create(client, user_headers, {"nom": "Pirate", "type": "club"}).status_code == 403
    assert create(client, {}, {"nom": "Pirate", "type": "club"}).status_code == 401


@pytest.mark.parametrize(
    "svg",
    [
        b'<svg xmlns="http://www.w3.org/2000/svg"><script>alert(1)</script></svg>',
        b'<svg xmlns="http://www.w3.org/2000/svg" onload="alert(1)"/>',
        b'<svg xmlns="http://www.w3.org/2000/svg" xmlns:x="http://www.w3.org/1999/xlink"><image x:href="https://evil.fr/a.png"/></svg>',
        b'<svg xmlns="http://www.w3.org/2000/svg"><rect style="fill:url(https://evil.fr/a)"/></svg>',
        b'<!DOCTYPE svg [<!ENTITY a "aaaa">]><svg xmlns="http://www.w3.org/2000/svg">&a;</svg>',
        b"<html><body>pas un svg</body></html>",
    ],
)
def test_logo_svg_dangereux_refuse(client, admin_headers, svg):
    response = client.put(f"/organisations/{org_id('BDA')}/logo", files={"logo_file": ("logo.svg", svg, "image/svg+xml")},
                          headers=admin_headers)
    assert response.status_code == 415


def test_changer_logo_supprime_l_ancien(client, admin_headers):
    svg = b'<svg xmlns="http://www.w3.org/2000/svg"><defs><linearGradient id="g"/></defs><rect fill="url(#g)"/></svg>'
    bda = org_id("BDA")
    with Session(db.engine) as session:
        ancien_logo = session.get(Organisation, bda).logo
    try:
        first = client.put(f"/organisations/{bda}/logo", files={"logo_file": ("a.svg", svg, "image/svg+xml")}, headers=admin_headers)
        assert first.status_code == 200, first.text
        first_file = uploads.LOGO_DIR / first.json()["logo"].rsplit("/", 1)[1]
        assert first_file.read_bytes() == svg

        second = client.put(f"/organisations/{bda}/logo", files={"logo_file": ("b.png", png(), "image/png")}, headers=admin_headers)
        assert second.status_code == 200
        assert not first_file.exists()
    finally:
        with Session(db.engine) as session:
            o = session.get(Organisation, bda)
            o.logo = ancien_logo
            session.add(o)
            session.commit()

    crew = org_id("Pinia Crewlada")
    response = client.put(f"/organisations/{crew}/logo", files={"logo_file": ("b.png", png(), "image/png")}, headers=admin_headers)
    assert response.status_code == 400


def test_migration_mandats_intv_en_crews(tmp_path, monkeypatch):
    old = create_engine(f"sqlite:///{tmp_path / 'old.db'}")
    with old.begin() as conn:
        conn.exec_driver_sql(
            "CREATE TABLE organisation (id INTEGER PRIMARY KEY, nom VARCHAR UNIQUE NOT NULL, type VARCHAR NOT NULL,"
            " parent_id INTEGER, elue BOOLEAN NOT NULL DEFAULT 0)"
        )
        conn.exec_driver_sql(
            "INSERT INTO organisation VALUES (1, 'BDE et Listes', 'association', NULL, 0), (2, 'INTv', 'club', 1, 0),"
            " (3, 'Pinia Crewlada', 'mandat', 2, 0), (4, 'ASINT', 'association', NULL, 0), (5, 'Bureau 2026', 'mandat', 4, 0)"
        )
    monkeypatch.setattr(db, "engine", old)
    db._migrate_organisation_table()
    db._migrate_organisation_table()  # idempotent
    with old.connect() as conn:
        types = dict(conn.exec_driver_sql("SELECT nom, type FROM organisation").fetchall())
    assert types["Pinia Crewlada"] == "crew"
    assert types["Bureau 2026"] == "mandat"  # les mandats des autres assos ne changent pas


def test_mandat_du_bde_avec_logo_mais_pas_celui_d_un_club(client, admin_headers, cleanup):
    cleanup.extend(["Liste gagnante", "Mandat de club"])
    bde = {"nom": "Liste gagnante", "type": "mandat", "parent_id": str(org_id("BDE et Listes"))}
    assert create(client, admin_headers, bde, ("logo.png", png(), "image/png")).status_code == 201
    club = {"nom": "Mandat de club", "type": "mandat", "parent_id": str(org_id("BPM"))}
    assert create(client, admin_headers, club, ("logo.png", png(), "image/png")).status_code == 400
    assert create(client, admin_headers, club).status_code == 201


def test_elire_une_liste(client, admin_headers, user_headers, cleanup):
    cleanup.append("Liste candidate")
    data = {"nom": "Liste candidate", "type": "liste", "parent_id": str(org_id("BDE et Listes"))}
    liste = create(client, admin_headers, data).json()
    assert client.post(f"/organisations/{liste['id']}/elire", headers=user_headers).status_code == 403
    response = client.post(f"/organisations/{liste['id']}/elire", headers=admin_headers)
    assert response.status_code == 200
    assert response.json()["type"] == "mandat"
    # Déjà élue (ou pas une liste) : refusé
    assert client.post(f"/organisations/{liste['id']}/elire", headers=admin_headers).status_code == 400
