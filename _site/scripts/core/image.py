"""Shared image download and conversion utilities."""

from .product import IMG_DIR
from .product import slugify as _slugify

import io
import time as _time
import urllib.parse
from pathlib import Path
from typing import Optional

import requests
from PIL import Image

# ── Helpers ────────────────────────────────────────────────────────────────

def normalize_drive_url(url: str) -> str:
    """Convert Google Drive share URLs to direct download links."""
    if not url or not (u := url.strip()):
        return ""
    # https://drive.google.com/file/d/ FILE_ID /view
    if m := __import__("re").search(r"drive\.google\.com/file/d/([^/]+)", u):
        return f"https://drive.google.com/uc?export=download&id={m.group(1)}"
    # https://drive.google.com/open?id= FILE_ID
    if m := __import__("re").search(r"drive\.google\.com/open\?id=([^&]+)", u):
        return f"https://drive.google.com/uc?export=download&id={m.group(1)}"
    return u


def _session_with_retry(session: requests.Session, *, retries: int = 3,
                        backoff: float = 1.5) -> requests.Session:
    # Apply retry adapter if not already present
    from requests.adapters import HTTPAdapter
    from urllib3.util.retry import Retry
    for prefix in ("http://", "https://"):
        if session.get_adapter(prefix) is None:
            retry = Retry(
                total=retries, backoff_factor=backoff,
                status_forcelist=(429, 500, 502, 503, 504),
                allowed_methods=("GET",), raise_on_status=False,
            )
            session.mount(prefix, HTTPAdapter(max_retries=retry))
    return session


# ── Download & convert to WebP ────────────────────────────────────────────────

def download_image(
    session:       requests.Session,
    img_url:      str,
    slug:        str | None = None,
    *,
    base_url:    str        = "",
    max_side:    int        = 600,
    quality:    int        = 82,
    delay:       float      = 0.0,
    headers:     Optional[dict] = None,
    _slugify_fn  = _slugify,
) -> str:
    """
    Download ``img_url`` → convert to WebP → save to ``assets/img/{slug}.webp``.

    Returns the relative path ``./assets/img/{slug}.webp`` on success, or ``""``
    if the image could not be fetched.

    Caching: skips re-download if the local WebP exists and is > 2 KB.
    """
    img_url = normalize_drive_url(img_url)
    if not img_url or img_url.startswith("data:"):
        return ""

    if img_url.startswith("./") or img_url.startswith("/"):
        return img_url

    # Allow absolute URL to be passed with base for resolution
    if base_url and not img_url.startswith("http"):
        img_url = urllib.parse.urljoin(base_url, img_url)

    _session_with_retry(session)
    IMG_DIR.mkdir(parents=True, exist_ok=True)

    slug = slug or _slugify_fn(img_url)
    local_path = IMG_DIR / f"{slug}.webp"

    # Skip re-download if we already have a valid local copy
    if local_path.exists() and local_path.stat().st_size > 2000:
        return f"./assets/img/{slug}.webp"

    try:
        resp = session.get(img_url, timeout=20, allow_redirects=True,
                         headers=headers or {})
        if resp.status_code != 200 or not resp.content:
            return f"./assets/img/{slug}.webp" if local_path.exists() else ""

        img = Image.open(io.BytesIO(resp.content)).convert("RGB")
        if max(img.size) > max_side:
            img.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)

        img.save(local_path, "WEBP", quality=quality, method=6)

        if delay > 0:
            _time.sleep(delay)

        return f"./assets/img/{slug}.webp"

    except Exception as exc:
        print(f"[WARN] Imagen {slug}: {exc}")
        return f"./assets/img/{slug}.webp" if local_path.exists() else ""
