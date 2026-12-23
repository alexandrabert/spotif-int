import fcntl
import os
from collections.abc import Generator
from logging import getLogger
from pathlib import Path

from sqlalchemy import event
from sqlmodel import Session, SQLModel, create_engine, select

# Import models so they are registered in metadata
from models import DatabaseVersion
from models.models import Musique, Organisation

logger = getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)  # Ensure data directory exists
DB_PATH = Path(os.getenv("DATABASE_PATH", DATA_DIR / "database.db"))

sqlite_url = f"sqlite:///{DB_PATH}"

engine = create_engine(
    sqlite_url,
    echo=False,
    # Les routes tournent dans un pool de threads : une connexion peut changer de thread
    connect_args={"check_same_thread": False, "timeout": 15},
    # 10 connexions gardées ouvertes et réutilisées, sans plafond en cas de pic.
    # Un plafond (< 40 threads de FastAPI) provoquait un interblocage sous charge :
    # les threads attendaient une connexion que personne ne pouvait libérer.
    pool_size=10,
    max_overflow=-1,
)


@event.listens_for(engine, "connect")
def _sqlite_pragmas(dbapi_connection, _record) -> None:
    """Réglages SQLite pour supporter plusieurs utilisateurs en même temps."""
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA journal_mode=WAL")  # lectures possibles pendant une écriture
    cursor.execute("PRAGMA synchronous=NORMAL")  # sûr avec WAL, beaucoup plus rapide
    cursor.execute("PRAGMA busy_timeout=15000")  # attend au lieu d'échouer si la base est verrouillée
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


def _migrate_user_table() -> None:
    """
    Ancien schéma "user" (keycloak_id INTEGER NOT NULL, admin, prenom, nom, email)
    -> nouveau schéma minimal (RGPD). On reconstruit la table car SQLite ne sait
    pas modifier une contrainte NOT NULL. Les anciens keycloak_id numériques des
    fixtures n'étaient pas de vrais identifiants : ils sont remis à NULL.
    """
    with engine.connect() as conn:
        columns = {row[1] for row in conn.exec_driver_sql('PRAGMA table_info("user")')}
    if not columns or columns == {"id", "keycloak_id", "username_minet"}:
        return

    logger.info("Migration de la table user vers le schéma minimal...")
    with engine.connect() as conn:
        conn.exec_driver_sql("PRAGMA foreign_keys=OFF")  # doit être hors transaction
        conn.commit()
        with conn.begin():
            conn.exec_driver_sql(
                'CREATE TABLE user_new ('
                " id INTEGER NOT NULL PRIMARY KEY,"
                " keycloak_id VARCHAR UNIQUE,"
                " username_minet VARCHAR NOT NULL UNIQUE)"
            )
            conn.exec_driver_sql(
                'INSERT INTO user_new (id, keycloak_id, username_minet) '
                "SELECT id, CASE WHEN typeof(keycloak_id) = 'text' THEN keycloak_id END, username_minet "
                'FROM "user"'
            )
            conn.exec_driver_sql('DROP TABLE "user"')
            conn.exec_driver_sql('ALTER TABLE user_new RENAME TO "user"')
            conn.exec_driver_sql('CREATE INDEX IF NOT EXISTS ix_user_keycloak_id ON "user" (keycloak_id)')
            conn.exec_driver_sql('CREATE INDEX IF NOT EXISTS ix_user_username_minet ON "user" (username_minet)')
        conn.exec_driver_sql("PRAGMA foreign_keys=ON")
        conn.commit()


def _add_boolean_column(table: str, column: str) -> None:
    """Ajoute une colonne booléenne (False par défaut) à une base existante."""
    with engine.connect() as conn:
        columns = {row[1] for row in conn.exec_driver_sql(f"PRAGMA table_info({table})")}
        if columns and column not in columns:
            logger.info("Migration : ajout de %s.%s", table, column)
            conn.exec_driver_sql(f"ALTER TABLE {table} ADD COLUMN {column} BOOLEAN NOT NULL DEFAULT 0")
            conn.commit()


def _migrate_organisation_table() -> None:
    """
    Les sous-organisations d'INTv sont des crews (anciennement enregistrées comme mandats).
    Une liste élue (ancien tag `elue`) devient le mandat de son asso.
    """
    _add_boolean_column("organisation", "elue")
    with engine.connect() as conn:
        result = conn.exec_driver_sql("UPDATE organisation SET type = 'mandat', elue = 0 WHERE type = 'liste' AND elue = 1")
        if result.rowcount:
            logger.info("Migration : %s liste(s) élue(s) deviennent des mandats", result.rowcount)
        result = conn.exec_driver_sql(
            "UPDATE organisation SET type = 'crew' WHERE type = 'mandat'"
            " AND parent_id IN (SELECT id FROM organisation WHERE nom = 'INTv')"
        )
        if result.rowcount:
            logger.info("Migration : %s mandat(s) d'INTv deviennent des crews", result.rowcount)
        conn.commit()


