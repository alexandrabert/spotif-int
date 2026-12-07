from __future__ import annotations

import io
from pathlib import Path
from typing import BinaryIO

from PIL import Image, ImageOps

# Assez net pour le lecteur plein écran (les covers sont affichées en carré)
OUTPUT_SIZE = (600, 600)
BACKGROUND = (18, 18, 18)  # fond du site, sous les zones transparentes
# Un PNG de 5 Mo peut annoncer 30 000 x 30 000 px : refusé avant de le décoder en mémoire
MAX_PIXELS = 40_000_000
OUTPUT_DIR = Path(__file__).resolve().parents[1] / "media" / "uploads" / "covers"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def _slugify(name: str) -> str:
    base = Path(name).stem
    cleaned = "".join(ch for ch in base.lower() if ch.isalnum() or ch in {"-", "_"})
    cleaned = cleaned.strip("-_") or "image"
    return cleaned


def process_image_file(file: BinaryIO, original_name: str, output_dir: Path | None = None) -> str:
    """
    Prend un fichier image PNG/JPEG/WebP, le recadre en carré 600x600px et le sauvegarde en WebP.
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
    with Image.open(file) as source:
        if source.width * source.height > MAX_PIXELS:
            raise ValueError("Image trop grande")
        source.load()
        image = ImageOps.exif_transpose(source)  # photos de téléphone prises de côté
    if image.mode in ("RGBA", "LA", "P"):
        image = image.convert("RGBA")
        background = Image.new("RGBA", image.size, BACKGROUND + (255,))
        image = Image.alpha_composite(background, image)
    # Recadrage carré centré (comme l'affichage), sans bandes autour de l'image
    canvas = ImageOps.fit(image.convert("RGB"), OUTPUT_SIZE, Image.Resampling.LANCZOS)

    output_path = output_root / f"{filename_base}.webp"
    buffer = io.BytesIO()
    canvas.save(buffer, format="WEBP", quality=90)
    output_path.write_bytes(buffer.getvalue())
    return output_path.name


if __name__ == "__main__":
    print("Service image_processor prêt")
