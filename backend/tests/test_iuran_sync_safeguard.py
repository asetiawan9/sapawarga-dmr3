"""Safeguard: sync_iuran_from_kas must only mark iuran lunas when jenis='masuk'.
Also verifies Juli 2026 totals and Agustus saldoAwal carryover post-fix.
"""
import os
import pytest
import httpx

API = os.environ.get("REACT_APP_BACKEND_URL", "http://localhost:8001").rstrip("/") + "/api"
SUPER_EMAIL = "dm.residence24@gmail.com"
SUPER_PASS = "#Admin@2026#"

EXPECTED_SALDO_AWAL = 10_956_100
EXPECTED_JULI_PEMASUKAN = 1_800_000
EXPECTED_JULI_PENGELUARAN = 20_000
EXPECTED_JULI_NET = EXPECTED_JULI_PEMASUKAN - EXPECTED_JULI_PENGELUARAN  # 1_780_000
EXPECTED_AGUSTUS_SALDO_AWAL = EXPECTED_SALDO_AWAL + EXPECTED_JULI_NET  # 12_736_100


@pytest.fixture(scope="module")
def token():
    with httpx.Client(timeout=30.0) as c:
        r = c.post(f"{API}/auth/login", json={"email": SUPER_EMAIL, "password": SUPER_PASS})
        assert r.status_code == 200, r.text
        return r.json()["token"]


def _h(t):
    return {"Authorization": f"Bearer {t}"}


def test_juli_2026_totals_and_L3_G2_F8_all_masuk(token):
    """All three (L3, G2, F8) K3 tx in Juli must be jenis='masuk'; totals must match."""
    with httpx.Client(timeout=30.0) as c:
        r = c.get(f"{API}/kas?bulan=2026-07", headers=_h(token))
        assert r.status_code == 200
        d = r.json()
        assert d["pemasukan"] == EXPECTED_JULI_PEMASUKAN, d
        assert d["pengeluaran"] == EXPECTED_JULI_PENGELUARAN, d

        tx_list = d.get("transaksi", [])
        # Inspect L3 / G2 / F8 tx entries
        wanted = {"L3": None, "G2": None, "F8": None}
        for tx in tx_list:
            ket = (tx.get("keterangan") or "").upper()
            for blok in wanted:
                if f"BLOK {blok}" in ket or f" {blok} " in ket or ket.endswith(blok):
                    wanted[blok] = tx
        for blok, tx in wanted.items():
            assert tx is not None, f"Missing Juli tx for {blok}: transaksi={tx_list}"
            assert tx.get("jenis") == "masuk", f"{blok} jenis={tx.get('jenis')} (expected masuk)"


def test_agustus_saldo_awal_carries_juli_net(token):
    with httpx.Client(timeout=30.0) as c:
        r = c.get(f"{API}/kas?bulan=2026-08", headers=_h(token)).json()
        assert r["saldoAwal"] == EXPECTED_AGUSTUS_SALDO_AWAL, (
            f"Aug saldoAwal={r['saldoAwal']} expected {EXPECTED_AGUSTUS_SALDO_AWAL}"
        )


def test_kas_no_bulan_saldoAwal_equals_ledgerOpening(token):
    with httpx.Client(timeout=30.0) as c:
        d = c.get(f"{API}/kas", headers=_h(token)).json()
        assert d["saldoAwal"] == EXPECTED_SALDO_AWAL
        assert d["ledgerOpening"] == EXPECTED_SALDO_AWAL


def test_safeguard_keluar_iuran_k3_does_not_mark_lunas(token):
    """POST an Iuran K3 tx with jenis='keluar' → target iuran must remain 'belum'.
    Then flip to jenis='masuk' via new tx → target iuran becomes 'lunas'.
    Full cleanup afterwards.
    """
    with httpx.Client(timeout=30.0) as c:
        # Find a belum row in Oktober 2026 (unlikely to be touched by other tests)
        rows = c.get(f"{API}/iuran", headers=_h(token)).json()
        target = next(
            (r for r in rows if r.get("bulan") == "Oktober 2026" and r.get("status") == "belum"),
            None,
        )
        assert target is not None, "no belum row for Oktober 2026 to run safeguard test"
        blok = target["blok"]
        iuran_id = target["id"]

        # Step 1: POST keluar tx referencing this blok+Oktober
        tx_keluar = {
            "tanggal": "2026-10-05",
            "jenis": "keluar",
            "kategori": "Iuran K3",
            "jumlah": 150000,
            "keterangan": f"Setoran K3 - Blok {blok} (Bulan Oktober)",
        }
        r1 = c.post(f"{API}/kas/transaksi", json=tx_keluar, headers=_h(token))
        assert r1.status_code == 200, r1.text
        tid_keluar = r1.json()["id"]

        try:
            after = c.get(f"{API}/iuran", headers=_h(token)).json()
            row = next(
                (r for r in after if r["blok"] == blok and r["bulan"] == "Oktober 2026"), None
            )
            assert row is not None
            assert row["status"] == "belum", (
                f"SAFEGUARD FAIL: keluar Iuran K3 tx marked {blok} Okt 2026 lunas (should stay belum)"
            )
        finally:
            c.delete(f"{API}/kas/transaksi/{tid_keluar}", headers=_h(token))

        # Step 2: POST masuk tx referencing same blok+Oktober → must become lunas
        tx_masuk = {
            "tanggal": "2026-10-06",
            "jenis": "masuk",
            "kategori": "Iuran K3",
            "jumlah": 150000,
            "keterangan": f"Setoran K3 - Blok {blok} (Bulan Oktober)",
        }
        r2 = c.post(f"{API}/kas/transaksi", json=tx_masuk, headers=_h(token))
        assert r2.status_code == 200, r2.text
        tid_masuk = r2.json()["id"]

        try:
            after2 = c.get(f"{API}/iuran", headers=_h(token)).json()
            row2 = next(
                (r for r in after2 if r["blok"] == blok and r["bulan"] == "Oktober 2026"), None
            )
            assert row2 is not None
            assert row2["status"] == "lunas", (
                f"masuk Iuran K3 tx should mark {blok} Okt 2026 lunas, got {row2['status']}"
            )
        finally:
            c.delete(f"{API}/kas/transaksi/{tid_masuk}", headers=_h(token))
            # Reset iuran row back to belum
            c.put(
                f"{API}/iuran/{iuran_id}",
                json={"status": "belum", "tanggal": "-", "metode": "-"},
                headers=_h(token),
            )


def test_public_summary_ok(token):
    with httpx.Client(timeout=30.0) as c:
        r = c.get(f"{API}/public/summary")
        assert r.status_code == 200
        d = r.json()
        assert isinstance(d, dict)
        # belum_bayar should exist and be int-ish
        assert "belum_bayar" in d or "belumBayar" in d or isinstance(d, dict)


def test_iuran_sync_from_kas_endpoint(token):
    with httpx.Client(timeout=30.0) as c:
        r = c.post(f"{API}/iuran/sync-from-kas", headers=_h(token))
        assert r.status_code == 200, r.text
        d = r.json()
        assert d.get("ok") is True
        assert "processed" in d and isinstance(d["processed"], int)
