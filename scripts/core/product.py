"""
product.py — shared data model and helpers for the catalogo build pipeline.

Product dict schema
──────────────────
All products share this schema regardless of source.

    {
        "id":          str,   # stable across runs; lowercase; no spaces
        "source":      str,   # "manual" | "scrape"
        "brand":       str,
        "full_title":  str,
        "model":       str,   # same as full_title for display compatibility
        "color":       str,
        "specs":       str,
        "price":       float,
        "price_base":  float,
        "img":         str,
        "wa_url":      str,
        "search_text": str,
    }
"""

import re
import urllib.parse
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

# ── Source constants ──────────────────────────────────────────────────────────
SOURCE_MANUAL = "manual"
SOURCE_SCRAPE = "scrape"

# ── Paths ────────────────────────────────────────────────────────────────────
# scripts/core/product.py → repo root is three levels up
REPO_ROOT = Path(__file__).resolve().parent.parent.parent
IMG_DIR   = REPO_ROOT / "assets" / "img"

# ── Branding ─────────────────────────────────────────────────────────────────
BRAND_COLORS: dict[str, tuple[str, str]] = {
    "Samsung":            ("#eff6ff", "#1d4ed8"),
    "Xiaomi / Redmi / POCO": ("#fff7ed", "#c2410c"),
    "HOTWAV":             ("#fefce8", "#a16207"),
    "Cubot":              ("#f0fdf4", "#15803d"),
    "Alcatel":            ("#eef2ff", "#4338ca"),
    "INVENS":             ("#f5f3ff", "#6d28d9"),
    "BLU":                ("#ecfeff", "#0e7490"),
    "Motorola":           ("#eff6ff", "#1e40af"),
    "TCL":                ("#fef2f2", "#b91c1c"),
    "TECNO":              ("#f0f9ff", "#0369a1"),
    "iTel":               ("#fff1f2", "#be123c"),
    "SKY":                ("#f0fdfa", "#0f766e"),
    "CLOVERTEK":          ("#f8fafc", "#334155"),
    "Honor":              ("#f0fdf4", "#166534"),
    "Teclast":            ("#eff6ff", "#1e40af"),
    "Generica / Android": ("#f9fafb", "#374151"),
    "Otras Marcas":        ("#f9fafb", "#374151"),
}

WHATSAPP_NUMBER = "5352725002"

# ── Helpers ───────────────────────────────────────────────────────────────────

def slugify(text: str) -> str:
    """Lowercase hyphenated slug, strips leading/trailing hyphens."""
    return re.sub(r"[^a-zA-Z0-9]+", "-", text.lower()).strip("-")


def normalize_text(text: str) -> str:
    """Collapse whitespace and strip."""
    return re.sub(r"\s+", " ", text.strip())


def parse_price(raw: str | None) -> float | None:
    """Parse a price string (handles 34.99, 34,99, $34.99, etc.)."""
    if not raw:
        return None
    cleaned = str(raw).strip()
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


def parse_capacity_tokens(spec_text: str):
    """
    Extract (number, unit) pairs from a specs string.
    Returns list of (int, "GB"|"TB").
    """
    return re.findall(r"(\d+)\s*(tb|gb)?", spec_text, flags=re.IGNORECASE)


