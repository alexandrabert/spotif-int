import yt_dlp
import os
import unicodedata
import re
from pathlib import Path

from services.links import is_youtube_link

# Dossier où stocker les fichiers
# Dossier relatif au backend (fonctionne en local comme dans le conteneur Docker /app)
BACKEND_ROOT = Path(__file__).resolve().parents[1]
DOWNLOAD_DIR = BACKEND_ROOT / "media" / "uploads" / "audio"
DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)


def slugify(text: str) -> str:
    """
    Transforme 'Lycan dans la Nuit' en 'lycan_dans_la_nuit'
    """
    text = (
        unicodedata.normalize("NFKD", text)
        .encode("ascii", "ignore")
        .decode("utf-8")
        .lower()
        .strip()
    )
    text = re.sub(r"[^a-z0-9]+", "_", text)
    text = re.sub(r"_+", "_", text).strip("_")
    return text or "audio"


def download_audio_with_custom_name(first_value: str, second_value: str):
    if is_youtube_link(first_value):
        url = first_value
        display_name = second_value
    else:
        display_name = first_value
        url = second_value

    if not is_youtube_link(url):
        raise ValueError(f"Lien refusé (pas YouTube) : {url}")

    file_slug = slugify(display_name)
    output_dir = DOWNLOAD_DIR
    output_dir.mkdir(parents=True, exist_ok=True)

    output_path = output_dir / file_slug

    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": f"{output_path}.%(ext)s",
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }
        ],
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:  # pyright: ignore
        ydl.download([url])

    final_file = output_dir / f"{file_slug}.mp3"
    if final_file.exists():
        return final_file.name

    for extension in [".mp3", ".m4a", ".webm", ".aac", ".opus"]:
        candidate = output_dir / f"{file_slug}{extension}"
        if candidate.exists():
            return candidate.name

    return f"{file_slug}.mp3"


# --- TEST RAPIDE ---
if __name__ == "__main__":
    url_test = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    nom_entree = "Lycan dans la Nuit"

    nom_entree = input("Nom de la musique à afficher : ")
    url_test = input("URL de la vidéo YouTube : ")

    nom_fichier = download_audio_with_custom_name(url_test, nom_entree)
    print(f"✅ Fichier créé : {nom_fichier}")
