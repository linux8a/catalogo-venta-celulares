import html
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

# Datos comerciales personalizables para el pie de página
STORE_TAGLINE = "Catálogo de Dispositivos Móviles"
STORE_HOURS = "Atención por WhatsApp: Lun – Sáb · 9:00 AM – 7:00 PM"
DELIVERY_INFO = "Coordinación de entrega directa y confirmación de colores al momento del pedido"
WARRANTY_INFO = "Equipos verificados · Consulta condiciones de garantía antes de confirmar tu compra"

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
    """Normaliza RAM, RAM virtual y almacenamiento a un formato legible y uniforme."""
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
    """Separa el nombre limpio del modelo y su capacidad normalizada."""
    match = re.search(r"\(([^)]+)\)", raw_title)
    if match:
        raw_specs = match.group(1).strip()
        clean_name = re.sub(r"\s*\([^)]+\)\s*", " ", raw_title).strip()
        return clean_name, normalize_specs(raw_specs)
    return raw_title, "Edición Estándar"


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
            model_name, specs = split_model_and_specs(raw_title)

            img_el = item.select_one("img")
            img_url = ""
            if img_el:
                img_url = img_el.get("data-lazy-src") or img_el.get("data-src") or img_el.get("src") or ""

            local_img = download_image(session, img_url, slug)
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
        page += 1

    return products


