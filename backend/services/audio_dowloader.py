import yt_dlp
import os
import unicodedata
import re
from pathlib import Path

# Dossier où stocker les fichiers
DOWNLOAD_DIR = "../uploads/audio"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)


def slugify(text: str) -> str:
    """
    Transforme 'Lycan dans la Nuit' en 'lycan-dans-la-nuit'
    """
    # 1. Convertir en minuscules et normaliser les caractères (accents)
    text = (
        unicodedata.normalize("NFKD", text)
        .encode("ascii", "ignore")
        .decode("utf-8")
        .lower()
    )
    # 2. Remplacer tout ce qui n'est pas une lettre ou un chiffre par un tiret
    text = re.sub(r"[^a-z0-9]+", "-", text)
    # 3. Supprimer les tirets en début et fin de chaîne
    return text.strip("-")


def download_audio_with_custom_name(url: str, display_name: str):
    # On génère le nom de fichier propre
    file_slug = slugify(display_name)

    # Dossier de sortie
    output_dir = Path("../uploads/audio")
    output_dir.mkdir(parents=True, exist_ok=True)

    # Chemin complet sans extension (yt-dlp l'ajoutera)
    output_path = output_dir / file_slug

    ydl_opts = {
        "format": "bestaudio/best",
        # Le nom du fichier sera exactement notre slug
        "outtmpl": f"{str(output_path)}.%(ext)s",
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }
        ],
        "noplaylist": True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl: # pyright: ignore
        ydl.download([url])

    return f"{file_slug}.mp3"


# --- TEST RAPIDE ---
if __name__ == "__main__":
    url_test = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    nom_entree = "Lycan dans la Nuit"

    nom_entree = input("Nom de la musique à afficher : ")
    url_test = input("URL de la vidéo YouTube : ")

    nom_fichier = download_audio_with_custom_name(url_test, nom_entree)
    print(f"✅ Fichier créé : {nom_fichier}")
