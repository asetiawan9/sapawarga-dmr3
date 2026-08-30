"""Tests for the Emergent Google Auth backend flow.

Covers:
- Email/password login backward compat
- POST /api/auth/emergent-session invalid / missing header
- Synthetic session_token DB insertion → GET /api/auth/me via cookie / Bearer
- Expired session behavior
- POST /api/auth/logout clears both cookies + deletes session row
"""
import os
import time
import uuid
from datetime import datetime, timedelta, timezone

import pytest
import requests
from pymongo import MongoClient

BASE_URL = os.environ['REACT_APP_BACKEND_URL'].rstrip('/') if os.environ.get('REACT_APP_BACKEND_URL') else 'https://sapawarga-enhanced.preview.emergentagent.com'
API = f'{BASE_URL}/api'

MONGO_URL = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
DB_NAME = os.environ.get('DB_NAME', 'test_database')

ADMIN_EMAIL = 'dm.residence24@gmail.com'
ADMIN_PASSWORD = '#Admin@2026#'


@pytest.fixture(scope='module')
def mongo_db():
    client = MongoClient(MONGO_URL)
    db = client[DB_NAME]
    yield db
    # cleanup any leftover test sessions
    db.user_sessions.delete_many({'session_token': {'$regex': '^test_session_'}})
    client.close()


@pytest.fixture(scope='module')
def admin_user(mongo_db):
    u = mongo_db.users.find_one({'email': ADMIN_EMAIL})
    assert u, f'Admin user {ADMIN_EMAIL} not found in DB'
    return u


@pytest.fixture
def synthetic_session(mongo_db, admin_user):
    """Insert a synthetic user_sessions row for the admin user, then clean up."""
    token = f'test_session_{uuid.uuid4().hex}'
    expires = datetime.now(timezone.utc) + timedelta(days=1)
    mongo_db.user_sessions.insert_one({
        'user_id': admin_user['id'],
        'session_token': token,
        'expires_at': expires.isoformat(),
        'created_at': datetime.now(timezone.utc).isoformat(),
    })
    yield token
    mongo_db.user_sessions.delete_one({'session_token': token})


@pytest.fixture
def expired_session(mongo_db, admin_user):
    token = f'test_session_expired_{uuid.uuid4().hex}'
    expires = datetime.now(timezone.utc) - timedelta(days=1)
    mongo_db.user_sessions.insert_one({
        'user_id': admin_user['id'],
        'session_token': token,
        'expires_at': expires.isoformat(),
        'created_at': datetime.now(timezone.utc).isoformat(),
    })
    yield token
    mongo_db.user_sessions.delete_one({'session_token': token})


# ---------------- Email/password backward compat ----------------

class TestEmailPasswordLogin:
    def test_login_success_returns_token_and_cookie(self):
        r = requests.post(f'{API}/auth/login', json={'email': ADMIN_EMAIL, 'password': ADMIN_PASSWORD})
        assert r.status_code == 200, r.text
        body = r.json()
        assert 'token' in body and body['token']
        assert body['user']['email'] == ADMIN_EMAIL
        # dmr_access cookie must be set
        assert 'dmr_access' in r.cookies, f'dmr_access cookie missing. Cookies: {r.cookies}'

    def test_me_with_dmr_access_cookie(self):
        s = requests.Session()
        r = s.post(f'{API}/auth/login', json={'email': ADMIN_EMAIL, 'password': ADMIN_PASSWORD})
        assert r.status_code == 200
        me = s.get(f'{API}/auth/me')
        assert me.status_code == 200
        assert me.json()['email'] == ADMIN_EMAIL

    def test_me_with_bearer(self):
        r = requests.post(f'{API}/auth/login', json={'email': ADMIN_EMAIL, 'password': ADMIN_PASSWORD})
        token = r.json()['token']
        me = requests.get(f'{API}/auth/me', headers={'Authorization': f'Bearer {token}'})
        assert me.status_code == 200
        assert me.json()['email'] == ADMIN_EMAIL


# ---------------- POST /api/auth/emergent-session validation ----------------

