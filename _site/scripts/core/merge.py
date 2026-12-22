"""
merge.py — catalog persistence and source-scoped merging.

catalog.json layout
───────────────────
    {
      "__meta__": { ... },
      "manual":  [ {product}, ... ],   # sheet + products.json (human curated)
      "scrape":  [ {product}, ... ]    # WooCommerce scraper output
    }

Each source OWNS its slice. A run of the scraper replaces only the "scrape"
list; a manual run replaces only the "manual" list. Neither can ever delete or
corrupt the other — that is what stops the two pipelines from wiping each other
out.

For display, the two slices are concatenated and de-duplicated by product id
with precedence: manual > scrape. So the same phone present in both sources
appears once, using your curated data (price, photo, colour).
"""

from .product import Product, SOURCE_MANUAL, SOURCE_SCRAPE, REPO_ROOT

import json
import time
from pathlib import Path

CATALOG_JSON = REPO_ROOT / "catalog.json"
METADATA_KEY = "__meta__"
SOURCE_KEYS = (SOURCE_MANUAL, SOURCE_SCRAPE)

# A source that returns nothing is almost always a network/permission failure,
# not a deliberate empty catalogue. Refuse to wipe in that case.
EMPTY_GUARD = True


def _read_raw() -> dict:
    if not CATALOG_JSON.exists():
        return {}
    try:
        return json.loads(CATALOG_JSON.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        print(f"[WARN] No se pudo leer {CATALOG_JSON.name}: {exc}")
        return {}


def _write_raw(data: dict) -> None:
    CATALOG_JSON.parent.mkdir(parents=True, exist_ok=True)
    CATALOG_JSON.write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def load_slice(source: str) -> list[Product]:
    """Return the stored products for one source."""
    raw = _read_raw().get(source, []) or []
    out = []
    for d in raw:
        if isinstance(d, dict):
            out.append(Product.from_dict(d))
    return out


def load_catalog() -> list[Product]:
    """All stored products from every source (may contain id collisions)."""
    out: list[Product] = []
    for source in SOURCE_KEYS:
        out.extend(load_slice(source))
    return out


def _resolve(scrape: list[Product], manual: list[Product],
             *, quiet: bool = False) -> list[Product]:
    """
    The single de-duplication rule, used for both display and stats.

    Two levels of collision:
      1. exact ``id`` (name + colour) — the identical variant in both sources
      2. ``match_key`` (name only)    — same phone, different colour/spelling

    Manual always wins, so your curated price/photo/colour is what the customer
    sees even when the scraper also found that model. Different colours of the
    same phone coming from *different* sources are treated as one entry on
    purpose: it stops the scraper adding a colour you chose not to stock.
    """
    by_id: dict[str, Product] = {}
    claimed_match: dict[str, Product] = {}

    for p in list(scrape) + list(manual):
        if p.id in by_id:
            prev = by_id[p.id]
            if prev.source == SOURCE_MANUAL and p.source == SOURCE_SCRAPE:
                continue
            by_id[p.id] = p
            continue

        holder = claimed_match.get(p.match_key)
        if holder is not None and p.source == SOURCE_SCRAPE and holder.source == SOURCE_MANUAL:
            if not quiet:
                print(f"[MERGE] scrape '{p.id}' omitido — manual '{holder.id}' "
                      f"cubre el mismo modelo")
            continue

        by_id[p.id] = p
        claimed_match.setdefault(p.match_key, p)

    return list(by_id.values())


def merged_products(*, quiet: bool = False) -> list[Product]:
    """The combined, de-duplicated list that the page renders."""
    return _resolve(load_slice(SOURCE_SCRAPE), load_slice(SOURCE_MANUAL), quiet=quiet)


def replace_slice(source: str, products: list[Product], *,
                  allow_empty: bool = False) -> int:
    """
    Fully replace one source's slice and persist. Returns how many products are
    now stored for that source.

    Refuses to blank a slice unless ``allow_empty`` is set, so a failed scrape
    or an unreachable Google Sheet never destroys existing data.
    """
    if source not in SOURCE_KEYS:
        raise ValueError(f"source inválida: {source!r}")

    if not products and EMPTY_GUARD and not allow_empty:
        stored = load_slice(source)
        print(f"[GUARD] {source} no devolvió productos. "
              f"Se conservan los {len(stored)} ya guardados "
              "(usa allow_empty=True para borrarlos a propósito).")
        return len(stored)

    # Guarantee unique ids inside the slice.
    seen: set[str] = set()
    cleaned: list[Product] = []
    for p in products:
        p.source = source
        pid = p.id
        if pid in seen:
            base, n = pid, 2
            while f"{base}-{n}" in seen:
                n += 1
            pid = f"{base}-{n}"
            p._id = pid
        seen.add(pid)
        cleaned.append(p)

    data = _read_raw()
    data[source] = [p.to_dict() for p in cleaned]
    data[METADATA_KEY] = _build_meta(data)
    _write_raw(data)

    print(f"[MERGE] {source}: {len(cleaned)} productos guardados en "
          f"{CATALOG_JSON.name}")
    return len(cleaned)


def clear_slice(source: str) -> int:
    """Delete one source's slice entirely. Returns number removed."""
    if source == "all":
        removed = 0
        data = _read_raw()
        for s in SOURCE_KEYS:
            removed += len(data.get(s, []) or [])
            data[s] = []
        data[METADATA_KEY] = _build_meta(data)
        _write_raw(data)
        return removed

    data = _read_raw()
    removed = len(data.get(source, []) or [])
    data[source] = []
    data[METADATA_KEY] = _build_meta(data)
    _write_raw(data)
    return removed


def _build_meta(data: dict) -> dict:
    """Recompute summary stats for the __meta__ block."""
    meta = data.get(METADATA_KEY, {}) or {}
    counts = {s: len(data.get(s, []) or []) for s in SOURCE_KEYS}

    objs = {
        s: [Product.from_dict(d) for d in (data.get(s, []) or []) if isinstance(d, dict)]
        for s in SOURCE_KEYS
    }

    # What the page will actually show, using the same rules as merged_products().
    display = _resolve(objs[SOURCE_SCRAPE], objs[SOURCE_MANUAL])
    shadowed = counts[SOURCE_MANUAL] + counts[SOURCE_SCRAPE] - len(display)

    meta.update({
        "updated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "stored": counts,
        "visible_products": len(display),
        "manual_wins_over_scrape": shadowed,
    })
    return meta


def stats() -> dict:
    data = _read_raw()
    counts = {s: len(data.get(s, []) or []) for s in SOURCE_KEYS}
    display = merged_products()
    brands = sorted({p.brand for p in display if p.brand})
    return {
        "stored_manual": counts[SOURCE_MANUAL],
        "stored_scrape": counts[SOURCE_SCRAPE],
        "visible": len(display),
        "hidden_duplicates": counts[SOURCE_MANUAL] + counts[SOURCE_SCRAPE] - len(display),
        "brands": len(brands),
        "min_price": min((p.price for p in display if p.price), default=0),
        "max_price": max((p.price for p in display if p.price), default=0),
    }
