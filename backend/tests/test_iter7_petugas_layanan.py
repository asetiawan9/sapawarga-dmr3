"""Iteration 7: Pengumuman edit + Petugas Layanan (CRUD & absensi) + public summary."""
import os
import pytest
import requests

def _load_frontend_env():
    try:
        with open('/app/frontend/.env') as f:
            for line in f:
                if line.startswith('REACT_APP_BACKEND_URL='):
                    return line.split('=', 1)[1].strip()
    except Exception:
        return None

BASE_URL = (os.environ.get('REACT_APP_BACKEND_URL') or _load_frontend_env() or '').rstrip('/')
assert BASE_URL, "REACT_APP_BACKEND_URL not set"
API = f"{BASE_URL}/api"

SUPER_ADMIN = {"email": "dm.residence24@gmail.com", "password": "#Admin@2026#"}


@pytest.fixture(scope="module")
def auth_headers():
    s = requests.Session()
    r = s.post(f"{API}/auth/login", json=SUPER_ADMIN, timeout=30)
    assert r.status_code == 200, f"login failed: {r.status_code} {r.text}"
    tok = r.json().get("token")
    assert tok
    return {"Authorization": f"Bearer {tok}"}


# ---------- Pengumuman edit ----------
class TestPengumumanEdit:
    def test_create_update_delete(self, auth_headers):
        payload = {"title": "TEST_Pengumuman", "body": "isi tes", "category": "Info", "tanggal": "2026-01-15"}
        r = requests.post(f"{API}/pengumuman", json=payload, headers=auth_headers)
        assert r.status_code == 200, r.text
        pid = r.json()["id"]

        # update
        r2 = requests.put(f"{API}/pengumuman/{pid}", json={"title": "TEST_Updated Title", "pinned": True}, headers=auth_headers)
        assert r2.status_code == 200, r2.text
        d = r2.json()
        assert d["title"] == "TEST_Updated Title"
        assert d["pinned"] is True
        assert d["body"] == "isi tes"  # unchanged

        # verify GET
        r3 = requests.get(f"{API}/pengumuman")
        assert r3.status_code == 200
        found = [x for x in r3.json() if x["id"] == pid]
        assert found and found[0]["title"] == "TEST_Updated Title"

        # delete
        r4 = requests.delete(f"{API}/pengumuman/{pid}", headers=auth_headers)
        assert r4.status_code == 200

    def test_update_not_found(self, auth_headers):
        r = requests.put(f"{API}/pengumuman/nonexistent-id", json={"title": "x"}, headers=auth_headers)
        assert r.status_code == 404


# ---------- Petugas Layanan CRUD ----------
class TestPetugasLayanan:
    created_ids = []

    def test_crud_flow(self, auth_headers):
        payload = {"nama": "TEST_Pak Budi", "jenis": "tukang_taman", "kontak": "0812345", "jadwal": "Senin & Kamis"}
        r = requests.post(f"{API}/petugas-layanan", json=payload, headers=auth_headers)
        assert r.status_code == 200, r.text
        pid = r.json()["id"]
        TestPetugasLayanan.created_ids.append(pid)
        assert r.json()["nama"] == "TEST_Pak Budi"
        assert r.json()["jenis"] == "tukang_taman"

        # GET all
        r2 = requests.get(f"{API}/petugas-layanan")
        assert r2.status_code == 200
        assert any(p["id"] == pid for p in r2.json())

        # GET filter by jenis
        r3 = requests.get(f"{API}/petugas-layanan?jenis=tukang_taman")
        assert r3.status_code == 200
        assert any(p["id"] == pid for p in r3.json())

        r4 = requests.get(f"{API}/petugas-layanan?jenis=petugas_sampah")
        assert r4.status_code == 200
        assert not any(p["id"] == pid for p in r4.json())

        # PUT
        r5 = requests.put(f"{API}/petugas-layanan/{pid}", json={"jadwal": "Rabu & Sabtu"}, headers=auth_headers)
        assert r5.status_code == 200
        assert r5.json()["jadwal"] == "Rabu & Sabtu"

        # DELETE
        r6 = requests.delete(f"{API}/petugas-layanan/{pid}", headers=auth_headers)
        assert r6.status_code == 200
        TestPetugasLayanan.created_ids.remove(pid)

    def test_jenis_validation(self, auth_headers):
        r = requests.post(f"{API}/petugas-layanan", json={"nama": "X", "jenis": "invalid_type"}, headers=auth_headers)
        assert r.status_code == 422

    def test_auth_required(self):
        for method, url in [
            ("post", f"{API}/petugas-layanan"),
            ("put", f"{API}/petugas-layanan/x"),
            ("delete", f"{API}/petugas-layanan/x"),
        ]:
            r = getattr(requests, method)(url, json={"nama": "x", "jenis": "tukang_taman"})
            assert r.status_code in (401, 403), f"{method} {url} -> {r.status_code}"


