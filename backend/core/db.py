from collections.abc import AsyncGenerator
from logging import getLogger

from pathlib import Path
from sqlmodel import Session, SQLModel, create_engine, select

# Import models so they are registered in metadata
from models import DatabaseVersion  # noqa: F401
from models.models import Musique, Organisation

logger = getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)  # Ensure data directory exists
DB_PATH = DATA_DIR / "database.db"

sqlite_url = f"sqlite:///{DB_PATH}"

engine = create_engine(sqlite_url, echo=False)


def init_db() -> None:
    SQLModel.metadata.create_all(engine)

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

async def get_session() -> AsyncGenerator[Session, None]:
    with Session(engine) as session:
        yield session
