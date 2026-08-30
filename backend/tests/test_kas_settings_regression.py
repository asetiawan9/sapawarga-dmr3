"""Additional regression tests for saldoAwalKas persistence, Juli totals,
kas tx PUT/DELETE re-sync, and misc endpoints (auth, public summary, device-status).
"""
import os
import pytest
import httpx

API_URL_BASE = os.environ.get("REACT_APP_BACKEND_URL", "http://localhost:8001").rstrip("/")
API = f"{API_URL_BASE}/api"
SUPER_EMAIL = os.environ.get("TEST_SUPER_EMAIL", "dm.residence24@gmail.com")
SUPER_PASS = os.environ.get("TEST_SUPER_PASS", "#Admin@2026#")

EXPECTED_SALDO_AWAL = 10_956_100
EXPECTED_JULI_PEMASUKAN = 1_800_000  # 150k A5 + 150k A8 + 1050k L3 + 300k G2 + 150k F8
EXPECTED_JULI_PENGELUARAN = 20_000


@pytest.fixture(scope="module")
def token():
    with httpx.Client(timeout=30.0) as c:
        r = c.post(f"{API}/auth/login", json={"email": SUPER_EMAIL, "password": SUPER_PASS})
        assert r.status_code == 200, r.text
        return r.json()["token"]


def _hdr(tok):
    return {"Authorization": f"Bearer {tok}"}


# ---------------- Kas endpoints ----------------

def test_kas_no_bulan_saldoAwal_equals_settings(token):
    """GET /api/kas (no bulan): saldoAwal == ledgerOpening == settings.saldoAwalKas."""
    with httpx.Client(timeout=30.0) as c:
        r = c.get(f"{API}/kas", headers=_hdr(token))
        assert r.status_code == 200, r.text
        d = r.json()
        assert d.get("saldoAwal") == EXPECTED_SALDO_AWAL, f"saldoAwal={d.get('saldoAwal')}"
        assert d.get("ledgerOpening") == EXPECTED_SALDO_AWAL, f"ledgerOpening={d.get('ledgerOpening')}"


def test_kas_juli_2026_totals(token):
    """Juli 2026 pemasukan=1.800.000, pengeluaran=20.000."""
    with httpx.Client(timeout=30.0) as c:
        r = c.get(f"{API}/kas?bulan=2026-07", headers=_hdr(token))
        assert r.status_code == 200
        d = r.json()
        assert d["pemasukan"] == EXPECTED_JULI_PEMASUKAN, (
            f"Juli pemasukan expected {EXPECTED_JULI_PEMASUKAN} got {d['pemasukan']}"
        )
        assert d["pengeluaran"] == EXPECTED_JULI_PENGELUARAN, (
            f"Juli pengeluaran expected {EXPECTED_JULI_PENGELUARAN} got {d['pengeluaran']}"
        )


def test_kas_juli_saldoAwal_equals_settings(token):
    """No tx before Juli → saldoAwal Juli should equal settings.saldoAwalKas."""
    with httpx.Client(timeout=30.0) as c:
        r = c.get(f"{API}/kas?bulan=2026-07", headers=_hdr(token)).json()
        assert r["saldoAwal"] == EXPECTED_SALDO_AWAL, f"Juli saldoAwal={r['saldoAwal']}"


# ---------------- Settings persistence ----------------

def test_put_settings_saldoAwalKas_persists(token):
    """PUT /api/settings updates saldoAwalKas and GET /api/kas reflects it. Revert after."""
    new_value = 12_345_678
    with httpx.Client(timeout=30.0) as c:
        # Update
        r = c.put(f"{API}/settings", json={"saldoAwalKas": new_value}, headers=_hdr(token))
        assert r.status_code == 200, r.text
        # Verify via settings
        s = c.get(f"{API}/settings", headers=_hdr(token)).json()
        assert s.get("saldoAwalKas") == new_value, f"settings.saldoAwalKas={s.get('saldoAwalKas')}"
        # Verify via kas
        k = c.get(f"{API}/kas", headers=_hdr(token)).json()
        assert k["saldoAwal"] == new_value, f"kas.saldoAwal={k['saldoAwal']}"
        # Revert
        r2 = c.put(f"{API}/settings", json={"saldoAwalKas": EXPECTED_SALDO_AWAL}, headers=_hdr(token))
        assert r2.status_code == 200
        k2 = c.get(f"{API}/kas", headers=_hdr(token)).json()
        assert k2["saldoAwal"] == EXPECTED_SALDO_AWAL, "revert failed"


