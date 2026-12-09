"""Conversion en MP3 des liens YouTube et SoundCloud (yt-dlp + FFmpeg)."""

import re
import unicodedata
from pathlib import Path
from typing import Any, cast

import yt_dlp

from services.links import is_downloadable_link

# Dossier relatif au backend (fonctionne en local comme dans le conteneur Docker /app)
BACKEND_ROOT = Path(__file__).resolve().parents[1]
DOWNLOAD_DIR = BACKEND_ROOT / "media" / "uploads" / "audio"
DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)

MAX_DURATION_SECONDS = 15 * 60  # au-delà, ce n'est plus un son (live, compilation...)
MAX_FILESIZE_BYTES = 100 * 1024 * 1024

_COMMON_OPTS: dict[str, Any] = {
    "noplaylist": True,
    "quiet": True,
    "no_warnings": True,
    "noprogress": True,
    "socket_timeout": 15,
}


class LinkError(ValueError):
    """Lien refusé ; le message est affiché tel quel à l'utilisateur."""


def slugify(text: str) -> str:
    """Transforme 'Lycan dans la Nuit' en 'lycan_dans_la_nuit'."""
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("utf-8").lower().strip()
    text = re.sub(r"[^a-z0-9]+", "_", text)
    text = re.sub(r"_+", "_", text).strip("_")
    return text or "audio"


def _check_info(info: dict[str, Any]) -> None:
    if info.get("_type") == "playlist" or info.get("entries"):
        raise LinkError("Ce lien est une playlist : mets le lien d'une seule musique")
    if info.get("is_live") or info.get("live_status") in {"is_live", "is_upcoming"}:
        raise LinkError("Les directs ne sont pas acceptés")
    duration = info.get("duration")
    if duration and duration > MAX_DURATION_SECONDS:
        raise LinkError(f"Musique trop longue ({MAX_DURATION_SECONDS // 60} min maximum)")


def check_link(url: str) -> None:
    """Vérifie, sans rien télécharger, que le lien mène à un morceau convertible."""
    if not is_downloadable_link(url):
        raise LinkError("Seuls les liens YouTube et SoundCloud sont acceptés")
    try:
        with yt_dlp.YoutubeDL({**_COMMON_OPTS, "skip_download": True, "extract_flat": "in_playlist"}) as ydl:  # pyright: ignore
            info = ydl.extract_info(url, download=False)
    except yt_dlp.utils.DownloadError as exc:  # pyright: ignore
        raise LinkError("Lien illisible : musique privée, supprimée ou introuvable") from exc
    _check_info(cast(dict[str, Any], info or {}))


def _reject_unsuitable(info: dict[str, Any], *, incomplete: bool = False) -> str | None:
    """match_filter de yt-dlp : renvoyer un message annule le téléchargement."""
    try:
        _check_info(info)
    except LinkError as exc:
        return str(exc)
    return None


def download_audio(url: str, display_name: str) -> str:
    """Télécharge et convertit en MP3 ; renvoie le nom du fichier créé dans DOWNLOAD_DIR."""
    if not is_downloadable_link(url):
        raise LinkError(f"Lien refusé (ni YouTube ni SoundCloud) : {url}")

    output_path = DOWNLOAD_DIR / slugify(display_name)
    ydl_opts = {
        **_COMMON_OPTS,
        "format": "bestaudio/best",
        "outtmpl": f"{output_path}.%(ext)s",
        "max_filesize": MAX_FILESIZE_BYTES,
        # Revérifié au téléchargement : le morceau a pu changer depuis la proposition
        "match_filter": _reject_unsuitable,
        "postprocessors": [{"key": "FFmpegExtractAudio", "preferredcodec": "mp3", "preferredquality": "192"}],
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:  # pyright: ignore
        ydl.download([url])

    for extension in [".mp3", ".m4a", ".webm", ".aac", ".opus"]:
        candidate = output_path.with_name(output_path.name + extension)
        if candidate.exists():
            return candidate.name
    raise LinkError(f"Aucun fichier audio obtenu pour {url}")


if __name__ == "__main__":
    lien = input("Lien YouTube ou SoundCloud : ")
    check_link(lien)
    print(f"✅ Fichier créé : {download_audio(lien, input('Nom du morceau : '))}")
