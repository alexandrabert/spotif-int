# le moteur de la base de données et la session
from sqlmodel import create_engine, Session

sqlite_url = "sqlite:///data/spotifint.db"
engine = create_engine(sqlite_url, connect_args={"check_same_thread": False})


def get_session():
    with Session(engine) as session:
        yield session
