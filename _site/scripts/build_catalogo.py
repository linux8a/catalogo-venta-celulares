#!/usr/bin/env python3
import html
import io
import os
import random
import re
import time
import urllib.parse
from pathlib import Path

import requests
from bs4 import BeautifulSoup
from jinja2 import Environment, FileSystemLoader, TemplateNotFound, select_autoescape
from PIL import Image
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

WHATSAPP_NUMBER = os.getenv("WHATSAPP_NUMBER", "5352725002")
MARGEN_GANANCIA = float(os.getenv("MARGEN_GANANCIA", "0.0"))
BASE_URL = os.getenv("BASE_URL", "https://expresssolutions.com/categoria-producto/celulares/")

MAX_PAGES = int(os.getenv("MAX_PAGES", "10"))
PAGE_DELAY_MIN = float(os.getenv("PAGE_DELAY_MIN", "2.5"))
PAGE_DELAY_MAX = float(os.getenv("PAGE_DELAY_MAX", "5.5"))
IMG_DELAY = float(os.getenv("IMG_DELAY", "0.25"))

REPO_ROOT = Path(__file__).resolve().parent.parent
IMG_DIR = REPO_ROOT / "assets" / "img"
TEMPLATE_DIR = REPO_ROOT / "templates"
TEMPLATE_NAME = "index.md.j2"
OUTPUT_MD = REPO_ROOT / "index.html"

STORE_TAGLINE = "Catálogo de Dispositivos Móviles"
STORE_HOURS = "Atención por WhatsApp: Lun – Sáb · 9:00 AM – 7:00 PM"
DELIVERY_INFO = "Coordinación de entrega directa y confirmación de colores al momento del pedido"
WARRANTY_INFO = "Equipos verificados · Consulta condiciones de garantía antes de confirmar tu compra"

USER_AGENT_PROFILES = [
    {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/131.0.0.0 Safari/537.36"
        ),
        "sec-ch-ua": '"Google Chrome";v="131", "Chromium";v="131", "Not_A Brand";v="24"',
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": '"Windows"',
    },
    {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/131.0.0.0 Safari/537.36"
        ),
        "sec-ch-ua": '"Google Chrome";v="131", "Chromium";v="131", "Not_A Brand";v="24"',
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": '"macOS"',
    },
    {
        "User-Agent": (
            "Mozilla/5.0 (X11; Linux x86_64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/130.0.0.0 Safari/537.36"
        ),
        "sec-ch-ua": '"Chromium";v="130", "Google Chrome";v="130", "Not?A_Brand";v="99"',
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": '"Linux"',
    },
    {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:133.0) "
            "Gecko/20100101 Firefox/133.0"
        ),
    },
]

BRAND_MAP = [
    ("Samsung", ["galaxy", "samsung"]),
    ("Xiaomi / Redmi / POCO", ["redmi", "poco", "xiaomi"]),
    ("HOTWAV", ["hotwav"]),
    ("Cubot", ["cubot"]),
    ("Alcatel", ["alcatel"]),
    ("INVENS", ["invens"]),
    ("BLU", ["blu"]),
    ("Motorola", ["moto", "motorola"]),
    ("TCL", ["tcl"]),
    ("TECNO", ["tecno", "spark"]),
    ("iTel", ["itel"]),
    ("SKY", ["sky"]),
    ("CLOVERTEK", ["clovertek"]),
]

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


def build_session() -> requests.Session:
    session = requests.Session()
    retry = Retry(
        total=3,
        backoff_factor=1.5,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=("GET",),
        raise_on_status=False,
    )
    adapter = HTTPAdapter(max_retries=retry)
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    session.headers.update({
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
        "Accept-Language": "es-ES,es;q=0.9,en;q=0.8",
        "Upgrade-Insecure-Requests": "1",
    })
    return session


def build_nav_headers(profile: dict, referer: str) -> dict:
    headers = {
        "User-Agent": profile["User-Agent"],
        "Referer": referer,
        "Sec-Fetch-Dest": "document",
        "Sec-Fetch-Mode": "navigate",
        "Sec-Fetch-Site": "same-origin",
        "Sec-Fetch-User": "?1",
    }
    for k in ("sec-ch-ua", "sec-ch-ua-mobile", "sec-ch-ua-platform"):
        if k in profile:
            headers[k] = profile[k]
    return headers


