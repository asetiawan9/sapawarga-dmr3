"""Iteration 6 regression: Import/Export feature backend regression.

Covers:
- POST /api/iuran/sync-from-kas → {ok:true, processed:N}
- Advance-range sync: L3 Juli–Desember lunas; F7, K1, I1 Juli+Agustus; F4 Juli+Aug+Sep; L1 Juli–Des
- Sync gap audit: EVERY Iuran K3 kas tx where keterangan mentions 'Juli' must produce lunas Juli 2026 for that blok
- Kas Juli totals regression (1.800.000 / 20.000 / 10.956.100)
- /api/warga-info full CRUD (used by Import Excel)
- /api/iuran GET list + PUT status update
- /api/kas/transaksi POST triggers auto-sync for future month
"""
import os
import re
import pytest
import httpx

API_BASE = os.environ.get("REACT_APP_BACKEND_URL", "http://localhost:8001").rstrip("/")
API = f"{API_BASE}/api"
SUPER_EMAIL = os.environ.get("TEST_SUPER_EMAIL", "dm.residence24@gmail.com")
SUPER_PASS = os.environ.get("TEST_SUPER_PASS", "#Admin@2026#")


@pytest.fixture(scope="module")
def token():
    with httpx.Client(timeout=30.0) as c:
        r = c.post(f"{API}/auth/login", json={"email": SUPER_EMAIL, "password": SUPER_PASS})
        assert r.status_code == 200, r.text
        return r.json()["token"]


@pytest.fixture(scope="module")
def hdr(token):
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture(scope="module")
def client():
    with httpx.Client(timeout=30.0) as c:
        yield c


def _iuran_map(client, hdr):
    rows = client.get(f"{API}/iuran", headers=hdr).json()
    m = {}
    for r in rows:
        key = (r.get("blok"), r.get("bulan"))
        m.setdefault(key, []).append(r)
    return m


# ---------- sync endpoint ----------
class TestSyncEndpoint:
    def test_sync_returns_ok_and_processed_count(self, client, hdr):
        r = client.post(f"{API}/iuran/sync-from-kas", headers=hdr)
        assert r.status_code == 200, r.text
        data = r.json()
        assert data.get("ok") is True
        assert isinstance(data.get("processed"), int)
        assert data["processed"] >= 1  # Any non-zero tx count acceptable; expected ~73
        print(f"[sync] processed={data['processed']}")


# ---------- advance-range coverage ----------
class TestAdvanceRangeCoverage:
    """User specified: L3 Juli–Des, F7/K1/I1 Juli+Aug, F4 Juli+Aug+Sep, L1 Juli–Des."""

    @pytest.mark.parametrize("blok,bulans", [
        ("L3", ["Juli 2026", "Agustus 2026", "September 2026", "Oktober 2026", "November 2026", "Desember 2026"]),
        ("F7", ["Juli 2026", "Agustus 2026"]),
        ("K1", ["Juli 2026", "Agustus 2026"]),
        ("I1", ["Juli 2026", "Agustus 2026"]),
        ("F4", ["Juli 2026", "Agustus 2026", "September 2026"]),
        ("L1", ["Juli 2026", "Agustus 2026", "September 2026", "Oktober 2026", "November 2026", "Desember 2026"]),
    ])
    def test_blok_lunas_across_months(self, client, hdr, blok, bulans):
        rows = client.get(f"{API}/iuran", headers=hdr).json()
        for bulan in bulans:
            matched = [r for r in rows if r.get("blok") == blok and r.get("bulan") == bulan]
            assert matched, f"{blok} {bulan}: no iuran record found"
            assert any(r["status"] == "lunas" for r in matched), \
                f"{blok} {bulan} expected lunas, got {[r['status'] for r in matched]}"


