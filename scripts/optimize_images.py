#!/usr/bin/env python3
"""
Optimiza las imágenes del catálogo a WebP de alta calidad.
Uso:
    python scripts/optimize_images.py
    python scripts/optimize_images.py --quality 85 --max-size 600
"""

from pathlib import Path
import argparse
import re
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parent.parent
IMG_DIR = REPO_ROOT / "assets" / "img"


def clean_name(stem: str) -> str:
    """Quita el sufijo de precio del nombre (ej: -113-08 o -149-99)."""
    stem = re.sub(r"-\d{2,3}-\d{2}$", "", stem)
    stem = re.sub(r"-\d{2,3}$", "", stem)
    return stem


def optimize_images(quality: int = 82, max_side: int = 600, force: bool = False):
    if not IMG_DIR.exists():
        print(f"No existe el directorio {IMG_DIR}")
        return

    # Agrupar por nombre limpio para evitar duplicados
    groups = {}
    for f in IMG_DIR.iterdir():
        if f.suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp", ".gif"}:
            continue
        key = clean_name(f.stem)
        if key not in groups:
            groups[key] = []
        groups[key].append(f)

    total_saved = 0
    converted = 0

    for clean, files in sorted(groups.items()):
        # Preferir el archivo sin precio en el nombre
        files = sorted(files, key=lambda x: (bool(re.search(r"-\d+-\d+$", x.stem)), x.stat().st_size))
        source = files[0]
        target = IMG_DIR / f"{clean}.webp"

        # Si ya existe un webp bueno y no forzamos, saltar
        if target.exists() and not force and source.suffix.lower() == ".webp":
            continue

        try:
            img = Image.open(source).convert("RGB")

            if max(img.size) > max_side:
                img.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)

            img.save(target, "WEBP", quality=quality, method=6)

            orig_size = source.stat().st_size
            new_size = target.stat().st_size
            saved = orig_size - new_size
            total_saved += max(0, saved)
            converted += 1

            print(f"✓ {source.name:50} → {target.name:40}  "
                  f"{orig_size//1024:4}KB → {new_size//1024:3}KB  "
                  f"({(1 - new_size/orig_size)*100:5.1f}%)")

            # Eliminar versiones antiguas (png/jpg y las que tienen precio)
            for old in files:
                if old != target and old.exists():
                    old.unlink()
                    print(f"  ↳ eliminado: {old.name}")

        except Exception as e:
            print(f"✗ Error procesando {source.name}: {e}")

    print(f"\n=== Resumen ===")
    print(f"Imágenes convertidas: {converted}")
    print(f"Espacio liberado:     {total_saved / 1024:.1f} KB")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Optimiza imágenes del catálogo a WebP")
    parser.add_argument("--quality", type=int, default=82, help="Calidad WebP (1-100, default 82)")
    parser.add_argument("--max-size", type=int, default=600, help="Lado máximo en píxeles (default 600)")
    parser.add_argument("--force", action="store_true", help="Reconvertir aunque ya exista WebP")
    args = parser.parse_args()

    optimize_images(quality=args.quality, max_side=args.max_size, force=args.force)