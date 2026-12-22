"""
render.py — single place that turns a product list into the final index.html.

Both the scraper and the sheet/manual loaders call render_catalog() so the HTML
is always produced by ONE code path. This removes the duplication that made the
two pipelines overwrite each other.
"""

from .product import Product, SOURCE_MANUAL, SOURCE_SCRAPE, REPO_ROOT
from .merge import merged_products

import json
import os
import urllib.parse
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

TEMPLATE_DIR  = REPO_ROOT / "templates"
TEMPLATE_NAME = "index.md.j2"
OUTPUT_HTML   = REPO_ROOT / "index.html"

STORE_TAGLINE = os.getenv("STORE_TAGLINE", "Catálogo de Dispositivos Móviles")
STORE_URL     = os.getenv("SITE_URL", "https://shop.ven-a-cuba.com").rstrip("/")
STORE_HOURS   = os.getenv(
    "STORE_HOURS",
    "Atención por WhatsApp: Lun – Sáb · 9:00 AM – 7:00 PM",
)
DELIVERY_INFO = os.getenv(
    "DELIVERY_INFO",
    "Coordinación de entrega directa y confirmación de colores al momento del pedido",
)
WARRANTY_INFO = os.getenv(
    "WARRANTY_INFO",
    "Equipos verificados · Consulta condiciones de garantía antes de confirmar tu compra",
)
WHATSAPP_NUMBER = os.getenv("WHATSAPP_NUMBER", "5352725002")


def _abs_url(path: str) -> str:
    """Make a relative asset path absolute for SEO/social tags."""
    if not path:
        return ""
    if path.startswith("http"):
        return path
    return f"{STORE_URL}/{path.lstrip('./')}"


def build_brands(products: list[Product]) -> list[dict]:
    names = sorted({p.brand for p in products if p.brand})
    return [
        {"name": b, "count": sum(1 for p in products if p.brand == b)}
        for b in names
    ]


def render_catalog(products: list[Product], *,
                   out_path: Path | None = None) -> Path:
    """
    Render ``products`` to index.html using the shared Jinja template.

    Every product is enriched (badge colors + WhatsApp URL) here so callers
    don't have to duplicate that logic.
    """
    out_path = out_path or OUTPUT_HTML

    # Sort by brand then price for a stable, sensible default order
    ordered = sorted(products, key=lambda x: (x.brand, x.price))

    for p in ordered:
        p.enrich(WHATSAPP_NUMBER)

    brands = build_brands(ordered)

    # Pre-compute absolute image URLs for JSON-LD / social tags
    products_json = []
    for p in ordered:
        d = p.to_dict()
        d["img_abs"] = _abs_url(d["img"])
        products_json.append(d)

    first_img = next((d["img_abs"] for d in products_json if d["img_abs"]), "")

    general_wa = (
        f"https://wa.me/{WHATSAPP_NUMBER}?text="
        f"{urllib.parse.quote('Hola, quisiera consultar disponibilidad de equipos del catálogo.')}"
    )

    env = Environment(
        loader=FileSystemLoader(str(TEMPLATE_DIR)),
        autoescape=select_autoescape(enabled_extensions=("html", "j2"),
                                      default_for_string=True),
    )

    template = env.get_template(TEMPLATE_NAME)
    rendered = template.render(
        store_tagline=STORE_TAGLINE,
        store_hours=STORE_HOURS,
        delivery_info=DELIVERY_INFO,
        warranty_info=WARRANTY_INFO,
        site_url=STORE_URL,
        og_image=first_img,
        brands=brands,
        products=products_json,
        products_json=products_json,
        general_wa=general_wa,
        manual_count=sum(1 for p in ordered if p.source == SOURCE_MANUAL),
        scrape_count=sum(1 for p in ordered if p.source == SOURCE_SCRAPE),
    ).strip() + "\n"

    out_path.write_text(rendered, encoding="utf-8")
    print(f"[RENDER] {out_path} — {len(ordered)} productos "
          f"(manual={len(ordered) - sum(1 for p in ordered if p.source == SOURCE_SCRAPE)}, "
          f"scrape={sum(1 for p in ordered if p.source == SOURCE_SCRAPE)})")
    return out_path


def build_from_catalog(*, out_path: Path | None = None) -> Path:
    """
    Render index.html from the merged view of catalog.json.
    This is what CI runs: read catalog.json, merge, render, done.
    """
    products = merged_products()
    if not products:
        raise SystemExit(
            "[ERROR] catalog.json está vacío o no existe. "
            "Ejecuta primero: python scripts/build.py --manual"
        )
    return render_catalog(products, out_path=out_path)
