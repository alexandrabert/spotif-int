from dotenv import load_dotenv


load_dotenv()
import logging  # noqa: E402
from collections.abc import AsyncGenerator  # noqa: E402
from contextlib import asynccontextmanager  # noqa: E402

from fastapi import FastAPI  # noqa: E402
from fastapi.middleware.cors import CORSMiddleware  # noqa: E402
from fastapi.staticfiles import StaticFiles 
from sqlmodel import Session  # noqa: E402
import os


from api import (  # noqa: E402
    # admin,
    auth,
    sons,
    organisations as org,
    notifications,
    playlist, 
    signalements,
    user
)
from core.db import engine  # noqa: E402
from core.db import init_db  # noqa: E402
from core.logger import setup_logging  # noqa: E402
from services import download_queue  # noqa: E402
from services import notifications as admin_notifications  # noqa: E402

logger = logging.getLogger(__name__)    


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncGenerator[None, None]:
    setup_logging()
    logger.info("Starting up application...")
    init_db()
    with Session(engine) as session:
        sons.sync_missing_youtube_mp3s(session)
    admin_notifications.start()  # rappels annuels des admins (juin, septembre, novembre)
    yield
    logger.info("Shutting down application...")
    admin_notifications.stop()
    download_queue.shutdown()


app = FastAPI(lifespan=lifespan)

FRONTEND_ORIGINS = [
    origin.strip()
    for origin in os.getenv("FRONTEND_ORIGINS", "http://localhost:5173").split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=FRONTEND_ORIGINS,
    allow_credentials=False,  # site et API à la même adresse (proxy) : pas besoin de CORS avec cookies
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pour les lecture de mp3 et images uploadées
base_path = os.path.dirname(__file__)
media_path = os.path.join(base_path, "media")
audio_path = os.path.join(media_path, "uploads", "audio")
cover_path = os.path.join(media_path, "uploads", "covers")
seeds_audio_path = os.path.join(media_path, "seeds", "audio")
seeds_cover_path = os.path.join(media_path, "seeds", "covers")
os.makedirs(audio_path, exist_ok=True)
os.makedirs(cover_path, exist_ok=True)
os.makedirs(seeds_audio_path, exist_ok=True)
os.makedirs(seeds_cover_path, exist_ok=True)

app.mount("/media", StaticFiles(directory=media_path), name="media")
app.mount("/audio", StaticFiles(directory=audio_path), name="audio")
app.mount("/covers", StaticFiles(directory=cover_path), name="covers")


app.include_router(auth.router)
app.include_router(sons.router)
app.include_router(org.router)
app.include_router(user.router)
app.include_router(playlist.router)
app.include_router(signalements.router)
app.include_router(notifications.router)
