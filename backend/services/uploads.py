"""
Enregistrement sécurisé des fichiers envoyés (audio et covers).

- Extensions autorisées uniquement. Pas de SVG pour les covers (il peut contenir du JavaScript) ;
  les logos SVG (envoyés par les admins) sont acceptés seulement sans script ni lien externe.
- Taille maximale, vérifiée pendant la copie (impossible de remplir le disque).
- Les images sont réellement décodées par Pillow puis réencodées en WebP :
  un faux fichier « .png » est refusé.
- Noms de fichiers aléatoires (UUID) : deux envois ne s'écrasent jamais.
"""

import io
import uuid
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import BinaryIO

from fastapi import HTTPException, UploadFile
from PIL import Image, ImageOps

from services.image_processor import process_image_file

MEDIA_ROOT = Path(__file__).resolve().parents[1] / "media"
AUDIO_DIR = MEDIA_ROOT / "uploads" / "audio"
COVER_DIR = MEDIA_ROOT / "uploads" / "covers"
LOGO_DIR = MEDIA_ROOT / "uploads" / "logos"

# Vidéos acceptées aussi (clip en meilleure qualité) : la normalisation n'en garde que le son, en MP3
AUDIO_EXTENSIONS = {".mp3", ".m4a", ".aac", ".ogg", ".opus", ".wav", ".flac", ".webm", ".mp4", ".mkv", ".mov"}
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}
LOGO_EXTENSIONS = IMAGE_EXTENSIONS | {".svg"}
LOGO_SIZE = (512, 512)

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


# --- Logos des organisations ---

_SVG_FORBIDDEN_TAGS = {"script", "foreignobject", "iframe", "embed", "object"}


def _local_name(name: str) -> str:
    return name.rsplit("}", 1)[-1].lower()


def _external_url(value: str) -> bool:
    """`url(...)` ou `@import` qui ne pointe pas vers un élément du même fichier (`url(#id)`)."""
    compact = value.replace(" ", "").replace("'", "").replace('"', "").lower()
    if "@import" in compact or "javascript:" in compact:
        return True
    return any(not part.startswith("#") for part in compact.split("url(")[1:])


def _check_safe_svg(data: bytes) -> None:
    """Refuse un SVG qui pourrait exécuter du code ou charger une ressource extérieure."""
    lowered = data.lower()
    if b"<!doctype" in lowered or b"<!entity" in lowered:  # pas d'entités XML (bombe XML)
        raise HTTPException(status_code=415, detail="SVG refusé : DOCTYPE ou entités interdits")
    try:
        root = ET.fromstring(data)
    except ET.ParseError:
        raise HTTPException(status_code=415, detail="Le fichier n'est pas un SVG valide")
    if _local_name(root.tag) != "svg":
        raise HTTPException(status_code=415, detail="Le fichier n'est pas un SVG valide")
    for element in root.iter():
        if _local_name(element.tag) in _SVG_FORBIDDEN_TAGS:
            raise HTTPException(status_code=415, detail="SVG refusé : il contient du code")
        for attribute, value in element.attrib.items():
            name = _local_name(attribute)
            if name.startswith("on"):
                raise HTTPException(status_code=415, detail="SVG refusé : il contient du code")
            if name == "href" and not value.strip().startswith(("#", "data:image/png", "data:image/jpeg", "data:image/webp")):
                raise HTTPException(status_code=415, detail="SVG refusé : il charge un fichier extérieur")
            if _external_url(value):
                raise HTTPException(status_code=415, detail="SVG refusé : il charge un fichier extérieur")
        if element.text and _external_url(element.text):
            raise HTTPException(status_code=415, detail="SVG refusé : il charge un fichier extérieur")


def save_logo(upload: UploadFile) -> str:
    """
    Enregistre le logo d'une organisation et retourne media/uploads/logos/<uuid>.(svg|webp).
    Les images sont réduites (512 px max) sans recadrage et gardent leur transparence.
    """
    ext = _extension(upload, LOGO_EXTENSIONS, "image")
    _check_size(upload, MAX_IMAGE_BYTES)
    upload.file.seek(0)
    data = upload.file.read(MAX_IMAGE_BYTES + 1)
    if len(data) > MAX_IMAGE_BYTES:
        raise HTTPException(status_code=413, detail="Image trop lourde (max 5 Mo)")
    LOGO_DIR.mkdir(parents=True, exist_ok=True)

    if ext == ".svg":
        _check_safe_svg(data)
        filename = f"{uuid.uuid4().hex}.svg"
        (LOGO_DIR / filename).write_bytes(data)
        return f"media/uploads/logos/{filename}"

    try:
        with Image.open(io.BytesIO(data)) as source:
            if source.width * source.height > 40_000_000:
                raise ValueError("Image trop grande")
            source.load()
            image = ImageOps.exif_transpose(source)
        image = image.convert("RGBA")
        image.thumbnail(LOGO_SIZE, Image.Resampling.LANCZOS)
    except Exception:  # noqa: BLE001 (Pillow lève des erreurs variées sur un faux fichier)
        raise HTTPException(status_code=415, detail="Le fichier n'est pas une image valide")
    filename = f"{uuid.uuid4().hex}.webp"
    image.save(LOGO_DIR / filename, "WEBP", quality=90)
    return f"media/uploads/logos/{filename}"


def delete_logo(path: str | None) -> None:
    """Supprime un logo envoyé (jamais les logos de public/)."""
    _delete_upload(path, "media/uploads/logos/", LOGO_DIR)
