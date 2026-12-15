import json
import os
import re
import urllib.parse
import requests
from bs4 import BeautifulSoup

WHATSAPP_NUMBER = "5352725002"
MARGEN_GANANCIA = 0.0
BASE_URL = "https://expresssolutions.com/categoria-producto/celulares/"
IMG_DIR = "assets/img"
OUTPUT_MD = "index.md"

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
    ext = os.path.splitext(urllib.parse.urlparse(img_url).path)[1].lower() or ".jpg"
    if ext not in {".jpg", ".jpeg", ".png", ".webp"}:
        ext = ".jpg"
    local_path = os.path.join(IMG_DIR, f"{slug}{ext}")
    try:
        r = session.get(img_url, timeout=15)
        if r.status_code == 200 and r.content:
            with open(local_path, "wb") as f:
                f.write(r.content)
            return f"./assets/img/{slug}{ext}"
    except Exception:
        pass
    return f"./assets/img/{slug}{ext}" if os.path.exists(local_path) else ""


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
    session = requests.Session()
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
    products = []
    seen = set()
    page = 1

    while page <= 10:
        url = BASE_URL if page == 1 else f"{BASE_URL}page/{page}/"
        resp = session.get(url, headers=headers, timeout=20, allow_redirects=True)
        if resp.status_code != 200:
            break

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

            img_el = item.select_one("img")
            img_url = ""
            if img_el:
                img_url = img_el.get("data-lazy-src") or img_el.get("data-src") or img_el.get("src") or ""

            local_img = download_image(session, img_url, slug)
            products.append({
                "brand": brand,
                "model": raw_title,
                "price": final_price,
                "img": local_img,
            })
            added += 1

        if added == 0:
            break
        page += 1

    return products