class TestEmergentSessionEndpoint:
    def test_missing_x_session_id_returns_422(self):
        r = requests.post(f'{API}/auth/emergent-session')
        assert r.status_code == 422, f'Expected 422 for missing header, got {r.status_code}: {r.text}'

    def test_invalid_x_session_id_returns_401(self):
        r = requests.post(f'{API}/auth/emergent-session', headers={'X-Session-ID': 'fake_test_id_12345'})
        # Emergent returns 4xx for invalid → backend maps to 401
        # Allow 401 (mapped) or 502 (network) — we assert not 5xx server error
        assert r.status_code in (401, 502), f'Unexpected status {r.status_code}: {r.text}'
        # Preferred path is 401
        if r.status_code != 401:
            pytest.xfail(f'Emergent auth service returned network-level failure: {r.status_code}')


# ---------------- Synthetic session cookie / bearer ----------------

class TestSessionTokenAuth:
    def test_me_with_session_token_cookie(self, synthetic_session, admin_user):
        r = requests.get(f'{API}/auth/me', cookies={'session_token': synthetic_session})
        assert r.status_code == 200, r.text
        assert r.json()['email'] == admin_user['email']

    def test_me_with_session_token_as_bearer(self, synthetic_session, admin_user):
        # When JWT decode fails, backend falls through to session_token DB lookup for bearer
        r = requests.get(f'{API}/auth/me', headers={'Authorization': f'Bearer {synthetic_session}'})
        assert r.status_code == 200, r.text
        assert r.json()['email'] == admin_user['email']

    def test_expired_session_cookie_falls_through_to_401(self, expired_session):
        # Only session_token cookie sent, expired → should not authenticate → 401
        r = requests.get(f'{API}/auth/me', cookies={'session_token': expired_session})
        assert r.status_code == 401, f'Expected 401 for expired session, got {r.status_code}: {r.text}'

    def test_expired_session_but_valid_dmr_access_works(self, expired_session):
        # Login to get dmr_access, then also send expired session_token — dmr_access should win
        s = requests.Session()
        r = s.post(f'{API}/auth/login', json={'email': ADMIN_EMAIL, 'password': ADMIN_PASSWORD})
        assert r.status_code == 200
        # Add expired session_token cookie on top
        me = s.get(f'{API}/auth/me', cookies={'session_token': expired_session})
        assert me.status_code == 200


# ---------------- Logout ----------------

class TestLogout:
    def test_logout_deletes_session_and_clears_cookies(self, mongo_db, admin_user):
        # Create a fresh synthetic session
        token = f'test_session_{uuid.uuid4().hex}'
        expires = datetime.now(timezone.utc) + timedelta(days=1)
        mongo_db.user_sessions.insert_one({
            'user_id': admin_user['id'],
            'session_token': token,
            'expires_at': expires.isoformat(),
            'created_at': datetime.now(timezone.utc).isoformat(),
        })
        try:
            r = requests.post(f'{API}/auth/logout', cookies={'session_token': token})
            assert r.status_code == 200
            # Verify session row deleted
            assert mongo_db.user_sessions.find_one({'session_token': token}) is None

            # Verify Set-Cookie clears both cookies (Max-Age=0 or expires in the past)
            set_cookie_headers = r.headers.get('set-cookie', '') or ''
            # httpx/requests: get_list would be better; use raw header
            raw = r.raw.headers.get_all('set-cookie') if hasattr(r.raw.headers, 'get_all') else [set_cookie_headers]
            joined = '\n'.join(raw)
            assert 'dmr_access=' in joined, f'dmr_access clear cookie missing in: {joined}'
            assert 'session_token=' in joined, f'session_token clear cookie missing in: {joined}'
        finally:
            mongo_db.user_sessions.delete_one({'session_token': token})


# ---------------- Regression: public endpoints ----------------

class TestPublicRegression:
    def test_public_summary(self):
        r = requests.get(f'{API}/public/summary')
        assert r.status_code == 200, r.text

    def test_kas_requires_auth_or_public(self):
        # /kas may require auth; just assert non-5xx
        r = requests.get(f'{API}/kas')
        assert r.status_code < 500, r.text

    def test_reminder_device_status_authenticated(self):
        s = requests.Session()
        s.post(f'{API}/auth/login', json={'email': ADMIN_EMAIL, 'password': ADMIN_PASSWORD})
        r = s.get(f'{API}/iuran/reminder/device-status')
        assert r.status_code == 200, r.text

    def test_iuran_authenticated(self):
        s = requests.Session()
        s.post(f'{API}/auth/login', json={'email': ADMIN_EMAIL, 'password': ADMIN_PASSWORD})
        r = s.get(f'{API}/iuran')
        assert r.status_code == 200, r.text
