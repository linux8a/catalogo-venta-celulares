#!/usr/bin/env python3
import csv
import html
import io
import os
import re
import urllib.parse
from pathlib import Path

import requests
from jinja2 import Environment, FileSystemLoader, TemplateNotFound, select_autoescape
from PIL import Image

WHATSAPP_NUMBER = os.getenv("WHATSAPP_NUMBER", "5352725002")
MARGEN_GANANCIA = float(os.getenv("MARGEN_GANANCIA", "0.0"))

SHEET_CSV_URL = os.getenv(
    "SHEET_CSV_URL",
    "https://docs.google.com/spreadsheets/d/1zEPaCyUyn7Vvx_Om5IyMaH533uiNtmTt0YJBn_54r28/export?format=csv&gid=0",
)
SHEET_LOCAL_CSV = os.getenv("SHEET_LOCAL_CSV", "")

REPO_ROOT = Path(__file__).resolve().parent.parent
IMG_DIR = REPO_ROOT / "assets" / "img"
TEMPLATE_DIR = REPO_ROOT / "templates"
TEMPLATE_NAME = "index.md.j2"
OUTPUT_MD = REPO_ROOT / "index.html"

STORE_TAGLINE = "Catálogo de Dispositivos Móviles"
STORE_HOURS = "Atención por WhatsApp: Lun – Sáb · 9:00 AM – 7:00 PM"
DELIVERY_INFO = "Coordinación de entrega directa y confirmación de colores al momento del pedido"
WARRANTY_INFO = "Equipos verificados · Consulta condiciones de garantía antes de confirmar tu compra"

BRAND_COLORS = {
    "Samsung": ("#eff6ff", "#1d4ed8"),
    "Xiaomi / Redmi / POCO": ("#fff7ed", "#c2410c"),
    "HOTWAV": ("#fefce8", "#a16207"),
    "Cubot": ("#f0fdf4", "#15803d"),
    "Alcatel": ("#eef2ff", "#4338ca"),
    "INVENS": ("#f5f3ff", "#6d28d9"),
    "BLU": ("#ecfeff", "#0e7490"),
    "Motorola": ("#eff6ff", "#1e40af"),
    "TCL": ("#fef2f2", "#b91c1c"),
    "TECNO": ("#f0f9ff", "#0369a1"),
    "iTel": ("#fff1f2", "#be123c"),
    "SKY": ("#f0fdfa", "#0f766e"),
    "CLOVERTEK": ("#f8fafc", "#334155"),
}


def slugify(text: str) -> str:
    return re.sub(r"[^a-zA-Z0-9]+", "-", text.lower()).strip("-")


def normalize_sheet_csv_url(url: str) -> str:
    u = url.strip()
    m = re.search(r"/spreadsheets/d/([a-zA-Z0-9-_]+)", u)
    if not m:
        return u
    sheet_id = m.group(1)
    gid_match = re.search(r"[?&]gid=(\d+)", u)
    gid = gid_match.group(1) if gid_match else "0"
    return f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv&gid={gid}"


def normalize_drive_image_url(url: str) -> str:
    """Convierte enlaces compartidos de Google Drive a enlace directo de descarga."""
    if not url:
        return ""
    u = url.strip()
    m = re.search(r"drive\.google\.com/file/d/([^/]+)", u)
    if m:
        return f"https://drive.google.com/uc?export=download&id={m.group(1)}"
    m = re.search(r"drive\.google\.com/open\?id=([^&]+)", u)
    if m:
        return f"https://drive.google.com/uc?export=download&id={m.group(1)}"
    return u


def parse_price(raw_price: str) -> float | None:
    if raw_price is None:
        return None
    cleaned = str(raw_price).strip()
    if not cleaned:
        return None
    cleaned = re.sub(r"[^\d.,]", "", cleaned)
    if not cleaned:
        return None
    if "," in cleaned and "." not in cleaned:
        cleaned = cleaned.replace(",", ".")
    else:
        cleaned = cleaned.replace(",", "")
    try:
        val = float(cleaned)
        return val if val > 0 else None
    except ValueError:
        return None