def sleep_between_pages(current_page: int) -> None:
    if PAGE_DELAY_MAX <= 0:
        return
    low = max(0.0, min(PAGE_DELAY_MIN, PAGE_DELAY_MAX))
    high = max(low, PAGE_DELAY_MAX)
    delay = random.uniform(low, high)
    print(f"[DELAY] Esperando {delay:.2f}s antes de pasar de la página {current_page} a la {current_page + 1}...")
    time.sleep(delay)


def detect_brand(title: str) -> str:
    low = title.lower()
    for brand, keywords in BRAND_MAP:
        if any(k in low for k in keywords):
            return brand
    return "Otras Marcas"


def slugify(text: str) -> str:
    return re.sub(r"[^a-zA-Z0-9]+", "-", text.lower()).strip("-")


def sanitize_text(text: str) -> str:
    cleaned = re.sub(r"express\s*solutions?", "", text, flags=re.IGNORECASE)
    return re.sub(r"\s+", " ", cleaned).strip()


def normalize_specs(raw_specs: str) -> str:
    if not raw_specs:
        return "Edición Estándar"
    s = raw_specs.strip()
    if s.lower() in {"edición estándar", "edicion estandar", "estándar", "estandar", "standard"}:
        return "Edición Estándar"

    virtual_ram = None
    m_virt = re.search(r"\(\s*\+?\s*(\d+)\s*(?:gb)?\s*virtual\s*\)", s, flags=re.IGNORECASE)
    if m_virt:
        virtual_ram = f"+{m_virt.group(1)} GB virtual"
        s_clean = re.sub(r"\(\s*\+?\s*(\d+)\s*(?:gb)?\s*virtual\s*\)", "", s, flags=re.IGNORECASE)
    else:
        s_clean = s

    tokens = re.findall(r"(\d+)\s*(tb|gb)?", s_clean, flags=re.IGNORECASE)
    if not tokens:
        return re.sub(r"\s*gb\b", " GB", s, flags=re.IGNORECASE).strip()

    parts = []
    for num, unit in tokens:
        u = (unit or "GB").upper()
        if u not in {"GB", "TB"}:
            u = "GB"
        parts.append((int(num), u))

    if len(parts) >= 3:
        ram_val, ram_unit = parts[0]
        virt_val, virt_unit = parts[1]
        stor_val, stor_unit = parts[-1]
        return f"{ram_val} {ram_unit} (+{virt_val} {virt_unit} virtual) · {stor_val} {stor_unit}"
    if len(parts) == 2:
        ram_val, ram_unit = parts[0]
        stor_val, stor_unit = parts[1]
        ram_str = f"{ram_val} {ram_unit}" + (f" ({virtual_ram})" if virtual_ram else "")
        return f"{ram_str} · {stor_val} {stor_unit}"

    val, u = parts[0]
    return f"{val} {u}"


def split_model_and_specs(raw_title: str) -> tuple[str, str]:
    match = re.search(r"\(([^)]+)\)", raw_title)
    if match:
        raw_specs = match.group(1).strip()
        clean_name = re.sub(r"\s*\([^)]+\)\s*", " ", raw_title).strip()
        return clean_name, normalize_specs(raw_specs)
    return raw_title, "Edición Estándar"


def download_image(session: requests.Session, img_url: str, slug: str, headers: dict | None = None) -> str:
    """Descarga la imagen y la convierte automáticamente a WebP optimizado."""
    if not img_url or img_url.startswith("data:"):
        return ""

    IMG_DIR.mkdir(parents=True, exist_ok=True)
    local_path = IMG_DIR / f"{slug}.webp"

    if local_path.exists() and local_path.stat().st_size > 2000:
        return f"./assets/img/{slug}.webp"

    try:
        r = session.get(img_url, headers=headers, timeout=15)
        if r.status_code != 200 or not r.content:
            return f"./assets/img/{slug}.webp" if local_path.exists() else ""

        img = Image.open(io.BytesIO(r.content)).convert("RGB")

        max_side = 600
        if max(img.size) > max_side:
            img.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)

        img.save(local_path, "WEBP", quality=82, method=6)

        for old in IMG_DIR.glob(f"{slug}.*"):
            if old.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif"} and old != local_path:
                try:
                    old.unlink()
                except Exception:
                    pass

        for old in IMG_DIR.glob(f"{slug}-*.*"):
            if old.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp", ".gif"} and old != local_path:
                try:
                    old.unlink()
                except Exception:
                    pass

        if IMG_DELAY > 0:
            time.sleep(IMG_DELAY)

        return f"./assets/img/{slug}.webp"

    except Exception as e:
        print(f"[WARN] No se pudo procesar imagen {slug}: {e}")
        return f"./assets/img/{slug}.webp" if local_path.exists() else ""


