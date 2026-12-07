FROM python:3.15-slim

# FFmpeg : conversion en MP3 des liens YouTube / SoundCloud (yt-dlp)
RUN apt-get update \
    && apt-get install -y --no-install-recommends ffmpeg \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Dépendances Python (couche mise en cache tant que requirements.txt ne change pas)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Code source (voir .dockerignore : ni .env, ni base, ni uploads)
COPY . .

# Utilisateur sans privilèges + dossiers des volumes (base et fichiers envoyés)
RUN useradd --create-home --uid 1000 app \
    && mkdir -p /app/data/db /app/data/.locks /app/media/uploads/audio /app/media/uploads/covers \
    && chown -R app:app /app/data /app/media/uploads
USER app

ENV DATABASE_PATH=/app/data/db/database.db \
    PYTHONUNBUFFERED=1

EXPOSE 8000

# 4 processus : SQLite (mode WAL) supporte bien plusieurs lecteurs en parallèle.
# Pas de --proxy-headers : l'IP vue par l'app reste celle de nginx (l'accès admin
# temporaire, réservé à 127.0.0.1, est donc toujours refusé en production).
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
