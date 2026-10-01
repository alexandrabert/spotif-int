from __future__ import annotations

import io
from pathlib import Path
from typing import BinaryIO

from PIL import Image


OUTPUT_SIZE = (250, 250)
OUTPUT_DIR = Path(__file__).resolve().parents[1] / "media" / "uploads" / "covers"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def _slugify(name: str) -> str:
    base = Path(name).stem
    cleaned = "".join(ch for ch in base.lower() if ch.isalnum() or ch in {"-", "_"})
    cleaned = cleaned.strip("-_") or "image"
    return cleaned


def process_image_file(file: BinaryIO, original_name: str, output_dir: Path | None = None) -> str:
    """
    Prend un fichier image PNG/JPEG, le redimensionne en 250x250px et le sauvegarde en WebP.
    Si l'image est un SVG, la copie telle quelle sans transformation.
    Retourne le nom du fichier enregistré (sans chemin).
    """
    output_root = output_dir or OUTPUT_DIR
    output_root.mkdir(parents=True, exist_ok=True)

    extension = Path(original_name).suffix.lower()
    filename_base = _slugify(original_name)

    if extension == ".svg":
        output_path = output_root / f"{filename_base}.svg"
        file.seek(0)
        data = file.read()
        output_path.write_bytes(data)
        return output_path.name

    file.seek(0)
    image = Image.open(file)
    image = image.convert("RGB")
    image.thumbnail(OUTPUT_SIZE, Image.Resampling.LANCZOS)

    # On centre le crop si besoin pour obtenir exactement 250x250px
    canvas = Image.new("RGB", OUTPUT_SIZE, (255, 255, 255))
    left = (OUTPUT_SIZE[0] - image.width) // 2
    top = (OUTPUT_SIZE[1] - image.height) // 2
    canvas.paste(image, (left, top))

    output_path = output_root / f"{filename_base}.webp"
    buffer = io.BytesIO()
    canvas.save(buffer, format="WEBP", quality=90)
    output_path.write_bytes(buffer.getvalue())
    return output_path.name


if __name__ == "__main__":
    print("Service image_processor prêt")
