"""YouTube download utilities for importing audio from YouTube videos."""

import os
from pathlib import Path
from yt_dlp import YoutubeDL


def download_youtube_audio(url: str) -> dict:
    """
    Download audio from a YouTube video.

    Args:
        url: YouTube video URL

    Returns:
        dict with keys: 'title', 'file_path', 'thumbnail'
    """
    # Create output directory if it doesn't exist
    output_dir = Path("uploads/audio")
    output_dir.mkdir(parents=True, exist_ok=True)

    ydl_opts = {
        "format": "bestaudio/best",
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }
        ],
        "outtmpl": str(output_dir / "%(title)s.%(ext)s"),
        "quiet": False,
        "no_warnings": False,
    }

    with YoutubeDL(ydl_opts) as ydl: # pyright: ignore
        info = ydl.extract_info(url, download=True)

        return {
            "title": info.get("title", "Unknown"),
            "file_path": os.path.join(output_dir, f"{info['id']}.mp3"),
            "thumbnail": info.get("thumbnail", None),
        }