def generate_modern_site(products: list[dict]) -> None:
    brands = sorted({p["brand"] for p in products})
    brand_counts = {b: sum(1 for p in products if p["brand"] == b) for b in brands}

    wa_icon = (
        '<svg width="17" height="17" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
        '<path d="M20.52 3.48A11.86 11.86 0 0 0 12.06 0C5.5 0 .16 5.34.16 11.9c0 2.1.55 4.15 1.6 5.96L0 24l6.31-1.65a11.87 11.87 0 0 0 5.75 1.47h.01c6.56 0 11.9-5.34 11.9-11.9 0-3.18-1.24-6.17-3.45-8.44ZM12.07 21.8h-.01a9.87 9.87 0 0 1-5.03-1.38l-.36-.21-3.74.98 1-3.65-.24-.37a9.85 9.85 0 0 1-1.51-5.27c0-5.45 4.44-9.89 9.9-9.89 2.64 0 5.13 1.03 7 2.9a9.83 9.83 0 0 1 2.89 7c0 5.46-4.44 9.89-9.9 9.89Zm5.43-7.41c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.16-.17.2-.35.22-.64.07-.3-.15-1.25-.46-2.39-1.47-.88-.79-1.48-1.76-1.65-2.06-.17-.3-.02-.46.13-.61.13-.13.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.03-.52-.07-.15-.67-1.61-.92-2.21-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48 0 1.46 1.07 2.88 1.21 3.07.15.2 2.1 3.2 5.08 4.49.71.31 1.26.49 1.69.63.71.23 1.36.2 1.87.12.57-.09 1.76-.72 2.01-1.41.25-.7.25-1.29.17-1.41-.07-.13-.27-.2-.57-.35Z"/>'
        '</svg>'
    )

    cards_html = []
    for idx, p in enumerate(sorted(products, key=lambda x: (x["brand"], x["price"]))):
        bg_badge, fg_badge = BRAND_COLORS.get(p["brand"], ("#eef2ff", "#3730a3"))
        msg = urllib.parse.quote(
            f"Hola, me interesa el {p['full_title']} (${p['price']:.2f}). ¿Qué colores tienes disponibles?"
        )
        wa_url = f"https://wa.me/{WHATSAPP_NUMBER}?text={msg}"
        safe_model = html.escape(p["model"])
        safe_specs = html.escape(p["specs"])
        safe_brand = html.escape(p["brand"])
        search_attr = html.escape(f"{p['brand']} {p['full_title']} {p['specs']}".lower())

        img_tag = (
            f'<img src="{p["img"]}" alt="{safe_model}" loading="lazy">'
            if p["img"]
            else '<div class="no-img">📱</div>'
        )
        cards_html.append(f"""
        <article class="card" data-index="{idx}" data-brand="{safe_brand}" data-price="{p['price']:.2f}" data-search="{search_attr}">
          <div class="card-top">
            <span class="badge" style="background:{bg_badge};color:{fg_badge};">{safe_brand}</span>
            <span class="stock-dot">Disponible</span>
          </div>
          <div class="card-media">{img_tag}</div>
          <div class="card-body">
            <h3 class="model">{safe_model}</h3>
            <div class="specs-row">
              <span class="spec-pill">{safe_specs}</span>
              <span class="spec-pill muted">Varios colores</span>
            </div>
            <div class="price-row">
              <div>
                <span class="price-label">Precio</span>
                <div class="price">${p['price']:.2f} <small>USD</small></div>
              </div>
            </div>
            <a class="btn-wa" href="{wa_url}" target="_blank" rel="noopener">
              {wa_icon}
              <span>Pedir por WhatsApp</span>
            </a>
          </div>
        </article>""")

    brand_buttons = [
        f'<button class="chip active" data-brand="ALL">Todos <span class="cnt">{len(products)}</span></button>'
    ] + [
        f'<button class="chip" data-brand="{html.escape(b)}">{html.escape(b)} <span class="cnt">{brand_counts[b]}</span></button>'
        for b in brands
    ]

    general_wa = f"https://wa.me/{WHATSAPP_NUMBER}?text={urllib.parse.quote('Hola, quisiera consultar disponibilidad de equipos del catálogo.')}"

    page_html = f"""---
layout: null
---
<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{html.escape(STORE_TAGLINE)}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
  <style>
    :root {{
      --bg: #f1f5f9;
      --surface: #ffffff;
      --ink: #0f172a;
      --muted: #64748b;
      --border: #e2e8f0;
      --accent: #2563eb;
      --wa: #16a34a;
    }}
    * {{ box-sizing: border-box; }}
    html {{ scroll-behavior: smooth; }}
    body {{
      margin: 0;
      font-family: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif;
      background: var(--bg);
      color: var(--ink);
      -webkit-font-smoothing: antialiased;
    }}
    .hero {{
      background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 55%, #0284c7 100%);
      color: #fff;
      padding: 32px 16px 44px;
      position: relative;
      overflow: hidden;
    }}
    .hero::after {{
      content: "";
      position: absolute;
      inset: 0;
      background: radial-gradient(circle at 85% 20%, rgba(56, 189, 248, 0.25), transparent 50%);
      pointer-events: none;
    }}
    .hero-inner {{
      max-width: 1220px;
      margin: 0 auto;
      position: relative;
      z-index: 1;
    }}
    .hero-pill {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      background: rgba(255, 255, 255, 0.14);
      border: 1px solid rgba(255, 255, 255, 0.22);
      backdrop-filter: blur(8px);
      padding: 5px 12px;
      border-radius: 999px;
      font-size: 0.78rem;
      font-weight: 600;
      letter-spacing: 0.02em;
      margin-bottom: 12px;
    }}
    .hero h1 {{
      margin: 0 0 8px;
      font-size: clamp(1.65rem, 3.4vw, 2.5rem);
      font-weight: 800;
      letter-spacing: -0.02em;
    }}
    .hero p {{
      margin: 0 0 20px;
      color: rgba(241, 245, 249, 0.9);
      font-size: clamp(0.92rem, 1.5vw, 1.05rem);
      max-width: 620px;
    }}
    .toolbar {{
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      align-items: center;
    }}
    .search-wrap {{
      position: relative;
      flex: 1 1 280px;
      max-width: 440px;
    }}
    .search-wrap svg {{
      position: absolute;
      left: 14px;
      top: 50%;
      transform: translateY(-50%);
      color: #64748b;
      pointer-events: none;
    }}
    .search-box {{
      width: 100%;
      padding: 12px 14px 12px 40px;
      border: none;
      border-radius: 12px;
      font-family: inherit;
      font-size: 0.95rem;
      background: #ffffff;
      color: var(--ink);
      box-shadow: 0 10px 25px rgba(2, 6, 23, 0.22);
      outline: none;
    }}
    .sort-select {{
      padding: 12px 14px;
      border: none;
      border-radius: 12px;
      font-family: inherit;
      font-size: 0.9rem;
      font-weight: 600;
      background: rgba(255, 255, 255, 0.95);
      color: var(--ink);
      cursor: pointer;
      box-shadow: 0 10px 25px rgba(2, 6, 23, 0.18);
    }}
    .main-wrap {{
      max-width: 1220px;
      margin: -22px auto 36px;
      padding: 0 16px;
      position: relative;
      z-index: 2;
    }}
    .chips-bar {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 12px;
      box-shadow: 0 8px 24px rgba(15, 23, 42, 0.06);
      display: flex;
      gap: 8px;
      overflow-x: auto;
      scrollbar-width: none;
      margin-bottom: 18px;
    }}
    .chips-bar::-webkit-scrollbar {{ display: none; }}
    .chip {{
      flex: 0 0 auto;
      display: inline-flex;
      align-items: center;
      gap: 6px;
      border: 1px solid var(--border);
      background: #f8fafc;
      color: #334155;
      padding: 7px 13px;
      border-radius: 999px;
      font-family: inherit;
      font-size: 0.84rem;
      font-weight: 600;
      cursor: pointer;
      transition: all .18s ease;
    }}
    .chip .cnt {{
      background: rgba(15, 23, 42, 0.08);
      padding: 1px 7px;
      border-radius: 999px;
      font-size: 0.74rem;
    }}
    .chip:hover {{ border-color: #94a3b8; background: #fff; }}
    .chip.active {{
      background: linear-gradient(135deg, #1e3a8a, #2563eb);
      color: #fff;
      border-color: transparent;
      box-shadow: 0 4px 12px rgba(37, 99, 235, 0.3);
    }}
    .chip.active .cnt {{
      background: rgba(255, 255, 255, 0.22);
      color: #fff;
    }}
    .results-meta {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 14px;
      font-size: 0.86rem;
      color: var(--muted);
      font-weight: 500;
    }}
    .grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(245px, 1fr));
      gap: 18px;
    }}
    .card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 18px;
      overflow: hidden;
      display: flex;
      flex-direction: column;
      box-shadow: 0 4px 14px rgba(15, 23, 42, 0.04);
      transition: transform .2s ease, box-shadow .2s ease, border-color .2s ease;
    }}
    .card:hover {{
      transform: translateY(-4px);
      border-color: #bfdbfe;
      box-shadow: 0 14px 30px rgba(15, 23, 42, 0.1);
    }}
    .card-top {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 12px 14px 0;
    }}
    .badge {{
      font-size: 0.72rem;
      font-weight: 700;
      padding: 4px 9px;
      border-radius: 8px;
      letter-spacing: 0.01em;
    }}
    .stock-dot {{
      display: inline-flex;
      align-items: center;
      gap: 5px;
      font-size: 0.72rem;
      font-weight: 600;
      color: #15803d;
    }}
    .stock-dot::before {{
      content: "";
      width: 7px;
      height: 7px;
      border-radius: 50%;
      background: #22c55e;
    }}
    .card-media {{
      height: 175px;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 14px;
      background: radial-gradient(circle at center, #f8fafc 0%, #ffffff 75%);
    }}
    .card-media img {{
      max-height: 100%;
      max-width: 100%;
      object-fit: contain;
      transition: transform .25s ease;
    }}
    .card:hover .card-media img {{ transform: scale(1.04); }}
    .no-img {{ font-size: 2.8rem; }}
    .card-body {{
      padding: 4px 16px 16px;
      display: flex;
      flex-direction: column;
      flex: 1;
      gap: 10px;
    }}
    .model {{
      margin: 0;
      font-size: 1.04rem;
      font-weight: 700;
      color: var(--ink);
      line-height: 1.3;
    }}
    .specs-row {{
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
    }}
    .spec-pill {{
      background: #f1f5f9;
      color: #1e293b;
      font-size: 0.74rem;
      font-weight: 600;
      padding: 4px 9px;
      border-radius: 7px;
    }}
    .spec-pill.muted {{
      color: var(--muted);
      font-weight: 500;
    }}
    .price-row {{
      margin-top: auto;
      padding-top: 8px;
      border-top: 1px dashed var(--border);
      display: flex;
      align-items: baseline;
      justify-content: space-between;
    }}
    .price-label {{
      display: block;
      font-size: 0.7rem;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      color: var(--muted);
      font-weight: 600;
    }}
    .price {{
      font-size: 1.35rem;
      font-weight: 800;
      color: var(--ink);
      letter-spacing: -0.02em;
    }}
    .price small {{
      font-size: 0.75rem;
      font-weight: 600;
      color: var(--muted);
    }}
    .btn-wa {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 8px;
      width: 100%;
      text-decoration: none;
      background: linear-gradient(135deg, #16a34a, #15803d);
      color: #fff;
      font-weight: 700;
      font-size: 0.88rem;
      padding: 11px 14px;
      border-radius: 11px;
      box-shadow: 0 4px 12px rgba(22, 163, 74, 0.24);
      transition: transform .15s ease, box-shadow .15s ease;
    }}
    .btn-wa:hover {{
      transform: translateY(-1px);
      box-shadow: 0 6px 16px rgba(22, 163, 74, 0.34);
    }}
    .empty-state {{
      display: none;
      text-align: center;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 40px 20px;
      color: var(--muted);
    }}
    .fab-wa {{
      position: fixed;
      right: 18px;
      bottom: 18px;
      z-index: 50;
      display: inline-flex;
      align-items: center;
      gap: 8px;
      background: #16a34a;
      color: #fff;
      text-decoration: none;
      font-weight: 700;
      font-size: 0.88rem;
      padding: 12px 16px;
      border-radius: 999px;
      box-shadow: 0 10px 25px rgba(22, 163, 74, 0.4);
    }}
    .site-footer {{
      background: #0f172a;
      color: #e2e8f0;
      padding: 36px 16px 88px;
      margin-top: 24px;
    }}
    .footer-inner {{
      max-width: 1220px;
      margin: 0 auto;
    }}
    .footer-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
      gap: 20px;
      padding-bottom: 24px;
      border-bottom: 1px solid rgba(148, 163, 184, 0.2);
    }}
    .footer-col h4 {{
      margin: 0 0 8px;
      font-size: 0.92rem;
      font-weight: 700;
      color: #ffffff;
    }}
    .footer-col p {{
      margin: 0;
      font-size: 0.84rem;
      line-height: 1.5;
      color: #94a3b8;
    }}
    .footer-bottom {{
      padding-top: 16px;
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 10px;
      font-size: 0.8rem;
      color: #94a3b8;
    }}
    .back-top {{
      color: #38bdf8;
      text-decoration: none;
      font-weight: 600;
    }}
    .back-top:hover {{ text-decoration: underline; }}
    @media (max-width: 540px) {{
      .hero {{ padding: 24px 14px 38px; }}
      .grid {{ grid-template-columns: repeat(2, 1fr); gap: 10px; }}
      .card {{ border-radius: 14px; }}
      .card-top {{ padding: 9px 10px 0; }}
      .stock-dot {{ display: none; }}
      .card-media {{ height: 130px; padding: 10px; }}
      .card-body {{ padding: 4px 10px 12px; gap: 7px; }}
      .model {{ font-size: 0.9rem; }}
      .spec-pill {{ font-size: 0.69rem; padding: 3px 7px; }}
      .price {{ font-size: 1.12rem; }}
      .btn-wa {{ font-size: 0.78rem; padding: 9px 8px; gap: 5px; }}
      .btn-wa svg {{ width: 14px; height: 14px; }}
    }}
  </style>
</head>
<body id="top">
  <header class="hero">
    <div class="hero-inner">
      <div class="hero-pill">⚡ Equipos Nuevos · Entrega Rápida · Garantía</div>
      <h1>{html.escape(STORE_TAGLINE)}</h1>
      <p>Explora los modelos disponibles por marca y capacidad. Haz clic en cualquier equipo para consultar colores y coordinar tu pedido directo por WhatsApp.</p>
      <div class="toolbar">
        <div class="search-wrap">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>
          <input id="catSearch" class="search-box" type="search" placeholder="Buscar por marca, modelo o memoria (ej. 128 GB)...">
        </div>
        <select id="sortSelect" class="sort-select" aria-label="Ordenar productos">
          <option value="default">Ordenar: Por marca</option>
          <option value="price-asc">Precio: Menor a mayor</option>
          <option value="price-desc">Precio: Mayor a menor</option>
        </select>
      </div>
    </div>
  </header>

  <main class="main-wrap">
    <div class="chips-bar" id="brandChips">
      {''.join(brand_buttons)}
    </div>

    <div class="results-meta">
      <span id="visibleCount">Mostrando {len(products)} equipos disponibles</span>
      <span>Precios en USD</span>
    </div>

    <div class="grid" id="catalogGrid">
      {''.join(cards_html)}
    </div>

    <div class="empty-state" id="emptyState">
      <strong>No encontramos equipos con ese criterio</strong>
      <p>Prueba borrando el texto de búsqueda o selecciona "Todos" en las marcas.</p>
    </div>
  </main>

  <footer class="site-footer">
    <div class="footer-inner">
      <div class="footer-grid">
        <div class="footer-col">
          <h4>Atención y Pedidos</h4>
          <p>{html.escape(STORE_HOURS)}<br>Respuesta directa por WhatsApp sin intermediarios.</p>
        </div>
        <div class="footer-col">
          <h4>Entrega y Disponibilidad</h4>
          <p>{html.escape(DELIVERY_INFO)}.</p>
        </div>
        <div class="footer-col">
          <h4>Garantía y Soporte</h4>
          <p>{html.escape(WARRANTY_INFO)}.</p>
        </div>
      </div>
      <div class="footer-bottom">
        <span>{html.escape(STORE_TAGLINE)} · Precios expresados en USD</span>
        <a class="back-top" href="#top">↑ Volver arriba</a>
      </div>
    </div>
  </footer>

  <a class="fab-wa" href="{general_wa}" target="_blank" rel="noopener">
    {wa_icon}
    <span>Consultar por WhatsApp</span>
  </a>

  <script>
    (function() {{
      const chips = document.querySelectorAll('#brandChips .chip');
      const search = document.getElementById('catSearch');
      const sortSelect = document.getElementById('sortSelect');
      const grid = document.getElementById('catalogGrid');
      const cards = Array.from(document.querySelectorAll('#catalogGrid .card'));
      const countLabel = document.getElementById('visibleCount');
      const emptyState = document.getElementById('emptyState');
      let activeBrand = 'ALL';

      function updateView() {{
        const q = (search.value || '').trim().toLowerCase();
        const sortBy = sortSelect.value;

        const sorted = [...cards].sort((a, b) => {{
          if (sortBy === 'price-asc') return parseFloat(a.dataset.price) - parseFloat(b.dataset.price);
          if (sortBy === 'price-desc') return parseFloat(b.dataset.price) - parseFloat(a.dataset.price);
          return parseInt(a.dataset.index, 10) - parseInt(b.dataset.index, 10);
        }});

        let visible = 0;
        sorted.forEach(card => {{
          const matchBrand = activeBrand === 'ALL' || card.dataset.brand === activeBrand;
          const matchText = !q || card.dataset.search.includes(q);
          const show = matchBrand && matchText;
          card.style.display = show ? '' : 'none';
          if (show) visible++;
          grid.appendChild(card);
        }});

        countLabel.textContent = `Mostrando ${{visible}} ${{visible === 1 ? 'equipo disponible' : 'equipos disponibles'}}`;
        emptyState.style.display = visible === 0 ? 'block' : 'none';
      }}

      chips.forEach(chip => {{
        chip.addEventListener('click', () => {{
          chips.forEach(c => c.classList.remove('active'));
          chip.classList.add('active');
          activeBrand = chip.dataset.brand;
          updateView();
        }});
      }});

      search.addEventListener('input', updateView);
      sortSelect.addEventListener('change', updateView);
    }})();
  </script>
</body>
</html>
"""

    with open(OUTPUT_MD, "w", encoding="utf-8") as f:
        f.write(page_html.strip() + "\n")


if __name__ == "__main__":
    items = scrape_catalog()
    generate_modern_site(items)
    print(f"Catálogo moderno generado con {len(items)} productos.")
