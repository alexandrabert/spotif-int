from collections.abc import Generator
from logging import getLogger
import contextlib

from sqlmodel import Session, SQLModel, create_engine, select

# Import models so they are registered in metadata
from models import DatabaseVersion  # noqa: F401

logger = getLogger(__name__)


sqlite_file_name = "data/database.db"

sqlite_url = f"sqlite:///{sqlite_file_name}"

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
        else:
            logger.debug("Database loaded with version: %s", version.version)

@contextlib.contextmanager
def get_session() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session
