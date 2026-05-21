import yt_dlp
import os
from pathlib import Path

# On s'assure que les dossiers existent
Path("../static/audio").mkdir(parents=True, exist_ok=True)
Path("../static/covers").mkdir(parents=True, exist_ok=True)


def test_download(url):
    print(f"--- Test de téléchargement pour : {url} ---")

    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": "static/audio/%(id)s.%(ext)s",
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }
        ],
        "writethumbnail": True,  # Télécharge aussi la vignette
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl: # pyright: ignore
            # 1. Téléchargement
            info = ydl.extract_info(url, download=True)
            video_id = info.get("id")
            print(f"\n✅ Succès ! ID de la vidéo : {video_id}")
            print(f"Fichier audio : static/audio/{video_id}.mp3")

            # 2. Vérification de la pochette
            # yt-dlp télécharge la pochette avec l'extension d'origine (webp, jpg, etc.)
            print("Vérification des fichiers dans static/audio :")
            print(os.listdir("static/audio"))

    except Exception as e:
        print(f"\n❌ Erreur : {e}")


if __name__ == "__main__":
    # Demande l'URL à l'utilisateur
    target_url = input("Colle l'URL YouTube à tester : ")
    test_download(target_url)
