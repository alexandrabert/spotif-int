"""Hiérarchie des organisations : règles de rattachement, tag « Mandat », Irkall."""

import json

import pytest
from sqlalchemy import create_engine
from sqlmodel import Session, select

from core import db
from models.models import Organisation
from models.models import TypeOrganisation as T
from services.organisations import HierarchyError, can_have_logo, check_hierarchy


def org(type_: T, **kwargs) -> Organisation:
    return Organisation(nom=kwargs.pop("nom", "x"), type=type_, **kwargs)


@pytest.mark.parametrize(
    "type_, parent_type",
    [
        (T.association, None),
        (T.club, None),  # club indépendant
        (T.club, T.association),
        (T.liste, T.association),
        (T.mandat, T.association),
        (T.mandat, T.club),
        (T.crew, T.club),  # crews d'INTv
    ],
)
def test_rattachements_autorises(type_, parent_type):
    parent = org(parent_type, nom="parent") if parent_type else None
    check_hierarchy(org(type_), parent)


@pytest.mark.parametrize(
    "type_, parent_type",
    [
        (T.association, T.association),
        (T.club, T.club),
        (T.club, T.mandat),
        (T.liste, None),
        (T.liste, T.club),
        (T.mandat, None),
        (T.mandat, T.mandat),  # pas de 4e niveau
        (T.mandat, T.liste),
        (T.crew, None),
        (T.crew, T.association),
        (T.crew, T.crew),
    ],
)
def test_rattachements_refuses(type_, parent_type):
    parent = org(parent_type, nom="parent") if parent_type else None
    with pytest.raises(HierarchyError):
        check_hierarchy(org(type_), parent)


@pytest.mark.parametrize(
    "type_, parent_type, logo",
    [
        (T.association, None, True),
        (T.club, None, True),
        (T.club, T.association, True),
        (T.liste, T.association, True),  # listes de campagne
        (T.mandat, T.association, True),  # liste élue
        (T.mandat, T.club, False),  # mandat annuel d'un club
        (T.crew, T.club, False),  # crew d'INTv
    ],
)
def test_qui_a_un_logo(type_, parent_type, logo):
    assert can_have_logo(type_, parent_type) is logo


def test_fixtures_respectent_la_hierarchie():
    with Session(db.engine) as session:
        orgs = session.exec(select(Organisation)).all()
        for o in orgs:
            check_hierarchy(o, session.get(Organisation, o.parent_id) if o.parent_id else None)


def test_bde_listes_et_mandats(client):
    """Irkall (élue cette année) et Lycan (avant) sont des mandats du BDE ; Hypnøs, une liste."""
    with Session(db.engine) as session:
        types = {o.nom: o.type for o in session.exec(select(Organisation)).all()}
        irkall = session.exec(select(Organisation).where(Organisation.nom == "Irkall")).one()
        bde = session.get(Organisation, irkall.parent_id)
        assert bde is not None and bde.nom == "BDE et Listes"
    assert (types["Irkall"], types["Lycan"], types["Hypnøs"]) == (T.mandat, T.mandat, T.liste)

    choix = {o["nom"]: o for o in client.get("/organisations/choix").json()}
    assert choix["Irkall"]["parent_id"] == choix["BDE et Listes"]["id"]


def test_base_existante_migree_et_completee(tmp_path, monkeypatch):
    """Ancienne base sans colonne `elue` ni Irkall : le démarrage ajoute les deux sans rien modifier."""
    old = create_engine(f"sqlite:///{tmp_path / 'old.db'}")
    with old.begin() as conn:
        conn.exec_driver_sql(
            "CREATE TABLE organisation (id INTEGER PRIMARY KEY, nom VARCHAR UNIQUE NOT NULL, type VARCHAR NOT NULL,"
            " lien VARCHAR, logo VARCHAR, status VARCHAR NOT NULL, parent_id INTEGER, date_creation DATETIME NOT NULL,"
            " date_suppression DATETIME, color VARCHAR)"
        )
        conn.exec_driver_sql(
            "INSERT INTO organisation VALUES (1, 'BDE et Listes', 'association', NULL, '/logos/perso.png', 'PUBLIC',"
            " NULL, '2023-10-26 10:00:00', NULL, NULL)"
        )
    monkeypatch.setattr(db, "engine", old)
    db._migrate_organisation_table()
    db._migrate_organisation_table()  # idempotent

    fixtures = tmp_path / "fixtures.json"
    fixtures.write_text(json.dumps(json.loads((db.DATA_DIR / "fixtures.json").read_text())), encoding="utf-8")
    with Session(old) as session:
        db._add_missing_fixture_organisations(session, fixtures)
        db._add_missing_fixture_organisations(session, fixtures)  # pas de doublon

        orgs = {o.nom: o for o in session.exec(select(Organisation)).all()}
        assert orgs["BDE et Listes"].logo == "/logos/perso.png"  # existante non modifiée
        assert orgs["Irkall"].type == T.mandat and orgs["Irkall"].parent_id == 1
        assert orgs["INTv"].parent_id == 1
        assert len(orgs) == len(json.loads(fixtures.read_text())["organisations"])


def test_liste_elue_devient_mandat(tmp_path, monkeypatch):
    """Ancien tag « liste élue » : la liste devient le mandat de son asso."""
    old = create_engine(f"sqlite:///{tmp_path / 'old.db'}")
    with old.begin() as conn:
        conn.exec_driver_sql(
            "CREATE TABLE organisation (id INTEGER PRIMARY KEY, nom VARCHAR UNIQUE NOT NULL, type VARCHAR NOT NULL,"
            " parent_id INTEGER, elue BOOLEAN NOT NULL DEFAULT 0)"
        )
        conn.exec_driver_sql(
            "INSERT INTO organisation VALUES (1, 'BDE et Listes', 'association', NULL, 0),"
            " (2, 'Irkall', 'liste', 1, 1), (3, 'Hypnøs', 'liste', 1, 0)"
        )
    monkeypatch.setattr(db, "engine", old)
    db._migrate_organisation_table()
    with old.connect() as conn:
        rows = {nom: (type_, elue) for nom, type_, elue in conn.exec_driver_sql("SELECT nom, type, elue FROM organisation")}
    assert rows["Irkall"] == ("mandat", 0)
    assert rows["Hypnøs"] == ("liste", 0)
