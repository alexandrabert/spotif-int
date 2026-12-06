from collections.abc import Generator
from logging import getLogger
import fcntl
import os

from pathlib import Path
from sqlalchemy import event
from sqlmodel import Session, SQLModel, create_engine, select

# Import models so they are registered in metadata
from models import DatabaseVersion  # noqa: F401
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


def init_db() -> None:
    # Avec plusieurs workers uvicorn, chaque processus appelle init_db au démarrage :
    # le verrou fichier les fait passer un par un (création des tables, migration, fixtures).
    with (DATA_DIR / ".init.lock").open("w") as lock_file:
        fcntl.flock(lock_file, fcntl.LOCK_EX)
        _init_db_locked()


def _init_db_locked() -> None:
    SQLModel.metadata.create_all(engine)
    _migrate_user_table()

    with Session(engine) as session:
        version = session.exec(select(DatabaseVersion)).first()
        if not version:
            session.add(DatabaseVersion(version="0.1.0"))
            session.commit()

        has_organisation = session.exec(select(Organisation)).first() is not None
        has_music = session.exec(select(Musique)).first() is not None

        if not has_organisation and not has_music:
            fixture_path = DATA_DIR / "fixtures.json"
            logger.info("Seeding database with fixture data...")
            try:
                from data.import_fixures import seed_db_from_json
                seed_db_from_json(engine, str(fixture_path))
                logger.info("Fixture data loaded successfully!")
            except Exception as e:
                logger.error(f"Error seeding database with fixtures: {e}", exc_info=True)

        logger.debug(
            "Database loaded with version: %s | organisations=%s | musiques=%s",
            version.version if version else "n/a",
            has_organisation,
            has_music,
        )

def get_session() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session