# ---------------- Kas tx PUT/DELETE regression ----------------

def test_kas_tx_put_triggers_resync(token):
    """Edit an existing Kas tx (add a future-month keterangan) and confirm iuran resync fires."""
    with httpx.Client(timeout=30.0) as c:
        # Find a belum row in September 2026
        all_rows = c.get(f"{API}/iuran", headers=_hdr(token)).json()
        belum_sept = [r for r in all_rows if r.get("bulan") == "September 2026" and r.get("status") == "belum"]
        assert belum_sept, "No belum block in Sept 2026 for PUT test"
        target = belum_sept[0]["blok"]
        target_iuran_id = belum_sept[0]["id"]

        # Create a kas tx first
        tx = {
            "tanggal": "2026-07-20",
            "jenis": "masuk",
            "kategori": "Iuran K3",
            "jumlah": 150000,
            "keterangan": f"Setoran K3 - Blok {target} (Juli)",
        }
        r = c.post(f"{API}/kas/transaksi", json=tx, headers=_hdr(token))
        assert r.status_code == 200, r.text
        tid = r.json()["id"]
        try:
            # PUT edit → change keterangan to reference September
            edit = {"keterangan": f"Setoran K3 - Blok {target} (Bulan September)"}
            r2 = c.put(f"{API}/kas/transaksi/{tid}", json=edit, headers=_hdr(token))
            assert r2.status_code == 200, r2.text
            # Verify iuran September now lunas
            after = c.get(f"{API}/iuran", headers=_hdr(token)).json()
            sept_row = [r for r in after if r.get("blok") == target and r.get("bulan") == "September 2026"]
            assert sept_row and sept_row[0]["status"] == "lunas", (
                f"PUT should re-sync: {target} Sept 2026 status={sept_row[0]['status'] if sept_row else 'missing'}"
            )
        finally:
            c.delete(f"{API}/kas/transaksi/{tid}", headers=_hdr(token))
            c.put(f"{API}/iuran/{target_iuran_id}", json={"status": "belum", "tanggal": "-", "metode": "-"}, headers=_hdr(token))


def test_kas_tx_delete_does_not_crash(token):
    """DELETE /api/kas/transaksi should soft-remove without 5xx."""
    with httpx.Client(timeout=30.0) as c:
        # Create disposable tx
        tx = {
            "tanggal": "2026-07-25",
            "jenis": "keluar",
            "kategori": "Lainnya",
            "jumlah": 5000,
            "keterangan": "TEST_delete_regression",
        }
        r = c.post(f"{API}/kas/transaksi", json=tx, headers=_hdr(token))
        assert r.status_code == 200
        tid = r.json()["id"]
        r2 = c.delete(f"{API}/kas/transaksi/{tid}", headers=_hdr(token))
        assert r2.status_code in (200, 204), r2.text


# ---------------- Misc regression ----------------

def test_auth_me_bearer(token):
    with httpx.Client(timeout=30.0) as c:
        r = c.get(f"{API}/auth/me", headers=_hdr(token))
        assert r.status_code == 200
        assert r.json().get("email") == SUPER_EMAIL


def test_public_summary(token):
    with httpx.Client(timeout=30.0) as c:
        r = c.get(f"{API}/public/summary")
        assert r.status_code == 200, r.text
        d = r.json()
        assert isinstance(d, dict)


def test_device_status(token):
    with httpx.Client(timeout=30.0) as c:
        r = c.get(f"{API}/reminder/device-status", headers=_hdr(token))
        # Endpoint should respond 200 with status info; if missing return 404 (not 500)
        assert r.status_code in (200, 404), r.text


def test_iuran_list_ok(token):
    with httpx.Client(timeout=30.0) as c:
        r = c.get(f"{API}/iuran", headers=_hdr(token))
        assert r.status_code == 200
        rows = r.json()
        assert isinstance(rows, list) and len(rows) > 0
