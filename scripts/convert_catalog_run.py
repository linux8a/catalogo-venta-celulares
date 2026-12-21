#!/usr/bin/env python3
"""Build the new-format catalog.json from the old flat products array."""
import json, time
from core.product import Product

CATALOG = "/home/argochoa/Documents/Docker/catalogo_solution/catalog.json"
raw = json.loads(open(CATALOG).read())
old_prods = raw.get("products", [])

manual = [Product.from_dict(p) for p in old_prods if p.get("source") == "manual"]
scrape = [Product.from_dict(p) for p in old_prods if p.get("source") == "scrape"]

# classify unknown as manual for migration compatibility
if not manual and not scrape:
    manual = [Product.from_dict(p) for p in old_prods]

data = {
    "__meta__": {
        "updated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "stored": {"manual": len(manual), "scrape": len(scrape)},
        "visible_products": len(manual),
        "manual_wins_over_scrape": 0,
        "last_converted_from": "flat",
        "converted_at": time.strftime("%Y-%m-%dT%H:%M:%SZ"),
    },
    "manual": [p.to_dict() for p in manual],
    "scrape": [p.to_dict() for p in scrape],
}
print(json.dumps(data, indent=2, ensure_ascii=False))
