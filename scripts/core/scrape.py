"""
scrape.py — WooCommerce catalog scraper (was build_catalogo.py).

Produces Product objects with source="scrape" and merges them into catalog.json
without touching manual products.
"""

from .product import Product, SOURCE_SCRAPE, slugify, normalize_text, detect_brand, normalize_specs
from .image import download_image
from .merge import replace_slice

import os
import random
import re
import time
import urllib.parse

import requests
from bs4 import BeautifulSoup
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

BASE_URL        = os.getenv("BASE_URL", "https://expresssolutions.com/categoria-producto/celulares/")
MAX_PAGES       = int(os.getenv("MAX_PAGES", "10"))
PAGE_DELAY_MIN  = float(os.getenv("PAGE_DELAY_MIN", "2.5"))
PAGE_DELAY_MAX  = float(os.getenv("PAGE_DELAY_MAX", "5.5"))
IMG_DELAY       = float(os.getenv("IMG_DELAY", "0.25"))
MARGEN_GANANCIA = float(os.getenv("MARGEN_GANANCIA", "0.0"))

USER_AGENT_PROFILES = [
    {
        "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                       "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"),
        "sec-ch-ua": '"Google Chrome";v="131", "Chromium";v="131", "Not_A Brand";v="24"',
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": '"Windows"',
    },
    {
        "User-Agent": ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
                       "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"),
        "sec-ch-ua": '"Google Chrome";v="131", "Chromium";v="131", "Not_A Brand";v="24"',
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": '"macOS"',
    },
    {
        "User-Agent": ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                       "(KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"),
        "sec-ch-ua": '"Chromium";v="130", "Google Chrome";v="130", "Not?A_Brand";v="99"',
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": '"Linux"',
    },
    {
        "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:133.0) "
                       "Gecko/20100101 Firefox/133.0"),
    },
]


def build_session() -> requests.Session:
    session = requests.Session()
    retry = Retry(
        total=3, backoff_factor=1.5,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=("GET",), raise_on_status=False,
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
    print(f"[DELAY] {delay:.2f}s antes de la página {current_page + 1}...")
    time.sleep(delay)


def sanitize_text(text: str) -> str:
    cleaned = re.sub(r"express\s*solutions?", "", text, flags=re.IGNORECASE)
    return re.sub(r"\s+", " ", cleaned).strip()


def split_model_and_specs(raw_title: str) -> tuple[str, str]:
    match = re.search(r"\(([^)]+)\)", raw_title)
    if match:
        raw_specs = match.group(1).strip()
        clean_name = re.sub(r"\s*\([^)]+\)\s*", " ", raw_title).strip()
        return clean_name, normalize_specs(raw_specs)
    return raw_title, "Edición Estándar"


def extract_price(item) -> float | None:
    from .product import parse_price
    # Priorizar estrictamente el precio en oferta (ins) si existe en WooCommerce
    ins_el = item.select_one(".price ins .woocommerce-Price-amount, ins .amount, .price ins")
    if ins_el:
        txt = re.sub(r"[^\d.]", "", ins_el.get_text())
        val = parse_price(txt)
        if val and val > 0:
            return val

    # Si no hay oferta, buscar el precio normal (evitando tachados si los hubiera)
    amounts = item.select(".price .woocommerce-Price-amount, .price .amount")
    for el in amounts:
        # Ignorar si está dentro de un del (precio tachado original)
        if el.find_parent("del"):
            continue
        txt = re.sub(r"[^\d.]", "", el.get_text())
        val = parse_price(txt)
        if val and val > 0:
            return val

    # Último recurso: cualquier amount válido
    for el in amounts:
        txt = re.sub(r"[^\d.]", "", el.get_text())
        val = parse_price(txt)
        if val and val > 0:
            return val

    return None


def scrape_catalog() -> list[Product]:
    session = build_session()
    profile = random.choice(USER_AGENT_PROFILES)
    products: list[Product] = []
    seen: set[str] = set()
    page = 1
    current_referer = BASE_URL

    while page <= MAX_PAGES:
        url = BASE_URL if page == 1 else f"{BASE_URL}page/{page}/"
        headers = build_nav_headers(profile, current_referer)

        try:
            resp = session.get(url, headers=headers, timeout=20, allow_redirects=True)
        except requests.RequestException as exc:
            print(f"[WARN] Error de red en página {page}: {exc}")
            break

        mitigated = resp.headers.get("cf-mitigated", "")
        print(f"[Página {page}] {url} -> HTTP {resp.status_code} "
              f"(final: {resp.url}, cf-mitigated: {mitigated or 'none'})")
        if resp.status_code == 403:
            print(f"[ERROR] 403 en página {page}: {resp.text[:240]!r}")
            break
        if resp.status_code != 200:
            break
        if page > 1 and resp.url.rstrip("/") == BASE_URL.rstrip("/"):
            print("[INFO] Redirección a URL base; fin de paginación.")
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
            title_el = (item.select_one(".woocommerce-loop-product__title")
                        or item.select_one("h2, h3"))
            if not title_el:
                continue

            raw_title = sanitize_text(title_el.get_text())
            base_price = extract_price(item)
            if not raw_title or base_price is None:
                continue

            key = f"{raw_title.lower()}|{base_price:.2f}"
            if key in seen:
                continue
            seen.add(key)

            slug = slugify(raw_title)
            brand = detect_brand(raw_title)
            model_name, specs = split_model_and_specs(raw_title)

            img_el = item.select_one("img")
            img_url = ""
            if img_el:
                raw_img = (img_el.get("data-lazy-src") or img_el.get("data-src")
                           or img_el.get("src") or "")
                img_url = urllib.parse.urljoin(resp.url, raw_img)

            local_img = download_image(session, img_url, slug,
                                       base_url=resp.url, delay=IMG_DELAY,
                                       headers=img_headers)

            final_price = round(base_price * (1 + MARGEN_GANANCIA), 2)
            products.append(Product(
                source=SOURCE_SCRAPE,
                brand=brand,
                full_title=raw_title,
                model=model_name,
                specs=specs,
                price=final_price,
                price_base=base_price,
                img=local_img,
            ))
            added += 1

        if added == 0:
            break
        if page < MAX_PAGES:
            sleep_between_pages(page)
        page += 1

    return products


def run() -> list[Product]:
    """Scrape, store the scrape slice, and return the merged catalog."""
    from .merge import merged_products
    items = scrape_catalog()
    if not items:
        print("[WARN] El scraper no obtuvo productos; se conserva la slice 'scrape'.")
        return merged_products()
    replace_slice(SOURCE_SCRAPE, items)
    return merged_products()


if __name__ == "__main__":
    run()
