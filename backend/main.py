from dotenv import load_dotenv

load_dotenv()
import logging
import os
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlmodel import Session

from api import auth, ecoutes, notifications, playlist, signalements, sons, user
from api import organisations as org
from core.db import (
    engine,
    init_db,
)
from core.logger import setup_logging
from services import (
    background_leader,
    download_queue,
)
from services import notifications as admin_notifications

logger = logging.getLogger(__name__)    


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncGenerator[None]:
    setup_logging()
    logger.info("Starting up application...")
    init_db()
    # Avec plusieurs workers, un seul fait les tâches de fond
    background = background_leader.acquire()
    if background:
        with Session(engine) as session:
            sons.sync_missing_youtube_mp3s(session)
        admin_notifications.start()  # rappels annuels des admins (juin, septembre, novembre)
    yield
    logger.info("Shutting down application...")
    if background:
        admin_notifications.stop()
        background_leader.release()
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

# En production, nginx sert directement media/uploads ; ceci sert le dev et les sons de démo
app.mount("/media", StaticFiles(directory=media_path), name="media")


app.include_router(auth.router)
app.include_router(sons.router)
app.include_router(ecoutes.router)
app.include_router(org.router)
app.include_router(user.router)
app.include_router(playlist.router)
app.include_router(signalements.router)
app.include_router(notifications.router)
