"""Fonnte WhatsApp integration.

Docs: https://docs.fonnte.com/api-send-message/
- POST https://api.fonnte.com/send with multipart form
- Header: Authorization: <DEVICE_TOKEN>  (no 'Bearer' prefix)
- Body: target, message, countryCode=62
"""
from __future__ import annotations
import os
import re
import logging
from datetime import datetime, timezone
from typing import Any

import httpx

logger = logging.getLogger("dmr.fonnte")

FONNTE_URL = "https://api.fonnte.com/send"
FONNTE_TIMEOUT = 15.0


def normalize_id_phone(raw: str) -> str:
    """Normalize an Indonesian WhatsApp number to canonical 628xxx format."""
    if not raw:
        raise ValueError("empty phone number")
    v = re.sub(r"[\s().+-]", "", str(raw))
    if v.startswith("08"):
        v = "62" + v[1:]
    elif v.startswith("8"):
        v = "62" + v
    elif v.startswith("620"):
        v = "62" + v[3:]
    if not re.fullmatch(r"62\d{8,13}", v):
        raise ValueError(f"invalid Indonesian WhatsApp number: {raw}")
    return v


async def fonnte_send(target: str, message: str) -> dict[str, Any]:
    """Send a WhatsApp text message via Fonnte. Returns dict with `ok`, `raw`, `error?`."""
    token = os.environ.get("FONNTE_TOKEN", "")
    dry_run = os.environ.get("FONNTE_DRY_RUN", "false").lower() == "true"

    if dry_run:
        logger.info(f"[DRY_RUN] would send to {target}: {message[:60]}...")
        return {"ok": True, "dry_run": True, "raw": {"status": True, "target": [target]}}

    if not token:
        return {"ok": False, "error": "FONNTE_TOKEN not configured", "raw": None}

    form = {
        "target": (None, target),
        "message": (None, message),
        "countryCode": (None, "62"),
    }
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(FONNTE_TIMEOUT)) as http:
            resp = await http.post(FONNTE_URL, headers={"Authorization": token}, files=form)
        try:
            data = resp.json()
        except ValueError:
            return {"ok": False, "error": f"non-JSON response ({resp.status_code})", "raw": resp.text[:200]}
    except httpx.TimeoutException:
        return {"ok": False, "error": "timeout (delivery outcome unknown)", "raw": None}
    except httpx.HTTPError as exc:
        return {"ok": False, "error": f"network error: {exc}", "raw": None}

    if data.get("status") is True:
        return {"ok": True, "raw": data}
    return {"ok": False, "error": str(data.get("reason", "Fonnte rejected request")), "raw": data}


def build_reminder_message(app_name: str, blok: str, bulan: str, jumlah: int, bank_info: str = "") -> str:
    """Compose a friendly WhatsApp reminder message."""
    rupiah = f"Rp {jumlah:,}".replace(",", ".")
    lines = [
        f"Halo Warga Blok *{blok}* 🏠",
        "",
        f"Ini pengingat dari *{app_name}*.",
        f"Iuran K3/IPL bulan *{bulan}* sebesar *{rupiah}* belum kami terima.",
        "",
        "Mohon segera lakukan pembayaran ke rekening RT.",
    ]
    if bank_info:
        lines.append("")
        lines.append(bank_info)
    lines.append("")
    lines.append("_Terima kasih atas kerjasamanya 🙏_")
    lines.append("_Bila sudah bayar, mohon abaikan pesan ini._")
    return "\n".join(lines)


def now_utc() -> datetime:
    return datetime.now(timezone.utc)
