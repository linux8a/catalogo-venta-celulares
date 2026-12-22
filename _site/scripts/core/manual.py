"""
manual.py — load manually curated products from a Google Sheet CSV and/or a
local products.json file. Both are treated as source="manual".

Local file wins over the sheet when they share an id, because it is version
controlled and easier to diff/edit offline.
"""

from .product import (
    Product, SOURCE_MANUAL, slugify, normalize_text,
    detect_brand, parse_price, normalize_specs, REPO_ROOT,
)
from .image import download_image
from .merge import replace_slice, merged_products

import csv
import io
import json
import os
import re
import urllib.parse
from pathlib import Path

import requests

SHEET_CSV_URL = os.getenv(
    "SHEET_CSV_URL",
    "https://docs.google.com/spreadsheets/d/"
    "1zEPaCyUyn7Vvx_Om5IyMaH533uiNtmTt0YJBn_54r28/export?format=csv&gid=0",
)
SHEET_LOCAL_CSV  = os.getenv("SHEET_LOCAL_CSV", "")
MANUAL_JSON_PATH = os.getenv("MANUAL_JSON", str(REPO_ROOT / "products.json"))
MARGEN_GANANCIA  = float(os.getenv("MARGEN_GANANCIA", "0.0"))


def normalize_sheet_csv_url(url: str) -> str:
    u = url.strip()
    m = re.search(r"/spreadsheets/d/([a-zA-Z0-9-_]+)", u)
    if not m:
        return u
    sheet_id = m.group(1)
    gid = (re.search(r"[?&]gid=(\d+)", u) or [None, "0"])[1]
    return (f"https://docs.google.com/spreadsheets/d/{sheet_id}"
            f"/export?format=csv&gid={gid}")


def _read_sheet_rows(session: requests.Session) -> list[dict]:
    if SHEET_LOCAL_CSV:
        path = REPO_ROOT / SHEET_LOCAL_CSV if not os.path.isabs(SHEET_LOCAL_CSV) else Path(SHEET_LOCAL_CSV)
        if not path.exists():
            raise FileNotFoundError(f"No existe el CSV local: {path}")
        print(f"[SHEET] Leyendo CSV local: {path}")
        return list(csv.DictReader(io.StringIO(path.read_text(encoding="utf-8-sig"))))

    csv_url = normalize_sheet_csv_url(SHEET_CSV_URL)
    print(f"[SHEET] Descargando CSV: {csv_url}")
    try:
        resp = session.get(csv_url, timeout=20, allow_redirects=True)
    except requests.RequestException as exc:
        print(f"[WARN] No se pudo descargar la hoja: {exc}")
        return []
    if resp.status_code != 200:
        print(f"[WARN] La hoja devolvió HTTP {resp.status_code}. "
              "Verifica que esté compartida como 'cualquier persona con el enlace'.")
        return []

    text = resp.content.decode("utf-8-sig", errors="replace")
    if text.lstrip()[:200].lower().startswith(("<!doctype html", "<html")):
        print("[WARN] Google devolvió HTML, no CSV. Revisa permisos o usa SHEET_LOCAL_CSV.")
        return []

    return list(csv.DictReader(io.StringIO(text)))


def _row_to_product(row: dict, session: requests.Session | None = None) -> Product | None:
    clean = {
        str(k).strip().lower(): normalize_text(str(v)) if v else ""
        for k, v in row.items() if k
    }

    brand     = clean.get("brand") or ""
    model     = clean.get("modelo") or clean.get("model") or ""
    color     = clean.get("color") or ""
    base      = parse_price(clean.get("precio") or clean.get("price") or "")
    desc      = clean.get("descripcion") or clean.get("specs") or ""
    foto_url  = clean.get("foto") or clean.get("img") or clean.get("imagen") or ""

    if not model or base is None:
        return None

    full_title = brand + " " + model if brand and brand.lower() not in model.lower() else model
    full_title = normalize_text(full_title)

    # If brand is empty, try to detect from the title
    if not brand:
        brand = detect_brand(full_title)

    specs_parts = []
    if color:
        specs_parts.append(f"Color: {color}")
    if desc:
        specs_parts.append(desc)
    specs = " · ".join(specs_parts) if specs_parts else normalize_specs(model_specs_from_title(model))

    local_img = foto_url
    if foto_url and session is not None and not foto_url.startswith(("./", "/")):
        slug = slugify(f"{full_title}-{color}" if color else full_title)
        local_img = download_image(session, foto_url, slug)

    final_price = round(base * (1 + MARGEN_GANANCIA), 2)
    return Product(
        source=SOURCE_MANUAL,
        brand=brand,
        full_title=full_title,
        model=model,
        color=color,
        specs=specs,
        price=final_price,
        price_base=base,
        img=local_img,
    )


def model_specs_from_title(model: str) -> str:
    """Extract the parenthetical spec from a model name, e.g. 'Alcatel 1 (1+16Gb)'."""
    m = re.search(r"\(([^)]+)\)", model)
    return m.group(1).strip() if m else "Edición Estándar"


def load_sheet_products() -> list[Product]:
    session = requests.Session()
    products, seen = [], set()
    for row in _read_sheet_rows(session):
        p = _row_to_product(row, session)
        if p is None:
            continue
        if p.id in seen:
            continue
        seen.add(p.id)
        products.append(p)
    print(f"[SHEET] {len(products)} productos válidos desde la hoja.")
    return products


def load_local_products() -> list[Product]:
    """Load manual products from a versioned products.json file."""
    path = REPO_ROOT / MANUAL_JSON_PATH if not os.path.isabs(MANUAL_JSON_PATH) else Path(MANUAL_JSON_PATH)
    if not path.exists():
        print(f"[MANUAL] No existe {path}; se omite la fuente local.")
        return []
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"[ERROR] products.json inválido: {exc}")
        return []

    rows = raw if isinstance(raw, list) else raw.get("products", [])
    session = requests.Session()
    products, seen = [], set()
    for row in rows:
        if not isinstance(row, dict):
            continue
        # products.json may store an already-normalised shape; accept either
        if not any(k.lower() in {"modelo", "model"} for k in row):
            row = {**(row or {}), "modelo": row.get("full_title") or row.get("model") or ""}
        p = _row_to_product(row, session)
        if p is None:
            continue
        if p.id in seen:
            continue
        seen.add(p.id)
        products.append(p)
    print(f"[MANUAL] {len(products)} productos desde {path.name}.")
    return products


def run() -> list[Product]:
    """
    Combine sheet + local file (local wins on conflict) and merge into catalog.json
    as source="manual", leaving scrape products alone.
    """
    sheet = load_sheet_products()
    local = load_local_products()

    combined: dict[str, Product] = {}
    for p in sheet:                 # sheet first
        combined[p.id] = p
    for p in local:                 # local overrides sheet
        combined[p.id] = p

    manual = list(combined.values())
    if not manual:
        print("[WARN] Sin productos manuales; se conserva la slice 'manual'.")
        return merged_products()

    replace_slice(SOURCE_MANUAL, manual)
    return merged_products()


if __name__ == "__main__":
    run()
