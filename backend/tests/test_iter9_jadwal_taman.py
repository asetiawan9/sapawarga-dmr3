"""Iteration 9 regression: Fonnte removal + Jadwal Taman feature."""
import os
import pytest
import requests
from datetime import datetime, timedelta

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', '').rstrip('/')
if not BASE_URL:
    # fallback for local pytest run — read from frontend/.env
    with open('/app/frontend/.env') as f:
        for line in f:
            if line.startswith('REACT_APP_BACKEND_URL='):
                BASE_URL = line.split('=', 1)[1].strip().rstrip('/')

SUPER_EMAIL = 'dm.residence24@gmail.com'
SUPER_PASS = '#Admin@2026#'


@pytest.fixture(scope='session')
def auth():
    s = requests.Session()
    r = s.post(f'{BASE_URL}/api/auth/login', json={'email': SUPER_EMAIL, 'password': SUPER_PASS}, timeout=10)
    assert r.status_code == 200, f'login failed: {r.status_code} {r.text}'
    token = r.json().get('token')
    s.headers.update({'Authorization': f'Bearer {token}'})
    return s


# ===== Test 1: Fonnte removal — all reminder endpoints must be 404 =====
class TestFonnteRemoval:
    @pytest.mark.parametrize('path,method', [
        ('/api/iuran/reminder/send', 'POST'),
        ('/api/iuran/reminder/bulk', 'POST'),
        ('/api/iuran/reminder/history', 'GET'),
        ('/api/iuran/reminder/device-status', 'GET'),
        ('/api/iuran/reminder/template', 'GET'),
    ])
    def test_reminder_endpoints_removed(self, auth, path, method):
        if method == 'POST':
            r = auth.post(f'{BASE_URL}{path}', json={})
        else:
            r = auth.get(f'{BASE_URL}{path}')
        assert r.status_code == 404, f'{method} {path} returned {r.status_code}, expected 404'