# ---------- Absensi Layanan ----------
class TestAbsensiLayanan:
    def test_absensi_flow_and_cascade(self, auth_headers):
        # Create petugas
        rp = requests.post(f"{API}/petugas-layanan",
                           json={"nama": "TEST_Absen1", "jenis": "tukang_taman", "foto": "/api/files/profil.jpg"},
                           headers=auth_headers)
        assert rp.status_code == 200
        pid = rp.json()["id"]

        # Create absensi
        ap = {"petugas_id": pid, "tanggal": "2026-02-20", "jam": "08:00",
              "status": "hadir", "foto": ["/api/files/x.jpg"], "catatan": "Bersih2 taman"}
        ra = requests.post(f"{API}/absensi-layanan", json=ap, headers=auth_headers)
        assert ra.status_code == 200, ra.text
        aid = ra.json()["id"]

        # GET list contains attached petugas_nama+jenis+foto
        rl = requests.get(f"{API}/absensi-layanan")
        assert rl.status_code == 200
        rows = [x for x in rl.json() if x["id"] == aid]
        assert rows, "absensi missing"
        row = rows[0]
        assert row["petugas_nama"] == "TEST_Absen1"
        assert row["petugas_jenis"] == "tukang_taman"
        assert row["petugas_foto"] == "/api/files/profil.jpg"

        # Filter by jenis
        rf = requests.get(f"{API}/absensi-layanan?jenis=tukang_taman")
        assert rf.status_code == 200
        assert any(x["id"] == aid for x in rf.json())

        rf2 = requests.get(f"{API}/absensi-layanan?jenis=petugas_sampah")
        assert rf2.status_code == 200
        assert not any(x["id"] == aid for x in rf2.json())

        # Delete absensi
        rd = requests.delete(f"{API}/absensi-layanan/{aid}", headers=auth_headers)
        assert rd.status_code == 200

        # Verify gone
        rl2 = requests.get(f"{API}/absensi-layanan")
        assert not any(x["id"] == aid for x in rl2.json())

        # Test cascade: create absensi again, delete petugas → absensi gone
        ra2 = requests.post(f"{API}/absensi-layanan", json=ap, headers=auth_headers)
        aid2 = ra2.json()["id"]
        requests.delete(f"{API}/petugas-layanan/{pid}", headers=auth_headers)
        rl3 = requests.get(f"{API}/absensi-layanan")
        assert not any(x["id"] == aid2 for x in rl3.json()), "cascade delete failed"

    def test_invalid_petugas_id(self, auth_headers):
        r = requests.post(f"{API}/absensi-layanan",
                          json={"petugas_id": "nonexistent", "tanggal": "2026-02-20"},
                          headers=auth_headers)
        assert r.status_code == 404
        assert "tidak ditemukan" in r.text.lower()

    def test_status_validation(self, auth_headers):
        # Need a real petugas to bypass 404
        rp = requests.post(f"{API}/petugas-layanan",
                           json={"nama": "TEST_S", "jenis": "tukang_taman"}, headers=auth_headers)
        pid = rp.json()["id"]
        try:
            r = requests.post(f"{API}/absensi-layanan",
                              json={"petugas_id": pid, "tanggal": "2026-02-20", "status": "invalid"},
                              headers=auth_headers)
            assert r.status_code == 422
        finally:
            requests.delete(f"{API}/petugas-layanan/{pid}", headers=auth_headers)

    def test_absensi_auth_required(self):
        r = requests.post(f"{API}/absensi-layanan", json={"petugas_id": "x", "tanggal": "2026-01-01"})
        assert r.status_code in (401, 403)
        r2 = requests.delete(f"{API}/absensi-layanan/x")
        assert r2.status_code in (401, 403)


# ---------- Public summary ----------
class TestPublicSummary:
    def test_summary_contains_petugas_layanan_recent(self, auth_headers):
        # Seed 4 hadir absensi with descending tanggal; expect 3 newest
        rp = requests.post(f"{API}/petugas-layanan",
                           json={"nama": "TEST_Summary", "jenis": "petugas_sampah", "foto": "/api/files/prof.jpg"},
                           headers=auth_headers)
        pid = rp.json()["id"]
        try:
            aids = []
            for tgl in ["2026-03-01", "2026-03-02", "2026-03-03", "2026-03-04"]:
                r = requests.post(f"{API}/absensi-layanan",
                                  json={"petugas_id": pid, "tanggal": tgl, "jam": "07:00",
                                        "status": "hadir", "foto": [f"/api/files/{tgl}.jpg"],
                                        "catatan": f"note {tgl}"},
                                  headers=auth_headers)
                assert r.status_code == 200
                aids.append(r.json()["id"])

            # No auth for public summary
            rs = requests.get(f"{API}/public/summary")
            assert rs.status_code == 200
            data = rs.json()
            assert "petugas_layanan_recent" in data
            recent = data["petugas_layanan_recent"]
            assert isinstance(recent, list)
            assert len(recent) == 3, f"expected 3, got {len(recent)}"
            # Order newest first — check descending
            tgls = [r["tanggal"] for r in recent]
            assert tgls == sorted(tgls, reverse=True)
            # Fields
            r0 = recent[0]
            for f in ("nama", "jenis", "foto_profil", "foto_bertugas", "tanggal", "jam", "catatan"):
                assert f in r0, f"missing field: {f}"
        finally:
            requests.delete(f"{API}/petugas-layanan/{pid}", headers=auth_headers)


# ---------- Regression sanity ----------
class TestRegression:
    def test_public_summary_no_auth(self):
        r = requests.get(f"{API}/public/summary")
        assert r.status_code == 200

    def test_auth_me(self, auth_headers):
        r = requests.get(f"{API}/auth/me", headers=auth_headers)
        assert r.status_code == 200

    def test_iuran_list(self, auth_headers):
        r = requests.get(f"{API}/iuran", headers=auth_headers)
        assert r.status_code == 200

    def test_kas_list(self, auth_headers):
        r = requests.get(f"{API}/kas", headers=auth_headers)
        assert r.status_code == 200

    def test_pengumuman_list(self):
        r = requests.get(f"{API}/pengumuman")
        assert r.status_code == 200
