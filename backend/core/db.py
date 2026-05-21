from collections.abc import AsyncGenerator
from logging import getLogger

from pathlib import Path
from sqlmodel import Session, SQLModel, create_engine, select

# Import models so they are registered in metadata
from models import DatabaseVersion  # noqa: F401

logger = getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)  # Ensure data directory exists
DB_PATH = DATA_DIR / "database.db"

sqlite_url = f"sqlite:///{DB_PATH}"

engine = create_engine(sqlite_url, echo=False)


def init_db() -> None:
    SQLModel.metadata.create_all(engine)
    # Check if the database version is already set
    with Session(engine) as session:
        version = session.exec(select(DatabaseVersion)).first()
        if not version:
            version = DatabaseVersion(version="0.1.0")
            session.add(version)
            session.commit()
            
            # Seed database on first initialization
            logger.info("Seeding database with initial data...")
            try:
                from data.seed_data import seed_database
                seed_database(engine)
                logger.info("Database seeded successfully!")
            except Exception as e:
                logger.error(f"Error seeding database: {e}", exc_info=True)
        else:
            logger.debug("Database loaded with version: %s", version.version)

async def get_session() -> AsyncGenerator[Session, None]:
    with Session(engine) as session:
        yield session
