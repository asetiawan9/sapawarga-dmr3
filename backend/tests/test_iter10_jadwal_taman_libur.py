"""
Iteration 10 tests: Jadwal Taman - Libur / Tambah-Hari / Lanjutkan / Rekap-Libur / Public-Summary
Uses PAK AMAK petugas_id and regenerates jadwal 17 hari from 2026-09-01 for deterministic tests.

NOTE: This test file mutates jadwal_taman for PAK AMAK. It regenerates fresh at start of the class.
After tests complete, jadwal will be re-seeded with tanggal_mulai=2026-09-01 (matches request note).
"""
import os
import pytest
import requests
from datetime import date, timedelta

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL').rstrip('/')
API = f"{BASE_URL}/api"
PAK_AMAK_ID = "820478a6-5f35-42df-8141-5d2dcd776e18"
ADMIN_EMAIL = "dm.residence24@gmail.com"
ADMIN_PASS = "#Admin@2026#"
TANGGAL_MULAI = "2026-09-01"


@pytest.fixture(scope="module")
def session():
    s = requests.Session()
    r = s.post(f"{API}/auth/login", json={"email": ADMIN_EMAIL, "password": ADMIN_PASS}, timeout=15)
    assert r.status_code == 200, f"Login failed: {r.status_code} {r.text}"
    tok = r.json().get("token")
    if tok:
        s.headers.update({"Authorization": f"Bearer {tok}"})
    return s


@pytest.fixture(scope="module", autouse=True)
def reseed(session):
    """Regenerate 17-hari jadwal for PAK AMAK starting 2026-09-01."""
    r = session.post(f"{API}/jadwal-taman/generate", json={
        "petugas_id": PAK_AMAK_ID,
        "tanggal_mulai": TANGGAL_MULAI,
        "replace_existing": True,
        "jam_default": "07:00"
    }, timeout=15)
    assert r.status_code == 200, f"Generate failed: {r.status_code} {r.text}"
    data = r.json()
    assert data["count"] == 17
    yield
    # re-seed clean state (per request note)
    session.post(f"{API}/jadwal-taman/generate", json={
        "petugas_id": PAK_AMAK_ID,
        "tanggal_mulai": TANGGAL_MULAI,
        "replace_existing": True,
        "jam_default": "07:00"
    }, timeout=15)


def _get_jadwal(session):
    r = session.get(f"{API}/jadwal-taman", params={"petugas_id": PAK_AMAK_ID}, timeout=15)
    assert r.status_code == 200
    return sorted(r.json(), key=lambda x: x["hari_ke"])


class TestLibur:
    def test_libur_mark_and_shift(self, session):
        jadwal = _get_jadwal(session)
        # Pick H2 (2026-09-02) to mark libur
        row_h2 = jadwal[1]
        tgl_h2 = row_h2["tanggal"]
        tgl_h3_before = jadwal[2]["tanggal"]

        r = session.post(f"{API}/jadwal-taman/{row_h2['id']}/libur", timeout=15)
        assert r.status_code == 200, r.text
        assert r.json()["status"] == "libur"

        # After libur, H3+ should shift +1 day; H2 tanggal unchanged (still marked libur)
        jadwal2 = _get_jadwal(session)
        assert jadwal2[1]["tanggal"] == tgl_h2
        assert jadwal2[1]["status"] == "libur"

        # H3's tanggal shifted by +1 day
        expected_h3 = (date.fromisoformat(tgl_h3_before) + timedelta(days=1)).isoformat()
        assert jadwal2[2]["tanggal"] == expected_h3

        # All tanggal must be unique
        tanggals = [r["tanggal"] for r in jadwal2]
        assert len(set(tanggals)) == len(tanggals), f"Duplicate tanggal: {tanggals}"

        # hari_ke sequence 1..17 unique
        hari_kes = [r["hari_ke"] for r in jadwal2]
        assert hari_kes == list(range(1, 18))


