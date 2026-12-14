import os
import re
import urllib.parse
import requests
from bs4 import BeautifulSoup

WHATSAPP_NUMBER = "5352725002"
MARGEN_GANANCIA = 0.0
BASE_URL = "https://expresssolutions.com/categoria-producto/celulares/"
IMG_DIR = "../assets/img"
OUTPUT_MD = "../index.md"

os.makedirs(IMG_DIR, exist_ok=True)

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


def download_image(session: requests.Session, img_url: str, slug: str) -> str:
    if not img_url or img_url.startswith("data:"):
        return ""
    ext = os.path.splitext(urllib.parse.urlparse(img_url).path)[1] or ".jpg"
    local_path = os.path.join(IMG_DIR, f"{slug}{ext}")
    if not os.path.exists(local_path):
        try:
            r = session.get(img_url, timeout=15)
            if r.status_code == 200 and r.content:
                with open(local_path, "wb") as f:
                    f.write(r.content)
        except Exception:
            return ""
    return f"./{local_path}"


def extract_price(item) -> float | None:
    # Prioriza precio rebajado (<ins>) si existe; si no, toma el último monto visible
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


def fetch_page(session: requests.Session, page: int) -> requests.Response | None:
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/131.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "es-ES,es;q=0.9,en;q=0.8",
        "Referer": BASE_URL,
    }
    urls = [BASE_URL] if page == 1 else [f"{BASE_URL}page/{page}/", f"{BASE_URL}?paged={page}"]
    for url in urls:
        resp = session.get(url, headers=headers, timeout=20, allow_redirects=True)
        print(f"[Página {page}] GET {url} -> HTTP {resp.status_code}")
        if resp.status_code == 200 and "li.product" in resp.text or "product" in resp.text:
            return resp
    return None


def scrape_catalog():
    session = requests.Session()
    products = []
    seen_keys = set()
    page = 1

    while page <= 15:
        resp = fetch_page(session, page)
        if not resp:
            break

        soup = BeautifulSoup(resp.text, "html.parser")
        items = soup.select("ul.products li.product, li.product")
        print(f"[Página {page}] Elementos detectados: {len(items)}")
        if not items:
            break

        added_in_page = 0
        for item in items:
            title_el = (
                item.select_one(".woocommerce-loop-product__title")
                or item.select_one("h2, h3, .product-title")
            )
            if not title_el:
                continue

            raw_title = sanitize_text(title_el.get_text())
            base_price = extract_price(item)
            if not raw_title or base_price is None:
                continue

            final_price = round(base_price * (1 + MARGEN_GANANCIA), 2)
            dedup_key = f"{raw_title.lower()}|{final_price:.2f}"
            if dedup_key in seen_keys:
                continue
            seen_keys.add(dedup_key)

            brand = detect_brand(raw_title)
            slug = slugify(f"{raw_title}-{final_price:.2f}")

            img_el = item.select_one("img")
            img_src = ""
            if img_el:
                img_src = (
                    img_el.get("data-lazy-src")
                    or img_el.get("data-src")
                    or img_el.get("src")
                    or ""
                )
            local_img = download_image(session, img_src, slug)

            products.append({
                "brand": brand,
                "model": raw_title,
                "price": final_price,
                "img": local_img,
            })
            added_in_page += 1

        print(f"[Página {page}] Productos nuevos agregados: {added_in_page}")
        if added_in_page == 0:
            break

        page += 1

    return products


def generate_markdown(products):
    grouped = {}
    for p in products:
        grouped.setdefault(p["brand"], []).append(p)

    lines = [
        "---",
        "layout: default",
        "title: Catálogo de Dispositivos Móviles",
        "---",
        "",
        "# 📱 Catálogo de Dispositivos Móviles",
        "",
        "_Precios expresados en USD · Consulta colores disponibles directamente por WhatsApp._",
        "",
    ]

    for brand in sorted(grouped.keys()):
        lines.append(f"## {brand}")
        lines.append("")
        lines.append("| Vista | Modelo y Capacidad | Precio | Pedido Directo |")
        lines.append("| :---: | :--- | :---: | :---: |")

        for item in sorted(grouped[brand], key=lambda x: x["price"]):
            img_md = (
                f'<img src="{item["img"]}" width="65" alt="{item["model"]}">'
                if item["img"]
                else "📱"
            )
            msg = urllib.parse.quote(
                f"Hola, me interesa el {item['model']} (${item['price']:.2f}). ¿Qué colores tienes disponibles?"
            )
            wa_link = f"[📲 Pedir](https://wa.me/{WHATSAPP_NUMBER}?text={msg})"
            lines.append(
                f"| {img_md} | **{item['model']}** | **${item['price']:.2f}** | {wa_link} |"
            )

        lines.append("")

    with open(OUTPUT_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


if __name__ == "__main__":
    items = scrape_catalog()
    generate_markdown(items)
    print(f"Catálogo generado con {len(items)} productos únicos.")
