"""Regression tests for Iuran sync + Kas ledger balance.

Verifies:
- sync_iuran_from_kas correctly handles: single month, range "s.d.", "dan", "+", multi-blok
- /api/kas returns ledger-based saldoAwal (opening balance + tx-before-month)
- Advance payments in a prior month get credited to the specified future month(s)
"""
import os
import re
import pytest
import httpx

API_URL_BASE = os.environ.get("REACT_APP_BACKEND_URL", "http://localhost:8001").rstrip("/")
API = f"{API_URL_BASE}/api"
SUPER_EMAIL = os.environ.get("TEST_SUPER_EMAIL", "dm.residence24@gmail.com")
SUPER_PASS = os.environ.get("TEST_SUPER_PASS", "#Admin@2026#")


@pytest.fixture(scope="module")
def token():
    with httpx.Client(timeout=30.0) as c:
        r = c.post(f"{API}/auth/login", json={"email": SUPER_EMAIL, "password": SUPER_PASS})
        assert r.status_code == 200, r.text
        return r.json()["token"]


def _hdr(tok):
    return {"Authorization": f"Bearer {tok}"}


def _get_iuran(client, token, blok, bulan):
    """Helper: fetch full iuran list and filter client-side by blok+bulan."""
    rows = client.get(f"{API}/iuran", headers=_hdr(token)).json()
    return [r for r in rows if r.get("blok") == blok and r.get("bulan") == bulan]


def test_kas_ledger_opening_reflected(token):
    with httpx.Client(timeout=30.0) as c:
        r = c.get(f"{API}/kas?bulan=2026-07", headers=_hdr(token))
        assert r.status_code == 200
        d = r.json()
        # ledgerOpening should be exposed & saldoAwal for the first month with tx equals opening
        assert "ledgerOpening" in d
        assert d["saldoAwal"] == d["ledgerOpening"]


def test_kas_saldoAwal_agustus_carries_juli_net(token):
    with httpx.Client(timeout=30.0) as c:
        r_jul = c.get(f"{API}/kas?bulan=2026-07", headers=_hdr(token)).json()
        r_aug = c.get(f"{API}/kas?bulan=2026-08", headers=_hdr(token)).json()
        net_jul = r_jul["pemasukan"] - r_jul["pengeluaran"]
        # SaldoAwal Agustus = SaldoAwal Juli + net Juli
        assert r_aug["saldoAwal"] == r_jul["saldoAwal"] + net_jul


def test_iuran_L3_lunas_juli_to_desember_from_juli_tx(token):
    """Blok L3 paid 1.050.000 Juli s.d Desember → sync should mark Jul-Des lunas."""
    with httpx.Client(timeout=30.0) as c:
        for bulan in ["Juli 2026", "Agustus 2026", "September 2026", "Oktober 2026", "November 2026", "Desember 2026"]:
            rows = _get_iuran(c, token, "L3", bulan)
            assert len(rows) >= 1, f"L3 {bulan}: no iuran record"
            assert rows[0]["status"] == "lunas", f"L3 {bulan} should be lunas, got {rows[0]['status']}"


def test_iuran_G2_lunas_juli_and_agustus(token):
    """Blok G2 paid Juli dan Agustus → both should be lunas."""
    with httpx.Client(timeout=30.0) as c:
        for bulan in ["Juli 2026", "Agustus 2026"]:
            rows = _get_iuran(c, token, "G2", bulan)
            assert any(r["status"] == "lunas" for r in rows), f"G2 {bulan} not lunas"


def test_iuran_F8_advance_agustus_only(token):
    """Blok F8 tx date 2026-07-29 keterangan 'Bulan Agustus' → only Agustus lunas, Juli belum."""
    with httpx.Client(timeout=30.0) as c:
        jul = _get_iuran(c, token, "F8", "Juli 2026")
        agu = _get_iuran(c, token, "F8", "Agustus 2026")
        assert any(r["status"] == "belum" for r in jul), "F8 Juli should still be belum"
        assert any(r["status"] == "lunas" for r in agu), "F8 Agustus should be lunas"


def test_iuran_A5_A8_advance_agustus(token):
    """A5 & A8 tx date 2026-07-31 keterangan 'untuk Agustus' → Agustus lunas."""
    with httpx.Client(timeout=30.0) as c:
        for blk in ("A5", "A8"):
            agu = _get_iuran(c, token, blk, "Agustus 2026")
            assert any(r["status"] == "lunas" for r in agu), f"{blk} Agustus should be lunas"


def test_realtime_new_kas_tx_reflected_in_iuran(token):
    """Insert a new Kas tx marking blok X paid for future month → immediately visible via GET /iuran."""
    with httpx.Client(timeout=30.0) as c:
        # Pick a blok that is currently belum for Oktober 2026 (safer than September)
        all_rows = c.get(f"{API}/iuran", headers=_hdr(token)).json()
        belum_okt = [r for r in all_rows if r.get("bulan") == "Oktober 2026" and r.get("status") == "belum"]
        assert len(belum_okt) > 0, "No belum blok in Oktober 2026 for test"
        target = belum_okt[0]["blok"]
        target_iuran_id = belum_okt[0]["id"]
        # Insert a Kas tx dated in July (past month) but referring to Oktober
        tx = {
            "tanggal": "2026-07-15",
            "jenis": "masuk",
            "kategori": "Iuran K3",
            "jumlah": 150000,
            "keterangan": f"Titipan K3 - Blok {target} (Bulan Oktober)",
        }
        r = c.post(f"{API}/kas/transaksi", json=tx, headers=_hdr(token))
        assert r.status_code == 200, r.text
        tid = r.json()["id"]
        try:
            # Now GET /iuran should immediately report Oktober as lunas for that blok
            after = _get_iuran(c, token, target, "Oktober 2026")
            assert any(r["status"] == "lunas" for r in after), f"After Kas tx insert, {target} Okt 2026 should be lunas (realtime)"
        finally:
            # Cleanup: delete the tx we added
            c.delete(f"{API}/kas/transaksi/{tid}", headers=_hdr(token))
            # Reset iuran row we changed back to belum
            c.put(f"{API}/iuran/{target_iuran_id}", json={"status": "belum", "tanggal": "-", "metode": "-"}, headers=_hdr(token))