# ===== Test 2 & 3: Jadwal Taman generate + CRUD =====
class TestJadwalTaman:
    @pytest.fixture(scope='class')
    def tukang_taman_id(self, auth):
        r = auth.get(f'{BASE_URL}/api/petugas-layanan')
        assert r.status_code == 200
        petugas_list = r.json()
        tukang = next((p for p in petugas_list if p.get('jenis') == 'tukang_taman'), None)
        if not tukang:
            # create one
            r = auth.post(f'{BASE_URL}/api/petugas-layanan', json={
                'nama': 'TEST_PakTukang', 'jenis': 'tukang_taman', 'kontak': '08111', 'aktif': True
            })
            assert r.status_code in (200, 201), r.text
            tukang = r.json()
        return tukang['id']

    @pytest.fixture(scope='class')
    def petugas_sampah_id(self, auth):
        r = auth.get(f'{BASE_URL}/api/petugas-layanan')
        petugas_list = r.json()
        s = next((p for p in petugas_list if p.get('jenis') == 'petugas_sampah'), None)
        if not s:
            r = auth.post(f'{BASE_URL}/api/petugas-layanan', json={
                'nama': 'TEST_PakSampah', 'jenis': 'petugas_sampah', 'kontak': '08222', 'aktif': True
            })
            s = r.json()
        return s['id']

    def test_generate_creates_17_rows(self, auth, tukang_taman_id):
        start = '2026-10-01'
        r = auth.post(f'{BASE_URL}/api/jadwal-taman/generate', json={
            'petugas_id': tukang_taman_id, 'tanggal_mulai': start, 'replace_existing': True
        })
        assert r.status_code == 200, r.text
        data = r.json()
        assert data['count'] == 17
        jadwal = data['jadwal']
        # sort by hari_ke
        jadwal.sort(key=lambda x: x['hari_ke'])
        # areas
        assert 'A, B, E' in jadwal[0]['area']
        assert 'A, B, E' in jadwal[3]['area']  # H4
        assert 'C, D, F' in jadwal[4]['area']  # H5
        assert 'C, D, F' in jadwal[7]['area']  # H8
        assert 'G, H, I, J' in jadwal[8]['area']  # H9
        assert 'G, H, I, J' in jadwal[13]['area']  # H14
        assert 'K, L' in jadwal[14]['area']  # H15
        assert 'K, L' in jadwal[16]['area']  # H17
        # is_lembur H16, H17
        assert jadwal[15]['is_lembur'] is True
        assert jadwal[16]['is_lembur'] is True
        assert jadwal[14]['is_lembur'] is False  # H15 NOT lembur (per code, hari_ke > 15)
        # tanggal increments
        assert jadwal[0]['tanggal'] == '2026-10-01'
        assert jadwal[1]['tanggal'] == '2026-10-02'
        assert jadwal[16]['tanggal'] == '2026-10-17'

    def test_generate_rejects_non_tukang_taman(self, auth, petugas_sampah_id):
        r = auth.post(f'{BASE_URL}/api/jadwal-taman/generate', json={
            'petugas_id': petugas_sampah_id, 'tanggal_mulai': '2026-10-01'
        })
        assert r.status_code == 400

    def test_generate_rejects_missing_petugas(self, auth):
        r = auth.post(f'{BASE_URL}/api/jadwal-taman/generate', json={
            'petugas_id': 'nonexistent-xyz', 'tanggal_mulai': '2026-10-01'
        })
        assert r.status_code == 404

    def test_list_and_update_delete(self, auth, tukang_taman_id):
        r = auth.get(f'{BASE_URL}/api/jadwal-taman', params={'petugas_id': tukang_taman_id})
        assert r.status_code == 200
        rows = r.json()
        assert len(rows) == 17
        first = rows[0]
        # PUT
        upd = auth.put(f'{BASE_URL}/api/jadwal-taman/{first["id"]}', json={
            'status': 'selesai', 'catatan': 'TEST_note', 'jam': '07:00'
        })
        assert upd.status_code == 200, upd.text
        assert upd.json()['status'] == 'selesai'
        assert upd.json()['catatan'] == 'TEST_note'
        # DELETE single
        d = auth.delete(f'{BASE_URL}/api/jadwal-taman/{rows[-1]["id"]}')
        assert d.status_code == 200
        rows2 = auth.get(f'{BASE_URL}/api/jadwal-taman', params={'petugas_id': tukang_taman_id}).json()
        assert len(rows2) == 16

    def test_rekap(self, auth, tukang_taman_id):
        # regenerate fresh
        auth.post(f'{BASE_URL}/api/jadwal-taman/generate', json={
            'petugas_id': tukang_taman_id, 'tanggal_mulai': '2026-10-01', 'replace_existing': True
        })
        # mark first 3 as selesai (all normal)
        rows = auth.get(f'{BASE_URL}/api/jadwal-taman', params={'petugas_id': tukang_taman_id}).json()
        rows.sort(key=lambda x: x['hari_ke'])
        for i in range(3):
            auth.put(f'{BASE_URL}/api/jadwal-taman/{rows[i]["id"]}', json={'status': 'selesai'})
        # mark H16 (lembur) as selesai
        auth.put(f'{BASE_URL}/api/jadwal-taman/{rows[15]["id"]}', json={'status': 'selesai'})

        r = auth.get(f'{BASE_URL}/api/jadwal-taman/rekap/{tukang_taman_id}')
        assert r.status_code == 200
        rk = r.json()
        for k in ['upah_harian', 'total_hari', 'hari_normal', 'hari_lembur', 'hari_selesai',
                  'hari_selesai_normal', 'hari_selesai_lembur', 'upah_normal', 'upah_lembur', 'upah_total']:
            assert k in rk, f'missing {k}'
        assert rk['total_hari'] == 17
        assert rk['hari_selesai'] == 4
        assert rk['hari_selesai_normal'] == 3
        assert rk['hari_selesai_lembur'] == 1
        assert rk['upah_total'] == (rk['hari_selesai_normal'] + rk['hari_selesai_lembur']) * rk['upah_harian']

    def test_rekap_updates_when_upah_settings_changes(self, auth, tukang_taman_id):
        # get current settings
        s = auth.get(f'{BASE_URL}/api/settings').json()
        original = s.get('upahHarianTukangTaman') or 60000
        try:
            up = auth.put(f'{BASE_URL}/api/settings', json={**s, 'upahHarianTukangTaman': 75000})
            assert up.status_code == 200, up.text
            r = auth.get(f'{BASE_URL}/api/jadwal-taman/rekap/{tukang_taman_id}').json()
            assert r['upah_harian'] == 75000
        finally:
            auth.put(f'{BASE_URL}/api/settings', json={**s, 'upahHarianTukangTaman': original})

    def test_clear_petugas(self, auth, tukang_taman_id):
        r = auth.delete(f'{BASE_URL}/api/jadwal-taman/petugas/{tukang_taman_id}')
        assert r.status_code == 200
        assert r.json()['deleted'] >= 1
        rows = auth.get(f'{BASE_URL}/api/jadwal-taman', params={'petugas_id': tukang_taman_id}).json()
        assert rows == []


# ===== Test: Public summary has tukang_taman_today =====
class TestPublicSummary:
    def test_summary_has_tukang_taman_today_field(self):
        r = requests.get(f'{BASE_URL}/api/public/summary', timeout=10)
        assert r.status_code == 200
        data = r.json()
        assert 'tukang_taman_today' in data
        assert isinstance(data['tukang_taman_today'], list)
