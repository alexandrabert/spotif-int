"""
Normalisation du volume (EBU R128, filtre « loudnorm » de FFmpeg en deux passes).

Les sons téléchargés depuis YouTube arrivent autour de -24 LUFS alors que les
fichiers envoyés tournent vers -10 LUFS : sans correction, il faut monter le
volume à chaque changement de son. Tout est ramené à -14 LUFS (niveau de
référence de Spotify et YouTube), en MP3 192 kb/s.

1re passe : mesure du volume. 2e passe : correction (linéaire si possible,
sinon un limiteur évite la saturation des sons très bas).
"""

import json
import logging
import re
import subprocess
from pathlib import Path

logger = logging.getLogger(__name__)

TARGET_I = -14.0  # volume moyen visé (LUFS)
TARGET_TP = -1.5  # crête maximale (dBTP), marge contre la saturation
TARGET_LRA = 11.0  # plage de dynamique
TIMEOUT_S = 300


class NormalizationError(RuntimeError):
    pass


def _loudnorm(extra: str = "") -> str:
    return f"loudnorm=I={TARGET_I}:TP={TARGET_TP}:LRA={TARGET_LRA}{extra}"


def probe_duration(path: Path) -> float | None:
    """Durée du son en secondes (lecture de l'en-tête par ffprobe, rapide) ; None si illisible."""
    try:
        result = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
            capture_output=True, text=True, timeout=30, check=False,
        )
        duration = float(result.stdout.strip())
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return None
    return round(duration, 2) if duration > 0 else None


def measure(path: Path) -> dict[str, str] | None:
    """Mesure le volume ; None si le fichier est silencieux (rien à corriger)."""
    result = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-vn",
         "-af", _loudnorm(":print_format=json"), "-f", "null", "-"],
        capture_output=True, text=True, timeout=TIMEOUT_S, check=False,
    )
    if result.returncode != 0:
        raise NormalizationError(f"Fichier audio illisible : {result.stderr[-300:]}")
    match = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", result.stderr)
    if not match:
        raise NormalizationError("Mesure du volume introuvable dans la sortie de FFmpeg")
    stats = json.loads(match.group(0))
    if stats["input_i"] in ("-inf", "inf") or stats["input_tp"] in ("-inf", "inf"):
        return None
    return stats


def normalize_to_mp3(source: Path, destination: Path) -> bool:
    """
    Écrit dans `destination` une version MP3 au volume normalisé.
    Renvoie False (sans rien écrire) si le son est silencieux.
    """
    stats = measure(source)
    if stats is None:
        return False
    measured = (
        f":measured_I={stats['input_i']}:measured_TP={stats['input_tp']}"
        f":measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}"
        f":offset={stats['target_offset']}:linear=true"
    )
    temporary = destination.with_name(f".{destination.name}.part")
    result = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-y", "-i", str(source), "-vn", "-map_metadata", "-1",
         "-af", _loudnorm(measured), "-ar", "44100", "-c:a", "libmp3lame", "-b:a", "192k",
         "-f", "mp3", str(temporary)],
        capture_output=True, text=True, timeout=TIMEOUT_S, check=False,
    )
    if result.returncode != 0:
        temporary.unlink(missing_ok=True)
        raise NormalizationError(f"Normalisation impossible : {result.stderr[-300:]}")
    temporary.replace(destination)  # le fichier n'apparaît qu'une fois complet
    return True