class TestTambahHari:
    def test_tambah_hari_insert(self, session):
        # Reset
        session.post(f"{API}/jadwal-taman/generate", json={
            "petugas_id": PAK_AMAK_ID, "tanggal_mulai": TANGGAL_MULAI,
            "replace_existing": True, "jam_default": "07:00"
        }, timeout=15)
        jadwal = _get_jadwal(session)
        row_h3 = jadwal[2]  # H3
        original_total = len(jadwal)
        original_area = row_h3["area"]

        r = session.post(f"{API}/jadwal-taman/tambah-hari", json={"after_id": row_h3["id"], "catatan": "extra"}, timeout=15)
        assert r.status_code == 200, r.text
        new_row = r.json()["jadwal"]
        assert new_row["area"] == original_area
        assert new_row["hari_ke"] == 4

        jadwal2 = _get_jadwal(session)
        assert len(jadwal2) == original_total + 1

        # hari_ke should be contiguous 1..N
        hari_kes = [r["hari_ke"] for r in jadwal2]
        assert hari_kes == list(range(1, len(jadwal2) + 1)), f"hari_ke not contiguous: {hari_kes}"

        # tanggal unique
        tanggals = [r["tanggal"] for r in jadwal2]
        assert len(set(tanggals)) == len(tanggals)


class TestLanjutkan:
    def test_lanjutkan_next_cycle(self, session):
        # Reset
        session.post(f"{API}/jadwal-taman/generate", json={
            "petugas_id": PAK_AMAK_ID, "tanggal_mulai": TANGGAL_MULAI,
            "replace_existing": True, "jam_default": "07:00"
        }, timeout=15)
        before = _get_jadwal(session)
        last_hari = before[-1]["hari_ke"]  # 17
        last_tgl = before[-1]["tanggal"]

        r = session.post(f"{API}/jadwal-taman/lanjutkan", json={"petugas_id": PAK_AMAK_ID}, timeout=15)
        assert r.status_code == 200, r.text
        data = r.json()
        assert data["count"] == 17
        assert data["mulai_hari_ke"] == last_hari + 1

        after = _get_jadwal(session)
        assert len(after) == 34
        # All new rows (hari_ke 18..34) must be is_lembur=False
        new_rows = [r for r in after if r["hari_ke"] > 17]
        assert all(not r["is_lembur"] for r in new_rows), "Expected all NORMAL in next cycle"

        # First new row = day after last_tgl
        expected_first_tgl = (date.fromisoformat(last_tgl) + timedelta(days=1)).isoformat()
        assert new_rows[0]["tanggal"] == expected_first_tgl
        assert new_rows[0]["hari_ke"] == 18

        # Rotation follows template: H18 (=(18-1)%17+1=1) -> Blok A,B,E
        assert "Blok A, B, E" in new_rows[0]["area"]


class TestRekap:
    def test_rekap_excludes_libur(self, session):
        # Reset & mark H1 as libur
        session.post(f"{API}/jadwal-taman/generate", json={
            "petugas_id": PAK_AMAK_ID, "tanggal_mulai": TANGGAL_MULAI,
            "replace_existing": True, "jam_default": "07:00"
        }, timeout=15)
        jadwal = _get_jadwal(session)
        h1 = jadwal[0]
        session.post(f"{API}/jadwal-taman/{h1['id']}/libur", timeout=15)

        r = session.get(f"{API}/jadwal-taman/rekap/{PAK_AMAK_ID}", timeout=15)
        assert r.status_code == 200, r.text
        rekap = r.json()
        assert rekap["hari_libur"] == 1
        # Normal harusnya 14 (H1-15 normal, minus 1 libur = 14)
        assert rekap["hari_normal"] == 14
        assert rekap["hari_lembur"] == 2  # H16-17 masih lembur
        # Belum ada yang selesai
        assert rekap["hari_selesai"] == 0
        assert rekap["upah_total"] == 0


class TestPublicSummary:
    def test_summary_libur_key_present(self, session):
        # Set H1 (2026-09-01) libur; not "today" but structure must exist
        r = requests.get(f"{API}/public/summary", timeout=15)
        assert r.status_code == 200
        data = r.json()
        assert "tukang_taman_today" in data
        assert "tukang_taman_libur_today" in data
        assert isinstance(data["tukang_taman_today"], list)
        assert isinstance(data["tukang_taman_libur_today"], list)

        # tukang_taman_today must not include libur entries
        for entry in data["tukang_taman_today"]:
            assert entry.get("status") != "libur"
