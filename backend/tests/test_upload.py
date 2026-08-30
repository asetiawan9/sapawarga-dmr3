"""Backend tests for POST /api/upload and GET /api/files/{path}."""
import hashlib
import io
import os
import struct
import zlib

import pytest
import requests

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', 'https://sapawarga-enhanced.preview.emergentagent.com').rstrip('/')
API = f"{BASE_URL}/api"

SUPER_ADMIN_EMAIL = 'dm.residence24@gmail.com'
SUPER_ADMIN_PASS = '#Admin@2026#'


def _make_png(width: int = 2, height: int = 2) -> bytes:
    """Build minimal valid PNG bytes without external deps."""
    sig = b'\x89PNG\r\n\x1a\n'

    def chunk(tag: bytes, data: bytes) -> bytes:
        return (
            struct.pack('>I', len(data))
            + tag
            + data
            + struct.pack('>I', zlib.crc32(tag + data) & 0xFFFFFFFF)
        )

    ihdr = struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0)
    raw = b''
    for _ in range(height):
        raw += b'\x00' + (b'\xff\x00\x00' * width)
    idat = zlib.compress(raw)
    return sig + chunk(b'IHDR', ihdr) + chunk(b'IDAT', idat) + chunk(b'IEND', b'')


@pytest.fixture(scope='module')
def auth_session():
    s = requests.Session()
    r = s.post(f'{API}/auth/login', json={'email': SUPER_ADMIN_EMAIL, 'password': SUPER_ADMIN_PASS}, timeout=30)
    if r.status_code != 200:
        pytest.skip(f'Login failed: {r.status_code} {r.text[:200]}')
    body = r.json()
    assert 'token' in body and 'user' in body
    # Cookie should be set as well
    assert any(c.name == 'dmr_access' for c in s.cookies), 'dmr_access cookie missing on login'
    return s


# --- Upload tests ---
class TestUpload:
    def test_upload_valid_png(self, auth_session):
        png = _make_png()
        files = {'file': ('test.png', io.BytesIO(png), 'image/png')}
        r = auth_session.post(f'{API}/upload', files=files, timeout=30)
        assert r.status_code == 200, r.text
        data = r.json()
        assert data['content_type'] == 'image/png'
        assert data['size'] == len(png)
        assert data['path'].startswith('warga-dmr/uploads/')
        assert data['path'].endswith('.png')
        assert data['url'] == f"/api/files/{data['path']}"
        # Persist for next test
        pytest.upload_path = data['path']
        pytest.upload_md5 = hashlib.md5(png).hexdigest()
        pytest.upload_bytes = png

    def test_download_roundtrip(self, auth_session):
        path = getattr(pytest, 'upload_path', None)
        if not path:
            pytest.skip('No uploaded path from previous test')
        r = requests.get(f'{API}/files/{path}', timeout=30)
        assert r.status_code == 200
        assert r.headers.get('content-type', '').startswith('image/png')
        got_md5 = hashlib.md5(r.content).hexdigest()
        assert got_md5 == pytest.upload_md5, 'Downloaded bytes differ from uploaded bytes'

    def test_upload_rejects_text(self, auth_session):
        files = {'file': ('notes.txt', io.BytesIO(b'hello'), 'text/plain')}
        r = auth_session.post(f'{API}/upload', files=files, timeout=30)
        assert r.status_code == 415, r.text
        assert 'Tipe file tidak didukung' in r.json().get('detail', '')

    def test_upload_rejects_oversized(self, auth_session):
        # 5MB + 1 byte
        big = b'\x00' * (5 * 1024 * 1024 + 1)
        files = {'file': ('big.png', io.BytesIO(big), 'image/png')}
        r = auth_session.post(f'{API}/upload', files=files, timeout=60)
        assert r.status_code == 413, r.text
        assert 'Ukuran file maksimal 5MB' in r.json().get('detail', '')

    def test_upload_requires_auth(self):
        png = _make_png()
        files = {'file': ('test.png', io.BytesIO(png), 'image/png')}
        r = requests.post(f'{API}/upload', files=files, timeout=30)
        assert r.status_code == 401, r.text


# --- Auth regression ---
class TestAuthRegression:
    def test_login_sets_cookie_and_token(self):
        s = requests.Session()
        r = s.post(f'{API}/auth/login', json={'email': SUPER_ADMIN_EMAIL, 'password': SUPER_ADMIN_PASS}, timeout=30)
        assert r.status_code == 200
        body = r.json()
        assert 'token' in body and 'user' in body
        assert any(c.name == 'dmr_access' for c in s.cookies)

    def test_me_accepts_cookie(self, auth_session):
        r = auth_session.get(f'{API}/auth/me', timeout=30)
        assert r.status_code == 200
        assert r.json().get('email') == SUPER_ADMIN_EMAIL

    def test_me_accepts_bearer(self):
        r = requests.post(f'{API}/auth/login', json={'email': SUPER_ADMIN_EMAIL, 'password': SUPER_ADMIN_PASS}, timeout=30)
        token = r.json()['token']
        # New session (no cookies) with Bearer only
        r2 = requests.get(f'{API}/auth/me', headers={'Authorization': f'Bearer {token}'}, timeout=30)
        assert r2.status_code == 200
        assert r2.json().get('email') == SUPER_ADMIN_EMAIL