# ---------- SYNC GAP AUDIT (key question in review request) ----------
class TestSyncGapAudit:
    """Find any Kas tx whose keterangan mentions 'Juli' but the blok is NOT lunas Juli 2026."""

    def test_no_gap_juli_lunas_matches_kas_keterangan(self, client, hdr):
        # 1. Pull all Kas tx (across months) and pick Iuran K3 masuk with 'juli' in keterangan
        kas = client.get(f"{API}/kas", headers=hdr).json()
        tx_list = kas.get("transaksi", []) or []
        # transaksi in the summary view might be current month only; also fetch each month
        all_tx = []
        for month in ["2026-07", "2026-08", "2026-09", "2026-10", "2026-11", "2026-12"]:
            r = client.get(f"{API}/kas?bulan={month}", headers=hdr).json()
            all_tx.extend(r.get("transaksi", []) or [])

        # Filter: Iuran K3 masuk mentioning 'Juli' (case-insensitive) in keterangan
        juli_txs = [t for t in all_tx
                    if t.get("kategori") == "Iuran K3"
                    and t.get("jenis") == "masuk"
                    and re.search(r"juli", (t.get("keterangan") or ""), re.IGNORECASE)]
        assert len(juli_txs) > 0, "No Iuran K3 tx mentioning 'Juli' found — data missing"
        print(f"[gap-audit] Found {len(juli_txs)} Iuran K3 tx mentioning 'Juli'")

        # 2. Extract blok names from keterangan. Pattern: "Blok X99" or "Blok X99,X98" etc.
        # Match any token like a letter+digit(s) that looks like a blok code (e.g., L3, F7, A11)
        blok_pattern = re.compile(r"\bBlok\s+([A-Za-z][0-9]{1,2}(?:\s*[,+&/]\s*[A-Za-z]?[0-9]{1,2})*)", re.IGNORECASE)
        blok_names = set()
        for t in juli_txs:
            ket = t.get("keterangan") or ""
            for m in blok_pattern.finditer(ket):
                # split on separators
                for tok in re.split(r"[,+&/]\s*", m.group(1)):
                    tok = tok.strip().upper()
                    # tolerate case where separator strips the letter (e.g., "F1,2" → keep as is if no letter, warn)
                    if re.match(r"^[A-Z][0-9]{1,2}$", tok):
                        blok_names.add(tok)

        assert blok_names, "Could not parse any blok from 'Juli' Kas keterangan — parse pattern outdated"
        print(f"[gap-audit] Parsed {len(blok_names)} unique blok mentioned with Juli: {sorted(blok_names)}")

        # 3. For each blok, verify iuran Juli 2026 status='lunas'
        iuran_rows = client.get(f"{API}/iuran", headers=hdr).json()
        by_key = {}
        for r in iuran_rows:
            by_key.setdefault((r.get("blok"), r.get("bulan")), []).append(r)

        gaps = []
        for blok in sorted(blok_names):
            rows = by_key.get((blok, "Juli 2026"), [])
            if not rows:
                gaps.append(f"{blok}: NO Juli 2026 iuran row exists")
                continue
            if not any(r["status"] == "lunas" for r in rows):
                gaps.append(f"{blok}: Juli 2026 status={[r['status'] for r in rows]}")

        if gaps:
            pytest.fail(f"GAP FOUND — sync did NOT mark these blok lunas for Juli 2026:\n  " + "\n  ".join(gaps))
        else:
            print(f"[gap-audit] PASS — all {len(blok_names)} blok correctly marked lunas Juli 2026")


# ---------- Kas Juli totals regression ----------
class TestKasJuliTotals:
    def test_kas_juli_2026_totals(self, client, hdr):
        r = client.get(f"{API}/kas?bulan=2026-07", headers=hdr)
        assert r.status_code == 200
        d = r.json()
        assert d["pemasukan"] == 1_800_000, f"pemasukan expected 1.800.000, got {d['pemasukan']}"
        assert d["pengeluaran"] == 20_000, f"pengeluaran expected 20.000, got {d['pengeluaran']}"
        assert d["saldoAwal"] == 10_956_100, f"saldoAwal expected 10.956.100, got {d['saldoAwal']}"