def download_image(session: requests.Session, img_url: str, slug: str) -> str:
    """Descarga la imagen y la convierte automáticamente a WebP optimizado."""
    img_url = normalize_drive_image_url(img_url)
    if not img_url or img_url.startswith("data:"):
        return ""

    if img_url.startswith("./") or img_url.startswith("/"):
        return img_url

    IMG_DIR.mkdir(parents=True, exist_ok=True)
    local_path = IMG_DIR / f"{slug}.webp"

    if local_path.exists() and local_path.stat().st_size > 2000:
        return f"./assets/img/{slug}.webp"

    try:
        r = session.get(img_url, timeout=20, allow_redirects=True)
        if r.status_code != 200 or not r.content:
            return f"./assets/img/{slug}.webp" if local_path.exists() else ""

        img = Image.open(io.BytesIO(r.content)).convert("RGB")
        max_side = 600
        if max(img.size) > max_side:
            img.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)

        img.save(local_path, "WEBP", quality=82, method=6)
        return f"./assets/img/{slug}.webp"
    except Exception as e:
        print(f"[WARN] No se pudo procesar imagen {slug} ({img_url}): {e}")
        return f"./assets/img/{slug}.webp" if local_path.exists() else ""


def load_rows_from_sheet(session: requests.Session) -> list[dict]:
    if SHEET_LOCAL_CSV:
        path = Path(SHEET_LOCAL_CSV)
        if not path.exists():
            raise FileNotFoundError(f"No existe el archivo local: {path}")
        print(f"[SHEET] Leyendo CSV local: {path}")
        text = path.read_text(encoding="utf-8-sig")
    else:
        csv_url = normalize_sheet_csv_url(SHEET_CSV_URL)
        print(f"[SHEET] Descargando CSV desde {csv_url}...")
        resp = session.get(csv_url, timeout=20, allow_redirects=True)
        if resp.status_code != 200:
            raise RuntimeError(
                f"No se pudo leer la hoja (HTTP {resp.status_code}). "
                "Verifica que esté compartida como 'Cualquier persona con el enlace puede ver'."
            )
        text = resp.content.decode("utf-8-sig", errors="replace")
        head = text.lstrip()[:200].lower()
        if head.startswith("<!doctype html") or "<html" in head:
            raise RuntimeError(
                "Google devolvió HTML en lugar de CSV. Revisa los permisos de lectura pública "
                "o exporta la hoja a CSV local y usa SHEET_LOCAL_CSV."
            )

    reader = csv.DictReader(io.StringIO(text))
    return list(reader)


def scrape_from_sheet() -> list[dict]:
    session = requests.Session()
    rows = load_rows_from_sheet(session)
    products = []
    seen = set()

    for idx, row in enumerate(rows, start=2):
        clean_row = {
            str(k).strip().lower(): (str(v).strip() if v is not None else "")
            for k, v in row.items()
            if k
        }

        brand = clean_row.get("brand") or "Otras Marcas"
        modelo = clean_row.get("modelo") or ""
        color = clean_row.get("color") or ""
        base_price = parse_price(clean_row.get("precio", ""))
        descripcion = clean_row.get("descripcion") or ""
        foto_url = clean_row.get("foto") or ""

        if not modelo or base_price is None:
            print(f"[SKIP] Fila {idx} omitida (falta Modelo o Precio válido).")
            continue

        final_price = round(base_price * (1 + MARGEN_GANANCIA), 2)
        full_title = f"{brand} {modelo}".strip() if brand.lower() not in modelo.lower() else modelo

        specs_parts = []
        if color:
            specs_parts.append(f"Color: {color}")
        if descripcion:
            specs_parts.append(descripcion)
        specs = " · ".join(specs_parts) if specs_parts else "Edición Estándar"

        key = f"{full_title.lower()}|{color.lower()}|{final_price:.2f}"
        if key in seen:
            continue
        seen.add(key)

        slug = slugify(f"{full_title}-{color}" if color else full_title)
        local_img = download_image(session, foto_url, slug)

        products.append({
            "brand": brand,
            "full_title": full_title,
            "model": modelo,
            "color": color,
            "specs": specs,
            "price": final_price,
            "img": local_img,
        })

    return products