def _add_datetime_column(table: str, column: str) -> None:
    """Ajoute une colonne date facultative (vide) à une base existante."""
    with engine.connect() as conn:
        columns = {row[1] for row in conn.exec_driver_sql(f"PRAGMA table_info({table})")}
        if columns and column not in columns:
            logger.info("Migration : ajout de %s.%s", table, column)
            conn.exec_driver_sql(f"ALTER TABLE {table} ADD COLUMN {column} DATETIME")
            conn.commit()


def _add_real_column(table: str, column: str) -> None:
    """Ajoute une colonne nombre décimal facultative (vide) à une base existante."""
    with engine.connect() as conn:
        columns = {row[1] for row in conn.exec_driver_sql(f"PRAGMA table_info({table})")}
        if columns and column not in columns:
            logger.info("Migration : ajout de %s.%s", table, column)
            conn.exec_driver_sql(f"ALTER TABLE {table} ADD COLUMN {column} FLOAT")
            conn.commit()


def _migrate_musique_table() -> None:
    """
    `audio_normalise` : les sons existants seront normalisés au démarrage.
    `date_publication` : date de mise en ligne (ordre des derniers ajouts et vedettes).
    `duree` : mesurée en arrière-plan au démarrage pour les sons existants.
    """
    _add_boolean_column("musique", "audio_normalise")
    _add_datetime_column("musique", "date_publication")
    _add_real_column("musique", "duree")


def _add_missing_fixture_organisations(session: Session, fixture_path: Path) -> None:
    """
    Base déjà remplie : ajoute les organisations de fixtures.json qui n'y sont pas encore
    (repérées par leur nom). Les organisations existantes ne sont jamais modifiées.
    """
    import json

    from models.models import parse_utc
    from services.organisations import HierarchyError, check_hierarchy

    fixtures = json.loads(fixture_path.read_text(encoding="utf-8")).get("organisations", [])
    names_by_fixture_id = {o["id"]: o["nom"] for o in fixtures}
    existing = {org.nom: org for org in session.exec(select(Organisation)).all()}

    for data in fixtures:
        if data["nom"] in existing:
            continue
        parent = existing.get(names_by_fixture_id.get(data.get("parent_id"), ""))
        if data.get("parent_id") is not None and parent is None:
            logger.warning("Organisation %s ignorée : parent introuvable", data["nom"])
            continue
        org = Organisation(
            nom=data["nom"],
            type=data["type"],
            lien=data.get("lien"),
            logo=data.get("logo"),
            status=data.get("status", "public"),
            color=data.get("color"),
            parent_id=parent.id if parent else None,
            date_creation=parse_utc(data["date_creation"]),
        )
        try:
            check_hierarchy(org, parent)
        except HierarchyError as exc:
            logger.warning("Organisation %s ignorée : %s", data["nom"], exc)
            continue
        session.add(org)
        session.flush()
        existing[org.nom] = org
        logger.info("Organisation ajoutée depuis les fixtures : %s", org.nom)
    session.commit()


def init_db() -> None:
    # Avec plusieurs workers uvicorn, chaque processus appelle init_db au démarrage :
    # le verrou fichier les fait passer un par un (création des tables, migration, fixtures).
    with (DATA_DIR / ".init.lock").open("w") as lock_file:
        fcntl.flock(lock_file, fcntl.LOCK_EX)
        _init_db_locked()


def _init_db_locked() -> None:
    SQLModel.metadata.create_all(engine)
    _migrate_user_table()
    _migrate_organisation_table()
    _migrate_musique_table()

    with Session(engine) as session:
        version = session.exec(select(DatabaseVersion)).first()
        if not version:
            session.add(DatabaseVersion(version="0.1.0"))
            session.commit()

        has_organisation = session.exec(select(Organisation)).first() is not None
        has_music = session.exec(select(Musique)).first() is not None
        fixture_path = DATA_DIR / "fixtures.json"

        if has_organisation:
            _add_missing_fixture_organisations(session, fixture_path)
        elif not has_music:
            logger.info("Seeding database with fixture data...")
            try:
                from data.import_fixures import seed_db_from_json
                seed_db_from_json(engine, str(fixture_path))
                logger.info("Fixture data loaded successfully!")
            except Exception:
                logger.exception("Error seeding database with fixtures")

        logger.debug(
            "Database loaded with version: %s | organisations=%s | musiques=%s",
            version.version if version else "n/a",
            has_organisation,
            has_music,
        )

def get_session() -> Generator[Session]:
    with Session(engine) as session:
        yield session
