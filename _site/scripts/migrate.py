#!/usr/bin/env python3
"""
migrate.py — bootstrap catalog.json from the current index.html.

The old pipelines only ever wrote index.html, so the product list is the only
surviving record. This reads the JSON-LD ItemList embedded in index.html and
persists it as source="manual" (safe default: nothing gets auto-overwritten by
the scraper on the first run).

    python scripts/migrate.py               # dry-run: show what would be imported
    python scripts/migrate.py --apply       # write catalog.json
    python scripts/migrate.py --apply --source scrape
"""

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from core.product import (  # noqa: E402
    Product, SOURCE_MANUAL, SOURCE_SCRAPE, REPO_ROOT,
    detect_brand, normalize_specs, slugify,
)
from core.merge import replace_slice  # noqa: E402

INDEX_HTML = REPO_ROOT / "index.html"


def extract_ld_products(html_text: str) -> list[dict]:
    """Pull every Product object out of the JSON-LD ItemList in index.html."""
    out = []
    for block in re.findall(
        r'<script type="application/ld\+json">(.*?)</script>',
        html_text, flags=re.DOTALL,
    ):
        try:
            data = json.loads(block.strip())
        except json.JSONDecodeError:
            continue
        for el in data.get("itemListElement", []) or []:
            item = el.get("item") if isinstance(el, dict) else None
            if isinstance(item, dict) and item.get("@type") == "Product":
                out.append(item)
    return out


def build_card(item: dict, *, source: str) -> Product:
    name = (item.get("name") or "").strip()
    brand = ((item.get("brand") or {}).get("name") or "").strip() or detect_brand(name)

    offers = item.get("offers") or {}
    price = None
    try:
        price = float(offers.get("price")) if offers.get("price") else None
    except (TypeError, ValueError):
        price = None

    img = item.get("image") or ""
    # image may be a list
    if isinstance(img, list):
        img = img[0] if img else ""

    # Recover colour from the generated description "Model · Color: X · specs"
    color = ""
    specs = "Edición Estándar"
    desc = item.get("description") or ""
    parts = [p.strip() for p in desc.split("·")]
    for part in parts[1:]:
        if part.lower().startswith("color:"):
            color = part.split(":", 1)[1].strip()
        elif part and part != name:
            specs = part

    if specs in {"", name}:
        specs = normalize_specs(_paren(name))

    model = name
    for suffix in (brand,):
        if suffix and model.lower().startswith(suffix.lower()):
            model = model[len(suffix):].strip() or model

    return Product(
        source=source,
        brand=brand,
        full_title=name,
        model=model,
        color=color,
        specs=specs,
        price=price or 0.0,
        price_base=price or 0.0,
        img=img,
    )


def _paren(text: str) -> str:
    m = re.search(r"\(([^)]+)\)", text)
    return m.group(1).strip() if m else ""


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Migra index.html a catalog.json")
    parser.add_argument("--apply", action="store_true", help="Escribir catalog.json")
    parser.add_argument("--source", choices=[SOURCE_MANUAL, SOURCE_SCRAPE],
                        default=SOURCE_MANUAL,
                        help="Fuente a asignar (manual = no lo pisa el scraper).")
    parser.add_argument("--input", default=str(INDEX_HTML))
    args = parser.parse_args(argv)

    src = Path(args.input)
    if not src.exists():
        print(f"[ERROR] No existe {src}")
        return 1

    items = extract_ld_products(src.read_text(encoding="utf-8"))
    if not items:
        print("[ERROR] No se encontró ningún Product en el JSON-LD de "
              f"{src.name}. Abortando sin tocar catalog.json.")
        return 1

    products, seen = [], set()
    for item in items:
        p = build_card(item, source=args.source)
        if not p.full_title or not p.price:
            print(f"[SKIP] sin nombre o precio: {item.get('name')!r}")
            continue
        # Guard against id collisions from colour/brand stripping: make the id
        # unique by appending the price, then a counter if still clashing.
        if p.id in seen:
            base = slugify(f"{p.brand}-{p.full_title}-{p.color}-{p.price:.2f}")
            candidate, n = base, 2
            while candidate in seen:
                candidate = f"{base}-{n}"
                n += 1
            p._id = candidate
        seen.add(p.id)
        products.append(p)

    print(f"Encontrados {len(products)} productos en {src.name}:")
    for p in products[:12]:
        print(f"  · {p.brand:<24} {p.full_title:<40} ${p.price:>7.2f} {p.img}")
    if len(products) > 12:
        print(f"  … y {len(products) - 12} más")

    if not args.apply:
        print("\n(dry-run) Usa --apply para escribir catalog.json")
        return 0

    save_catalog(products, source=f"migrated-{args.source}")
    print(f"\n[OK] catalog.json escrito con {len(products)} productos "
          f"(source={args.source}).")
    print("Siguiente paso: python scripts/build.py --render-only")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
