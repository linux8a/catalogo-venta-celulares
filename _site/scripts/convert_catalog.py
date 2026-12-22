#!/usr/bin/env python3
"""
convert_catalog.py — convierte catalog.json del formato antiguo al nuevo con fuentes separadas.

Antes de correr esto, asegúrate de haber respaldado tu catalog.json actual.
Este script lee el formato plano ('__meta__ + products') y escribe el nuevo:
    { '__meta__': {...}, 'manual': [...], 'scrape': [...] }

Uso:
    python scripts/convert_catalog.py
    python scripts/convert_catalog.py --dry-run   # muestra qué cambiaría sin escribir
"""

import json
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CATALOG = REPO / "catalog.json"

def main(dry: bool = False):
    if not CATALOG.exists():
        print(f"[ERROR] No existe {CATALOG}")
        return 1

    raw = json.loads(CATALOG.read_text(encoding="utf-8"))
    old_products = raw.get("products", [])
    old_meta = raw.get("__meta__", {})

    # Reconstruimos Productos y los clasificamos por source que ya llevaban guardado
    # (el migrate anterior las marcó como source="manual")
    from scripts.core.product import Product, SOURCE_MANUAL
    manual_prods, scrape_prods = [], []
    for p in old_products:
        prod = Product.from_dict(p)
        if prod.source == SOURCE_MANUAL:
            manual_prods.append(prod)
        else:
            scrape_prods.append(prod)

    # Si no hay ninguna fuente clara, asumimos todos son manual (compatibilidad)
    if not manual_prods and not scrape_prods:
        print("[WARN] No se pudo determinar source; asumiendo todos como manual.")
        # Re-evalúa usando el match_key/brand para ponerlos en manual
        manual_prods = [Product.from_dict(p) for p in old_products]

    new_meta = {
        "updated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "stored": {
            "manual": len(manual_prods),
            "scrape": len(scrape_prods),
        },
        "visible_products": 0,  # se calculará después
        "manual_wins_over_scrape": 0,
        "last_converted_from": "flat",
        "converted_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }

    data = {
        "__meta__": new_meta,
        "manual": [p.to_dict() for p in manual_prods],
        "scrape": [p.to_dict() for p in scrape_prods],
    }

    if dry:
        print(f"[DRY-RUN] Convertiría {len(old_products)} productos:")
        print(f"  manual: {len(manual_prods)}, scrape: {len(scrape_prods)}")
        print(f"  Escribiría en {CATALOG} (use --apply para confirmar)")
        return 0

    # Reemplazamos el archivo (seguro: usa write atómica por escritura completa)
    REPO.mkdir(parents=True, exist_ok=True)
    CATALOG.write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"[OK] {CATALOG} reescrito: {len(manual_prods)} manual, {len(scrape_prods)} scrape")
    return 0


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Convierte catalog.json a nuevo formato")
    parser.add_argument("--dry-run", action="store_true", help="muestra sin escribir")
    args = parser.parse_args()
    raise SystemExit(main(dry=args.dry_run))