def generate_responsive_markdown(products: list[dict]) -> None:
    brands = sorted({p["brand"] for p in products})
    cards_html = []

    for p in sorted(products, key=lambda x: (x["brand"], x["price"])):
        msg = urllib.parse.quote(
            f"Hola, me interesa el {p['model']} (${p['price']:.2f}). ¿Qué colores tienes disponibles?"
        )
        wa_url = f"https://wa.me/{WHATSAPP_NUMBER}?text={msg}"
        img_tag = (
            f'<img src="{p["img"]}" alt="{p["model"]}" loading="lazy">'
            if p["img"]
            else '<div class="no-img">📱</div>'
        )
        cards_html.append(f"""
        <article class="card" data-brand="{p['brand']}" data-search="{(p['brand'] + ' ' + p['model']).lower()}">
          <div class="card-media">{img_tag}</div>
          <div class="card-body">
            <span class="badge">{p['brand']}</span>
            <h3 class="model">{p['model']}</h3>
            <p class="price">${p['price']:.2f} <span>USD</span></p>
            <a class="btn-wa" href="{wa_url}" target="_blank" rel="noopener">Pedir por WhatsApp</a>
          </div>
        </article>""")

    brand_buttons = ['<button class="chip active" data-brand="ALL">Todos</button>'] + [
        f'<button class="chip" data-brand="{b}">{b}</button>' for b in brands
    ]

    content = f"""---
layout: default
title: Catálogo de Dispositivos Móviles
---

<style>
  .cat-wrap {{ max-width: 1200px; margin: 0 auto; padding: 16px; font-family: system-ui, -apple-system, sans-serif; }}
  .cat-header {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 12px; margin-bottom: 16px; }}
  .cat-title {{ margin: 0; font-size: clamp(1.4rem, 2.5vw, 2rem); color: #0f172a; }}
  .cat-sub {{ margin: 4px 0 0; color: #475569; font-size: 0.95rem; }}
  .search-box {{ flex: 1 1 240px; max-width: 340px; padding: 10px 14px; border: 1px solid #cbd5e1; border-radius: 10px; font-size: 0.95rem; }}
  .chips {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 20px; }}
  .chip {{ border: 1px solid #cbd5e1; background: #fff; color: #1e293b; padding: 6px 12px; border-radius: 999px; cursor: pointer; font-size: 0.85rem; transition: .15s; }}
  .chip.active, .chip:hover {{ background: #0f172a; color: #fff; border-color: #0f172a; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 16px; }}
  .card {{ background: #fff; border: 1px solid #e2e8f0; border-radius: 14px; overflow: hidden; display: flex; flex-direction: column; box-shadow: 0 2px 8px rgba(15,23,42,.04); transition: transform .15s, box-shadow .15s; }}
  .card:hover {{ transform: translateY(-3px); box-shadow: 0 8px 20px rgba(15,23,42,.08); }}
  .card-media {{ background: #f8fafc; height: 165px; display: flex; align-items: center; justify-content: center; padding: 12px; }}
  .card-media img {{ max-height: 100%; max-width: 100%; object-fit: contain; }}
  .no-img {{ font-size: 2.5rem; }}
  .card-body {{ padding: 14px; display: flex; flex-direction: column; flex: 1; gap: 8px; }}
  .badge {{ align-self: flex-start; background: #eef2ff; color: #3730a3; font-size: 0.75rem; font-weight: 600; padding: 3px 8px; border-radius: 6px; }}
  .model {{ margin: 0; font-size: 1rem; color: #0f172a; line-height: 1.3; }}
  .price {{ margin: auto 0 4px; font-size: 1.2rem; font-weight: 700; color: #0f172a; }}
  .price span {{ font-size: 0.75rem; font-weight: 500; color: #64748b; }}
  .btn-wa {{ display: block; text-align: center; text-decoration: none; background: #16a34a; color: #fff; font-weight: 600; font-size: 0.9rem; padding: 9px 12px; border-radius: 9px; }}
  .btn-wa:hover {{ background: #15803d; }}
  @media (max-width: 480px) {{
    .grid {{ grid-template-columns: repeat(2, 1fr); gap: 10px; }}
    .card-media {{ height: 125px; }}
    .card-body {{ padding: 10px; }}
    .model {{ font-size: 0.9rem; }}
    .btn-wa {{ font-size: 0.8rem; padding: 8px; }}
  }}
</style>

<div class="cat-wrap">
  <div class="cat-header">
    <div>
      <h1 class="cat-title">Catálogo de Dispositivos Móviles</h1>
      <p class="cat-sub">Precios en USD · Consulta colores disponibles directamente por WhatsApp</p>
    </div>
    <input id="catSearch" class="search-box" type="search" placeholder="Buscar modelo o marca...">
  </div>

  <div class="chips" id="brandChips">
    {''.join(brand_buttons)}
  </div>

  <div class="grid" id="catalogGrid">
    {''.join(cards_html)}
  </div>
</div>

<script>
  (function() {{
    const chips = document.querySelectorAll('#brandChips .chip');
    const search = document.getElementById('catSearch');
    const cards = document.querySelectorAll('#catalogGrid .card');
    let activeBrand = 'ALL';

    function filterCards() {{
      const q = (search.value || '').trim().toLowerCase();
      cards.forEach(card => {{
        const matchBrand = activeBrand === 'ALL' || card.dataset.brand === activeBrand;
        const matchText = !q || card.dataset.search.includes(q);
        card.style.display = (matchBrand && matchText) ? '' : 'none';
      }});
    }}

    chips.forEach(chip => {{
      chip.addEventListener('click', () => {{
        chips.forEach(c => c.classList.remove('active'));
        chip.classList.add('active');
        activeBrand = chip.dataset.brand;
        filterCards();
      }});
    }});

    search.addEventListener('input', filterCards);
  }})();
</script>
"""

    with open(OUTPUT_MD, "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")


if __name__ == "__main__":
    items = scrape_catalog()
    generate_responsive_markdown(items)
    print(f"Generado {OUTPUT_MD} con {len(items)} productos.")