def generate_modern_site(products: list[dict]) -> None:
    out_path = Path(OUTPUT_MD)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    IMG_DIR.mkdir(parents=True, exist_ok=True)

    brand_names = sorted({p["brand"] for p in products})
    brands = [
        {"name": b, "count": sum(1 for p in products if p["brand"] == b)}
        for b in brand_names
    ]

    enriched = []
    for p in sorted(products, key=lambda x: (x["brand"], x["price"])):
        bg_badge, fg_badge = BRAND_COLORS.get(p["brand"], ("#eef2ff", "#3730a3"))
        color_txt = f" en color {p['color']}" if p.get("color") else ""
        msg = urllib.parse.quote(
            f"Hola, me interesa el {p['full_title']}{color_txt} (${p['price']:.2f}). ¿Sigue disponible?"
        )
        enriched.append({
            **p,
            "badge_bg": bg_badge,
            "badge_fg": fg_badge,
            "wa_url": f"https://wa.me/{WHATSAPP_NUMBER}?text={msg}",
            "search_text": f"{p['brand']} {p['full_title']} {p.get('color', '')} {p['specs']}".lower(),
        })

    wa_icon = (
        '<svg width="17" height="17" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
        '<path d="M20.52 3.48A11.86 11.86 0 0 0 12.06 0C5.5 0 .16 5.34.16 11.9c0 2.1.55 4.15 1.6 5.96L0 24l6.31-1.65a11.87 11.87 0 0 0 5.75 1.47h.01c6.56 0 11.9-5.34 11.9-11.9 0-3.18-1.24-6.17-3.45-8.44ZM12.07 21.8h-.01a9.87 9.87 0 0 1-5.03-1.38l-.36-.21-3.74.98 1-3.65-.24-.37a9.85 9.85 0 0 1-1.51-5.27c0-5.45 4.44-9.89 9.9-9.89 2.64 0 5.13 1.03 7 2.9a9.83 9.83 0 0 1 2.89 7c0 5.46-4.44 9.89-9.9 9.89Zm5.43-7.41c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.16-.17.2-.35.22-.64.07-.3-.15-1.25-.46-2.39-1.47-.88-.79-1.48-1.76-1.65-2.06-.17-.3-.02-.46.13-.61.13-.13.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.03-.52-.07-.15-.67-1.61-.92-2.21-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48 0 1.46 1.07 2.88 1.21 3.07.15.2 2.1 3.2 5.08 4.49.71.31 1.26.49 1.69.63.71.23 1.36.2 1.87.12.57-.09 1.76-.72 2.01-1.41.25-.7.25-1.29.17-1.41-.07-.13-.27-.2-.57-.35Z"/>'
        '</svg>'
    )
    general_wa = (
        f"https://wa.me/{WHATSAPP_NUMBER}?text="
        f"{urllib.parse.quote('Hola, quisiera consultar disponibilidad de equipos del catálogo.')}"
    )

    try:
        env = Environment(
            loader=FileSystemLoader(str(TEMPLATE_DIR)),
            autoescape=select_autoescape(enabled_extensions=("html", "j2"), default_for_string=True),
        )
        template = env.get_template(TEMPLATE_NAME)
        rendered = template.render(
            store_tagline=STORE_TAGLINE,
            store_hours=STORE_HOURS,
            delivery_info=DELIVERY_INFO,
            warranty_info=WARRANTY_INFO,
            brands=brands,
            products=enriched,
            wa_icon=wa_icon,
            general_wa=general_wa,
        ).strip() + "\n"
    except TemplateNotFound:
        rendered = (
            "---\nlayout: null\n---\n"
            f"<h1>{html.escape(STORE_TAGLINE)}</h1>\n"
            f"<p>Total de modelos: {len(enriched)}</p>\n"
        )

    out_path.write_text(rendered, encoding="utf-8")
    print(f"Escrito {out_path} con {len(enriched)} productos.")


if __name__ == "__main__":
    items = scrape_from_sheet()
    if not items:
        raise SystemExit(
            f"[ERROR] La hoja no devolvió productos válidos; se conserva {OUTPUT_MD}."
        )
    generate_modern_site(items)
