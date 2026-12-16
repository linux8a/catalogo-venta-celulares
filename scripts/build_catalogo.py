from pathlib import Path
import urllib.parse
from jinja2 import Environment, FileSystemLoader, TemplateNotFound, select_autoescape

REPO_ROOT = Path(__file__).resolve().parent.parent
TEMPLATE_DIR = REPO_ROOT / "templates"
TEMPLATE_NAME = "index.md.j2"
OUTPUT_MD = REPO_ROOT / "index.md"



def generate_modern_site(products: list[dict]) -> None:
    out_path = Path(OUTPUT_MD)
    out_path.parent.mkdir(parents=True, exist_ok=True)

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
        # Respaldo mínimo si falta la plantilla para no romper el flujo
        rendered = "---\nlayout: null\n---\n<h1>Catálogo de Dispositivos Móviles</h1>\n"

    out_path.write_text(rendered, encoding="utf-8")