def normalize_specs(raw_specs: str | None, *,
                   extract_virtual: bool = True) -> str:
    """
    Convert raw specs like '(4+6+128GB)' into a human display string.
    Handles virtual RAM notation: '(4+6+128GB)' → '4 GB (+6 GB virtual) · 128 GB'
    Falls back to a clean version of the raw text.
    """
    if not raw_specs:
        return "Edición Estándar"
    s = raw_specs.strip()
    # Null sentinel
    if s.lower() in {
        "edición estándar", "edicion estandar",
        "estándar", "estandar", "standard", "-", ""
    }:
        return "Edición Estándar"

    # Virtual RAM extraction: "(4+6+128GB)" etc.
    virt_str: str | None = None
    if extract_virtual:
        m = re.search(r"\(\s*\+?\s*(\d+)\s*(?:gb)?\s*virtual\s*\)", s, flags=re.IGNORECASE)
        if m:
            virt_str = f"+{m.group(1)} GB virtual"
            s = re.sub(r"\(\s*\+?\s*(\d+)\s*(?:gb)?\s*virtual\s*\)", "", s, flags=re.IGNORECASE).strip()
        else:
            # Try (ram+virt+storage) pattern: "(4+6+128GB)"
            m3 = re.match(r"^\s*\(?(\d+)\s*\+\s*(\d+)\s*\+\s*(\d+)\s*(gb|tb)?\)?\s*$", s, flags=re.IGNORECASE)
            if m3:
                ram_v, virt_v = int(m3.group(1)), int(m3.group(2))
                stor_val = int(m3.group(3))
                stor_unit = (m3.group(4) or "GB").upper()
                virt_str = f"+{virt_v} GB virtual"
                if virt_v > ram_v:
                    virt_str = f"+{virt_v} GB virtual"
                return (
                    f"{ram_v} GB"
                    + (f" ({virt_str})" if virt_str else "")
                    + f" · {stor_val} {stor_unit}"
                )

    tokens = parse_capacity_tokens(s)
    if not tokens:
        return re.sub(r"\s*gb\b", " GB", s, flags=re.IGNORECASE).strip()

    parts = []
    for num, unit in tokens:
        u = (unit or "GB").upper()
        if u not in {"GB", "TB"}:
            u = "GB"
        parts.append((int(num), u))

    if len(parts) >= 3:
        ram_val,   ram_unit   = parts[0]
        virt_val,  virt_unit  = parts[1]
        stor_val,  stor_unit  = parts[-1]
        virt_part = (f" ({virt_val} {virt_unit} virtual)" if virt_val != ram_val else
                     f" (+{virt_val} {virt_unit})" if virt_val else "")
        return f"{ram_val} {ram_unit}{virt_part} · {stor_val} {stor_unit}"

    if len(parts) == 2:
        ram_val, ram_unit = parts[0]
        stor_val, stor_unit = parts[1]
        ram_str = f"{ram_val} {ram_unit}" + (f" ({virt_str})" if virt_str else "")
        return f"{ram_str} · {stor_val} {stor_unit}"

    val, u = parts[0]
    return f"{val} {u}"


def detect_brand(title: str) -> str:
    """Map a product title to a canonical brand name."""
    BRAND_MAP = [
        ("Samsung",            ["galaxy", "samsung"]),
        ("Xiaomi / Redmi / POCO", ["redmi", "poco", "xiaomi"]),
        ("HOTWAV",             ["hotwav"]),
        ("Cubot",              ["cubot"]),
        ("Alcatel",            ["alcatel"]),
        ("INVENS",             ["invens"]),
        ("BLU",                ["blu"]),
        ("Motorola",           ["moto", "motorola"]),
        ("TCL",                ["tcl"]),
        ("TECNO",              ["tecno", "spark"]),
        ("iTel",               ["itel"]),
        ("SKY",                ["sky"]),
        ("CLOVERTEK",          ["clovertek"]),
        ("Honor",              ["honor"]),
        ("Teclast",            ["teclast"]),
    ]
    low = title.lower()
    for brand, keywords in BRAND_MAP:
        if any(k in low for k in keywords):
            return brand
    return "Otras Marcas"


# ── Product dataclass ─────────────────────────────────────────────────────────