# ---------- warga-info CRUD (import excel) ----------
class TestWargaInfoCRUD:
    def test_upsert_get_put_delete_flow(self, client, hdr):
        # POST upsert
        payload = {"blok": "TESTX99", "nama": "Test User", "phone": "0812"}
        r = client.post(f"{API}/warga-info", json=payload, headers=hdr)
        assert r.status_code == 200, r.text
        created = r.json()
        assert created["blok"] == "TESTX99"
        assert created["nama"] == "Test User"
        wid = created.get("id")
        assert wid, "id missing on created warga-info"

        # GET list contains it
        rows = client.get(f"{API}/warga-info", headers=hdr).json()
        assert any(w.get("blok") == "TESTX99" for w in rows), "TESTX99 not in list"

        # PUT patch
        r = client.put(f"{API}/warga-info/{wid}", json={"phone": "0899999"}, headers=hdr)
        assert r.status_code == 200
        assert r.json().get("phone") == "0899999"

        # POST again with same blok → upsert (should update, not duplicate)
        r = client.post(f"{API}/warga-info", json={"blok": "TESTX99", "nama": "Renamed"}, headers=hdr)
        assert r.status_code == 200
        rows2 = client.get(f"{API}/warga-info", headers=hdr).json()
        matches = [w for w in rows2 if w.get("blok") == "TESTX99"]
        assert len(matches) == 1, f"Upsert duplicated: {len(matches)} rows for TESTX99"

        # DELETE cleanup (use the id after upsert—may be same or new)
        target_id = matches[0].get("id")
        r = client.delete(f"{API}/warga-info/{target_id}", headers=hdr)
        assert r.status_code == 200
        assert r.json().get("ok") is True

        # Verify gone
        rows3 = client.get(f"{API}/warga-info", headers=hdr).json()
        assert not any(w.get("blok") == "TESTX99" for w in rows3), "TESTX99 not deleted"


# ---------- iuran PUT regression ----------
class TestIuranPUT:
    def test_iuran_put_updates_status(self, client, hdr):
        # Find a belum row (avoid mutating already-lunas). Prefer Nov/Dec.
        rows = client.get(f"{API}/iuran", headers=hdr).json()
        assert isinstance(rows, list) and len(rows) > 0
        candidates = [r for r in rows if r.get("bulan") == "November 2026" and r.get("status") == "belum"]
        if not candidates:
            candidates = [r for r in rows if r.get("status") == "belum"]
        assert candidates, "No belum iuran row available for PUT test"
        row = candidates[0]
        orig_id = row["id"]
        orig_status = row["status"]
        orig_tanggal = row.get("tanggal", "-")
        orig_metode = row.get("metode", "-")

        try:
            r = client.put(
                f"{API}/iuran/{orig_id}",
                json={"status": "lunas", "tanggal": "2026-07-15", "metode": "Transfer"},
                headers=hdr,
            )
            assert r.status_code == 200, r.text
            body = r.json()
            # Response may echo updated doc or {"ok": True}
            after = client.get(f"{API}/iuran", headers=hdr).json()
            updated = [x for x in after if x["id"] == orig_id][0]
            assert updated["status"] == "lunas"
            assert updated.get("tanggal") == "2026-07-15"
            assert updated.get("metode") == "Transfer"
        finally:
            client.put(
                f"{API}/iuran/{orig_id}",
                json={"status": orig_status, "tanggal": orig_tanggal, "metode": orig_metode},
                headers=hdr,
            )


# ---------- kas/transaksi POST triggers sync ----------
class TestKasTxTriggersSync:
    def test_new_kas_tx_marks_future_month_lunas(self, client, hdr):
        """Create Kas tx for blok NEWTEST bulan November → verify iuran lunas."""
        # Ensure there's an iuran row for NEWTEST-November first. If not, this test observes
        # only that no exception is raised (sync will create it if implementation upserts).
        # Pick a real existing belum blok in November 2026 instead of NEWTEST for reliability.
        rows = client.get(f"{API}/iuran", headers=hdr).json()
        belum_nov = [r for r in rows if r.get("bulan") == "November 2026" and r.get("status") == "belum"]
        assert belum_nov, "No belum November 2026 blok for test"
        target_blok = belum_nov[0]["blok"]
        target_id = belum_nov[0]["id"]

        tx = {
            "tanggal": "2026-07-20",
            "jenis": "masuk",
            "kategori": "Iuran K3",
            "jumlah": 150000,
            "keterangan": f"Titipan K3 - Blok {target_blok} (Bulan November)",
        }
        r = client.post(f"{API}/kas/transaksi", json=tx, headers=hdr)
        assert r.status_code == 200, r.text
        tid = r.json()["id"]
        try:
            after = client.get(f"{API}/iuran", headers=hdr).json()
            match = [x for x in after if x.get("blok") == target_blok and x.get("bulan") == "November 2026"]
            assert match and any(m["status"] == "lunas" for m in match), \
                f"After Kas tx, {target_blok} November 2026 should be lunas — got {[m['status'] for m in match]}"
        finally:
            client.delete(f"{API}/kas/transaksi/{tid}", headers=hdr)
            client.put(f"{API}/iuran/{target_id}",
                       json={"status": "belum", "tanggal": "-", "metode": "-"},
                       headers=hdr)