def extract_price(item) -> float | None:
    ins_amounts = item.select(".price ins .woocommerce-Price-amount, ins .amount")
    candidates = ins_amounts if ins_amounts else item.select(".price .woocommerce-Price-amount, .amount")
    for el in reversed(candidates):
        txt = re.sub(r"[^\d.]", "", el.get_text())
        if txt:
            try:
                val = float(txt)
                if val > 0:
                    return val
            except ValueError:
                continue
    return None


def scrape_catalog() -> list[dict]:
    session = build_session()
    profile = random.choice(USER_AGENT_PROFILES)
    products = []
    seen = set()
    page = 1
    current_referer = BASE_URL

    while page <= MAX_PAGES:
        url = BASE_URL if page == 1 else f"{BASE_URL}page/{page}/"
        headers = build_nav_headers(profile, current_referer)

        try:
            resp = session.get(url, headers=headers, timeout=20, allow_redirects=True)
        except requests.RequestException as exc:
            print(f"[WARN] Error de red en página {page} ({url}): {exc}")
            break

        mitigated = resp.headers.get("cf-mitigated", "")
        print(
            f"[Página {page}] GET {url} -> HTTP {resp.status_code} "
            f"(final: {resp.url}, cf-mitigated: {mitigated or 'none'})"
        )
        if resp.status_code == 403:
            print(f"[ERROR] 403 en página {page}. Extracto: {resp.text[:240]!r}")
            break
        if resp.status_code != 200:
            break

        if page > 1 and resp.url.rstrip("/") == BASE_URL.rstrip("/"):
            print("[INFO] Redirigido a la URL base; fin de paginación detectado.")
            break

        current_referer = resp.url
        img_headers = {
            "User-Agent": profile["User-Agent"],
            "Referer": current_referer,
            "Sec-Fetch-Dest": "image",
            "Sec-Fetch-Mode": "no-cors",
            "Sec-Fetch-Site": "same-origin",
        }

        soup = BeautifulSoup(resp.text, "html.parser")
        items = soup.select("ul.products li.product, li.product")
        if not items:
            break

        added = 0
        for item in items:
            title_el = item.select_one(".woocommerce-loop-product__title") or item.select_one("h2, h3")
            if not title_el:
                continue

            raw_title = sanitize_text(title_el.get_text())
            base_price = extract_price(item)
            if not raw_title or base_price is None:
                continue

            final_price = round(base_price * (1 + MARGEN_GANANCIA), 2)
            key = f"{raw_title.lower()}|{final_price:.2f}"
            if key in seen:
                continue
            seen.add(key)

            slug = slugify(raw_title)
            brand = detect_brand(raw_title)
            model_name, specs = split_model_and_specs(raw_title)

            img_el = item.select_one("img")
            img_url = ""
            if img_el:
                raw_img = img_el.get("data-lazy-src") or img_el.get("data-src") or img_el.get("src") or ""
                img_url = urllib.parse.urljoin(resp.url, raw_img)

            local_img = download_image(session, img_url, slug, headers=img_headers)
            products.append({
                "brand": brand,
                "full_title": raw_title,
                "model": model_name,
                "specs": specs,
                "price": final_price,
                "img": local_img,
            })
            added += 1

        if added == 0:
            break

        if page < MAX_PAGES:
            sleep_between_pages(page)

        page += 1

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
        msg = urllib.parse.quote(
            f"Hola, me interesa el {p['full_title']} (${p['price']:.2f}). ¿Qué colores tienes disponibles?"
        )
        enriched.append({
            **p,
            "badge_bg": bg_badge,
            "badge_fg": fg_badge,
            "wa_url": f"https://wa.me/{WHATSAPP_NUMBER}?text={msg}",
            "search_text": f"{p['brand']} {p['full_title']} {p['specs']}".lower(),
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
    items = scrape_catalog()
    generate_modern_site(items)
