#!/usr/bin/env python3
"""
build.py — catálogo build orchestrator.

Single entry point that keeps the two sources independent but merged into one
catalog.json, then renders ONE index.html from it.

    python scripts/build.py                 # manual + scrape + render
    python scripts/build.py --manual        # only refresh manual sources, render
    python scripts/build.py --scrape        # only refresh scraped products, render
    python scripts/build.py --render-only   # render index.html from catalog.json
    python scripts/build.py --clear scrape  # drop all scraped products then render

Merge rule: manual always beats scrape for the same product id, and neither
source ever deletes the other's products. That is what stops the two pipelines
from wiping each other out.
"""

import argparse
import sys
from pathlib import Path

# Make `core` importable whether run as `python scripts/build.py` or from inside scripts/
sys.path.insert(0, str(Path(__file__).resolve().parent))

from core import render           # noqa: E402
from core.merge import clear_slice, merged_products, stats  # noqa: E402
from core.product import SOURCE_MANUAL, SOURCE_SCRAPE  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Construye el catálogo combinando scraper y carga manual.",
    )
    parser.add_argument("--scrape", action="store_true",
                        help="Actualizar productos desde el sitio WooCommerce.")
    parser.add_argument("--manual", action="store_true",
                        help="Actualizar productos desde la hoja de Google y/o products.json.")
    parser.add_argument("--render-only", action="store_true",
                        help="Solo generar index.html desde catalog.json.")
    parser.add_argument("--no-render", action="store_true",
                        help="Actualizar catalog.json sin regenerar index.html.")
    parser.add_argument("--clear", choices=[SOURCE_MANUAL, SOURCE_SCRAPE, "all"],
                        metavar="SOURCE",
                        help="Eliminar productos de una fuente antes de construir.")
    parser.add_argument("--quiet", action="store_true", help="Menos salida.")
    args = parser.parse_args(argv)

    # Default behaviour: if nothing was requested, refresh both sources.
    if not (args.scrape or args.manual or args.render_only or args.clear):
        args.scrape = True
        args.manual = True

    if args.clear:
        targets = [SOURCE_MANUAL, SOURCE_SCRAPE] if args.clear == "all" else [args.clear]
        for t in targets:
            removed = clear_slice(t)
            print(f"[CLEAR] {t}: {removed} productos eliminados.")
        if args.render_only or args.no_render:
            if not args.no_render:
                render.build_from_catalog()
            return 0

    changed = False

    if args.scrape:
        print("=== Scraping WooCommerce ===")
        try:
            from core import scrape
            if scrape.run():
                changed = True
        except Exception as exc:  # network / Cloudflare problems must not kill the build
            print(f"[ERROR] scrape falló: {exc}")
            print("[INFO] Se continúa con los productos ya guardados en catalog.json.")

    if args.manual:
        print("=== Carga manual (hoja + products.json) ===")
        try:
            from core import manual
            if manual.run():
                changed = True
        except Exception as exc:
            print(f"[ERROR] carga manual falló: {exc}")
            print("[INFO] Se continúa con los productos ya guardados en catalog.json.")

    if args.no_render:
        catalog = merged_products()
        print(f"[OK] catalog.json tiene {len(catalog)} productos visibles. index.html no se tocó.")
        return 0

    # Always render from the merged catalog so index.html reflects BOTH sources.
    print("=== Render index.html ===")
    try:
        render.build_from_catalog()
    except SystemExit as exc:
        print(exc)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
