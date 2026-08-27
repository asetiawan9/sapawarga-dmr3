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
    data: dict = {}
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
    """Compose a friendly WhatsApp reminder message (DEFAULT template)."""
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


# Default template exposed to admin as an editable string with placeholders.
DEFAULT_REMINDER_TEMPLATE = (
    "Halo Warga Blok *{blok}* 🏠\n"
    "\n"
    "Ini pengingat dari *{appName}*.\n"
    "Iuran K3/IPL bulan *{bulan}* sebesar *{jumlah}* belum kami terima.\n"
    "\n"
    "Mohon segera lakukan pembayaran ke rekening RT.\n"
    "\n"
    "🏦 *{bankName}*\n"
    "No. Rek: *{bankAccount}*\n"
    "a.n. {bankHolder}\n"
    "\n"
    "_Terima kasih atas kerjasamanya 🙏_\n"
    "_Bila sudah bayar, mohon abaikan pesan ini._"
)


def render_reminder_template(template: str, ctx: dict) -> str:
    """Substitute {placeholder} tokens in template using ctx. Unknown placeholders are left as-is."""
    if not template:
        template = DEFAULT_REMINDER_TEMPLATE
    out = template
    for k, v in ctx.items():
        out = out.replace('{' + k + '}', str(v if v is not None else ''))
    return out


def build_reminder_context(app_name: str, blok: str, bulan: str, jumlah: int, nama: str = "",
                            bank_name: str = "", bank_account: str = "", bank_holder: str = "") -> dict:
    rupiah = f"Rp {jumlah:,}".replace(",", ".")
    return {
        'appName': app_name or 'WARGA RT DM RESIDENCE',
        'blok': blok or '',
        'bulan': bulan or '',
        'jumlah': rupiah,
        'jumlahAngka': str(jumlah or 0),
        'nama': nama or 'Warga',
        'bankName': bank_name or '',
        'bankAccount': bank_account or '',
        'bankHolder': bank_holder or '',
    }


def now_utc() -> datetime:
    return datetime.now(timezone.utc)