@dataclass
class Product:
    """A single catalog product."""
    source:      str           = ""          # "manual" | "scrape"
    brand:       str           = ""
    full_title:  str           = ""
    model:       str           = ""          # alias for full_title
    color:       str           = ""
    specs:       str           = "Edición Estándar"
    price:       float         = 0.0
    price_base:  float         = 0.0
    img:         str           = ""
    wa_url:      str           = ""
    search_text: str           = ""
    _id:         Optional[str] = field(default=None, init=True, repr=False)
    _match_key:  Optional[str] = field(default=None, init=True, repr=False)

    # runtime-only (not persisted in dict)
    badge_bg: str = ""
    badge_fg: str = ""

    @property
    def id(self) -> str:
        """
        Stable per-variant id: name + colour. Two colours of the same phone are
        two catalog entries, so they need distinct ids.
        """
        if self._id:
            return self._id
        base = self.full_title or self.model
        self._id = slugify(f"{base}-{self.color}" if self.color else base)
        return self._id

    @property
    def match_key(self) -> str:
        """
        Coarser key used to detect "the same phone" across sources:
        removes parenthetical specs, symbols, spaces, and case differences so
        'Alcatel 1 (1+16Gb)' and 'Alcatel 1' match correctly.
        """
        if self._match_key:
            return self._match_key
        # Quitar todo lo que está entre paréntesis (memorias, RAM, etc.)
        name = re.sub(r"\([^)]*\)", " ", self.full_title or self.model or "")
        # Quitar palabras como color, specs, etc.
        name = re.sub(r"\b(color|colour|gb|tb)\b", " ", name, flags=re.IGNORECASE)
        # Dejar solo letras y números en minúsculas y sin espacios intermedios
        cleaned = "".join(ch.lower() for ch in name if ch.isalnum())
        self._match_key = cleaned if cleaned else slugify(self.full_title)
        return self._match_key

    def __post_init__(self):
        # Back-fill aliases
        if not self.model:
            self.model = self.full_title
        if not self.search_text:
            self.search_text = " ".join([
                self.brand, self.full_title, self.color, self.specs
            ]).lower()

    def to_dict(self) -> dict:
        return {
            "id":         self.id,
            "match_key":  self.match_key,
            "source":     self.source,
            "brand":      self.brand,
            "full_title": self.full_title,
            "model":      self.model,
            "color":      self.color,
            "specs":      self.specs,
            "price":       round(self.price, 2),
            "price_base":  round(self.price_base, 2),
            "img":         self.img,
            "wa_url":      self.wa_url,
            "search_text": self.search_text,
            "badge_bg":    self.badge_bg,
            "badge_fg":    self.badge_fg,
        }

    @classmethod
    def from_dict(cls, d: dict) -> "Product":
        p = cls(
            source     = d.get("source", ""),
            brand      = d.get("brand", ""),
            full_title = d.get("full_title", ""),
            model      = d.get("model", ""),
            color      = d.get("color", ""),
            specs      = d.get("specs", "Edición Estándar"),
            price      = float(d.get("price", 0) or 0),
            price_base = float(d.get("price_base", 0) or 0),
            img        = d.get("img", ""),
            wa_url     = d.get("wa_url", ""),
            search_text= d.get("search_text", ""),
        )
        # Preserve stored identity so a product keeps its id across runs even if
        # the title is later edited (avoids churn in git diffs).
        if d.get("id"):
            p._id = d["id"]
        if d.get("match_key"):
            p._match_key = d["match_key"]
        p.badge_bg = d.get("badge_bg", "")
        p.badge_fg = d.get("badge_fg", "")
        return p

    def apply_margin(self, margen: float) -> None:
        """Reprice with a margin multiplier in-place."""
        if margen and margen > 0:
            self.price = round(self.price_base * (1 + margen), 2)
        else:
            self.price = self.price_base

    def build_wa_url(self, number: str | None = None) -> str:
        color_txt = f" en color {self.color}" if self.color else ""
        msg = (
            f"Hola, me interesa el {self.full_title}{color_txt}"
            f" (${self.price:.2f}). ¿Sigue disponible?"
        )
        num = number or WHATSAPP_NUMBER
        return f"https://wa.me/{num}?text={urllib.parse.quote(msg)}"

    def enrich(self, number: str | None = None) -> "Product":
        """Populate badge colors and WhatsApp URL."""
        bg, fg = BRAND_COLORS.get(self.brand, ("#eef2ff", "#3730a3"))
        self.badge_bg = bg
        self.badge_fg = fg
        self.wa_url = self.build_wa_url(number)
        return self
