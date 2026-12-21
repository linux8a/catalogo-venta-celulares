"""Shared building blocks for the catalogo build pipeline."""

from .product import (
    Product,
    SOURCE_MANUAL,
    SOURCE_SCRAPE,
    slugify,
    normalize_text,
    parse_price,
    parse_capacity_tokens,
    normalize_specs,
)

__all__ = [
    "Product",
    "SOURCE_MANUAL",
    "SOURCE_SCRAPE",
    "slugify",
    "normalize_text",
    "parse_price",
    "parse_capacity_tokens",
    "normalize_specs",
]
