"""Emergent Object Storage integration.

Persist user-uploaded files (hero, logo, sponsor logo, kegiatan photos) across re-publish cycles.
- One-time init returns a session-scoped storage_key.
- put_object/get_object wrap the objstore REST API.
- Backend proxies downloads via /api/files/{path} so we control cache & auth.
"""
from __future__ import annotations
import os
import logging
from typing import Optional

import requests

logger = logging.getLogger("dmr.storage")

APP_NAME = "warga-dmr"

_STORAGE_BASE = (os.environ.get("INTEGRATION_PROXY_URL") or "").strip() or "https://integrations.emergentagent.com"
STORAGE_URL = _STORAGE_BASE.rstrip("/") + "/objstore/api/v1/storage"

_storage_key: Optional[str] = None


def init_storage() -> str:
    """Call ONCE at startup. Returns a session-scoped, reusable storage_key.
    Raises RuntimeError on init failure so callers can log and continue with graceful degradation.
    """
    global _storage_key
    if _storage_key:
        return _storage_key
    # Read env at call-time so it works after load_dotenv()
    emergent_key = os.environ.get("EMERGENT_LLM_KEY", "").strip()
    if not emergent_key:
        raise RuntimeError("EMERGENT_LLM_KEY not configured")
    resp = requests.post(f"{STORAGE_URL}/init", json={"emergent_key": emergent_key}, timeout=30)
    if resp.status_code >= 400:
        raise RuntimeError(f"Storage init failed HTTP {resp.status_code}: {resp.text[:200]}")
    data = resp.json()
    key = data.get("storage_key")
    if not key:
        raise RuntimeError(f"Storage init returned no storage_key: {data}")
    _storage_key = key
    logger.info("Object storage initialized")
    return _storage_key


def put_object(path: str, data: bytes, content_type: str) -> dict:
    """Upload bytes. Returns {'path': str, 'size': int, 'etag': str}."""
    key = init_storage()
    resp = requests.put(
        f"{STORAGE_URL}/objects/{path}",
        headers={"X-Storage-Key": key, "Content-Type": content_type},
        data=data,
        timeout=120,
    )
    resp.raise_for_status()
    return resp.json()


def get_object(path: str) -> tuple[bytes, str]:
    """Download bytes. Returns (content_bytes, content_type)."""
    key = init_storage()
    resp = requests.get(
        f"{STORAGE_URL}/objects/{path}",
        headers={"X-Storage-Key": key},
        timeout=60,
    )
    resp.raise_for_status()
    return resp.content, resp.headers.get("Content-Type", "application/octet-stream")


MIME_TYPES = {
    "jpg": "image/jpeg", "jpeg": "image/jpeg", "png": "image/png",
    "gif": "image/gif", "webp": "image/webp", "svg": "image/svg+xml",
    "pdf": "application/pdf",
}


def guess_content_type(filename: str, fallback: str = "application/octet-stream") -> str:
    ext = (filename.rsplit(".", 1)[-1] if "." in filename else "").lower()
    return MIME_TYPES.get(ext, fallback)
