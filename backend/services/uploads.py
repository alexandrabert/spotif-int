"""
Enregistrement sécurisé des fichiers envoyés (audio et covers).

- Extensions autorisées uniquement (pas de SVG : il peut contenir du JavaScript).
- Taille maximale, vérifiée pendant la copie (impossible de remplir le disque).
- Les images sont réellement décodées par Pillow puis réencodées en WebP :
  un faux fichier « .png » est refusé.
- Noms de fichiers aléatoires (UUID) : deux envois ne s'écrasent jamais.
"""

import uuid
from pathlib import Path
from typing import BinaryIO

from fastapi import HTTPException, UploadFile

from services.image_processor import process_image_file

MEDIA_ROOT = Path(__file__).resolve().parents[1] / "media"
AUDIO_DIR = MEDIA_ROOT / "uploads" / "audio"
COVER_DIR = MEDIA_ROOT / "uploads" / "covers"

AUDIO_EXTENSIONS = {".mp3", ".m4a", ".aac", ".ogg", ".opus", ".wav", ".flac", ".webm"}
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}

MAX_AUDIO_BYTES = 30 * 1024 * 1024  # 30 Mo
MAX_IMAGE_BYTES = 5 * 1024 * 1024  # 5 Mo
CHUNK_SIZE = 1024 * 1024


def _extension(upload: UploadFile, allowed: set[str], kind: str) -> str:
    ext = Path(upload.filename or "").suffix.lower()
    if ext not in allowed:
        raise HTTPException(
            status_code=415,
            detail=f"Format {kind} non accepté ({ext or 'inconnu'}). Formats possibles : {', '.join(sorted(allowed))}",
        )
    return ext


def _check_size(upload: UploadFile, max_bytes: int) -> None:
    if upload.size is not None and upload.size > max_bytes:
        raise HTTPException(status_code=413, detail=f"Fichier trop lourd (max {max_bytes // (1024 * 1024)} Mo)")


def _copy_limited(source: BinaryIO, target: Path, max_bytes: int) -> None:
    """Copie par morceaux en s'arrêtant si la taille max est dépassée."""
    written = 0
    source.seek(0)
    try:
        with target.open("wb") as destination:
            while chunk := source.read(CHUNK_SIZE):
                written += len(chunk)
                if written > max_bytes:
                    raise HTTPException(
                        status_code=413, detail=f"Fichier trop lourd (max {max_bytes // (1024 * 1024)} Mo)"
                    )
                destination.write(chunk)
    except BaseException:
        target.unlink(missing_ok=True)
        raise


def save_audio(upload: UploadFile) -> str:
    """Enregistre un fichier audio et retourne son chemin public (media/uploads/audio/<uuid>.mp3)."""
    ext = _extension(upload, AUDIO_EXTENSIONS, "audio")
    _check_size(upload, MAX_AUDIO_BYTES)
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    filename = f"{uuid.uuid4().hex}{ext}"
    _copy_limited(upload.file, AUDIO_DIR / filename, MAX_AUDIO_BYTES)
    return f"media/uploads/audio/{filename}"


def save_cover(upload: UploadFile) -> str:
    """Valide, redimensionne et enregistre une cover. Retourne media/uploads/covers/<uuid>.webp."""
    ext = _extension(upload, IMAGE_EXTENSIONS, "image")
    _check_size(upload, MAX_IMAGE_BYTES)

    # Lecture bornée (un fichier sans taille annoncée ne peut pas dépasser la limite)
    upload.file.seek(0)
    data = upload.file.read(MAX_IMAGE_BYTES + 1)
    if len(data) > MAX_IMAGE_BYTES:
        raise HTTPException(status_code=413, detail="Image trop lourde (max 5 Mo)")
    upload.file.seek(0)

    try:
        saved_name = process_image_file(upload.file, f"{uuid.uuid4().hex}{ext}", COVER_DIR)
    except Exception:  # noqa: BLE001 (Pillow lève des erreurs variées sur un faux fichier)
        raise HTTPException(status_code=415, detail="Le fichier n'est pas une image valide")
    return f"media/uploads/covers/{saved_name}"


def _delete_upload(path: str | None, prefix: str, directory: Path) -> None:
    """Supprime un fichier envoyé, uniquement s'il est directement dans `directory`."""
    if not path or not path.startswith(prefix):
        return
    name = path[len(prefix):]
    if name and "/" not in name and "\\" not in name and not name.startswith("."):
        (directory / name).unlink(missing_ok=True)


def delete_cover(path: str | None) -> None:
    """Supprime une cover envoyée (jamais les logos de public/ ni un fichier hors du dossier)."""
    _delete_upload(path, "media/uploads/covers/", COVER_DIR)


def delete_audio(path: str | None) -> None:
    """Supprime un audio envoyé ou téléchargé (jamais les sons de démonstration de media/seeds)."""
    _delete_upload(path, "media/uploads/audio/", AUDIO_DIR)
