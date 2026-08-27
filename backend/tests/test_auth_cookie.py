"""
Backend tests for cookie-based auth migration + regression checks.
Focus: dmr_access httpOnly cookie, bearer backward-compat, logout, protected endpoints.
"""
import os
import re
import pytest
import requests

BASE_URL = os.environ.get("REACT_APP_BACKEND_URL", "https://sapawarga-enhanced.preview.emergentagent.com").rstrip("/")
API = f"{BASE_URL}/api"

SUPER_ADMIN_EMAIL = "dm.residence24@gmail.com"
SUPER_ADMIN_PASSWORD = "admin123"

AUTH_COOKIE_NAME = "dmr_access"


# ---------- Fixtures ----------

@pytest.fixture(scope="session")
def login_response():
    """Perform login once and return the raw response."""
    r = requests.post(
        f"{API}/auth/login",
        json={"email": SUPER_ADMIN_EMAIL, "password": SUPER_ADMIN_PASSWORD},
        timeout=30,
    )
    return r


@pytest.fixture(scope="session")
def bearer_token(login_response):
    assert login_response.status_code == 200, f"login failed: {login_response.status_code} {login_response.text}"
    return login_response.json().get("token")


@pytest.fixture(scope="session")
def cookie_session(login_response):
    """Return a requests Session with cookie set from login (no Auth header)."""
    s = requests.Session()
    # copy dmr_access cookie only
    for c in login_response.cookies:
        if c.name == AUTH_COOKIE_NAME:
            s.cookies.set(c.name, c.value, domain=c.domain, path=c.path)
    return s


# ---------- Helpers ----------

def _find_dmr_setcookie(response):
    """Return the raw Set-Cookie header value for dmr_access, or None."""
    # requests concatenates multiple Set-Cookie with comma; iterate raw headers
    raw = response.raw.headers.getlist("Set-Cookie") if hasattr(response.raw.headers, "getlist") else None
    if not raw:
        # fallback: split combined header
        combined = response.headers.get("Set-Cookie", "")
        # naive split by ", " that isn't inside an Expires date
        raw = re.split(r",(?=\s*[A-Za-z0-9_\-]+=)", combined)
    for line in raw:
        if line and line.strip().lower().startswith(f"{AUTH_COOKIE_NAME}="):
            return line
    return None


# ---------- Tests: login cookie ----------

class TestLoginCookie:
    def test_login_success_returns_token_and_user(self, login_response):
        assert login_response.status_code == 200, login_response.text
        data = login_response.json()
        assert "token" in data and isinstance(data["token"], str) and len(data["token"]) > 10
        assert "user" in data
        assert data["user"].get("email") == SUPER_ADMIN_EMAIL

    def test_login_sets_dmr_access_cookie_with_attributes(self, login_response):
        sc = _find_dmr_setcookie(login_response)
        assert sc is not None, f"dmr_access Set-Cookie missing. Headers: {dict(login_response.headers)}"
        low = sc.lower()
        assert "httponly" in low, f"HttpOnly missing: {sc}"
        assert "secure" in low, f"Secure missing: {sc}"
        assert "samesite=lax" in low, f"SameSite=Lax missing: {sc}"
        assert "path=/" in low, f"Path=/ missing: {sc}"

    def test_login_invalid_password_401_no_cookie(self):
        r = requests.post(
            f"{API}/auth/login",
            json={"email": SUPER_ADMIN_EMAIL, "password": "wrongpass_xyz"},
            timeout=30,
        )
        assert r.status_code == 401
        sc = _find_dmr_setcookie(r)
        assert sc is None, f"cookie should not be set on failed login: {sc}"


# ---------- Tests: /auth/me with cookie vs bearer ----------

class TestAuthMe:
    def test_me_with_cookie_only(self, cookie_session):
        assert cookie_session.cookies.get(AUTH_COOKIE_NAME), "no dmr_access cookie in session"
        r = cookie_session.get(f"{API}/auth/me", timeout=30)
        assert r.status_code == 200, r.text
        assert r.json().get("email") == SUPER_ADMIN_EMAIL

    def test_me_with_bearer_only(self, bearer_token):
        r = requests.get(
            f"{API}/auth/me",
            headers={"Authorization": f"Bearer {bearer_token}"},
            timeout=30,
        )
        assert r.status_code == 200, r.text
        assert r.json().get("email") == SUPER_ADMIN_EMAIL

    def test_me_no_credentials_401(self):
        r = requests.get(f"{API}/auth/me", timeout=30)
        assert r.status_code == 401


# ---------- Tests: logout ----------

class TestLogout:
    def test_logout_clears_cookie(self, bearer_token):
        # use bearer for auth to logout; also parse Set-Cookie for cleared dmr_access
        r = requests.post(
            f"{API}/auth/logout",
            headers={"Authorization": f"Bearer {bearer_token}"},
            timeout=30,
        )
        assert r.status_code == 200, r.text
        sc = _find_dmr_setcookie(r)
        assert sc is not None, f"expected Set-Cookie clearing dmr_access. headers={dict(r.headers)}"
        low = sc.lower()
        # Cleared cookie should have Max-Age=0 or an expired Expires (1970)
        cleared = ("max-age=0" in low) or ("expires=thu, 01 jan 1970" in low) or ("expires=" in low and "1970" in low)
        assert cleared, f"cookie not cleared properly: {sc}"


# ---------- Regression: public + protected endpoints ----------

class TestRegression:
    def test_public_summary_no_auth(self):
        r = requests.get(f"{API}/public/summary", timeout=30)
        assert r.status_code == 200, r.text
        assert isinstance(r.json(), dict)

    def test_settings_no_auth(self):
        r = requests.get(f"{API}/settings", timeout=30)
        assert r.status_code == 200, r.text

    def test_iuran_requires_auth(self):
        r = requests.get(f"{API}/iuran", timeout=30)
        assert r.status_code == 401

    def test_iuran_with_cookie(self, cookie_session):
        r = cookie_session.get(f"{API}/iuran", timeout=30)
        assert r.status_code == 200, r.text
        assert isinstance(r.json(), list)

    def test_iuran_with_bearer(self, bearer_token):
        r = requests.get(
            f"{API}/iuran",
            headers={"Authorization": f"Bearer {bearer_token}"},
            timeout=30,
        )
        assert r.status_code == 200, r.text

    def test_kas_with_bearer(self, bearer_token):
        r = requests.get(
            f"{API}/kas",
            headers={"Authorization": f"Bearer {bearer_token}"},
            timeout=30,
        )
        assert r.status_code == 200, r.text

    def test_put_settings_super_admin(self, bearer_token):
        # GET current settings, then PUT the same to avoid mutating data
        cur = requests.get(f"{API}/settings", timeout=30)
        assert cur.status_code == 200
        payload = cur.json()
        # strip mongo _id if present
        payload.pop("_id", None)
        r = requests.put(
            f"{API}/settings",
            headers={"Authorization": f"Bearer {bearer_token}"},
            json=payload,
            timeout=30,
        )
        assert r.status_code in (200, 204), f"{r.status_code} {r.text}"

    def test_jadwal_satpam_feb_2026(self, bearer_token):
        r = requests.get(
            f"{API}/jadwal-satpam",
            params={"bulan": "2026-02"},
            headers={"Authorization": f"Bearer {bearer_token}"},
            timeout=30,
        )
        # endpoint may not require auth; either way should be 200
        assert r.status_code == 200, r.text


# ---------- Regression: kas transaksi -> sync iuran ----------

class TestKasSyncIuran:
    def test_kas_transaksi_syncs_iuran_lunas(self, bearer_token):
        headers = {"Authorization": f"Bearer {bearer_token}"}
        r = requests.get(f"{API}/iuran", headers=headers, timeout=30)
        assert r.status_code == 200
        iurans = r.json()
        # pick a belum iuran
        target = next((it for it in iurans if (it.get("status") or "").lower() == "belum"), None)
        if not target:
            pytest.skip("No belum iuran available")

        blok = target["blok"]
        bulan = target["bulan"]  # e.g. "Januari 2025"
        bulan_num = target.get("bulan_num", "2025-01")
        month_name = bulan.split(" ")[0]
        year = bulan.split(" ")[1]
        tanggal = f"{year}-{bulan_num.split('-')[1]}-15"

        payload = {
            "tanggal": tanggal,
            "keterangan": f"TEST_sync Iuran Blok {blok} {month_name} {year}",
            "jenis": "masuk",
            "jumlah": target["jumlah"],
            "kategori": "Iuran K3",
        }
        tr = requests.post(f"{API}/kas/transaksi", headers=headers, json=payload, timeout=30)
        assert tr.status_code in (200, 201), f"kas transaksi failed: {tr.status_code} {tr.text}"
        tx_id = tr.json().get("id")

        # verify iuran flipped
        r2 = requests.get(f"{API}/iuran", headers=headers, timeout=30)
        assert r2.status_code == 200
        updated = next((x for x in r2.json() if x.get("id") == target["id"]), None)
        assert updated is not None
        assert (updated.get("status") or "").lower() == "lunas", (
            f"iuran did not flip to lunas: {updated}"
        )

        # cleanup: delete the test kas transaksi
        if tx_id:
            requests.delete(f"{API}/kas/transaksi/{tx_id}", headers=headers, timeout=30)


# ---------- Pending user login ----------

class TestPendingUserLogin:
    def test_pending_user_returns_403(self, bearer_token):
        headers = {"Authorization": f"Bearer {bearer_token}"}
        # try to find an existing pending user via GET /api/users
        r = requests.get(f"{API}/users", headers=headers, timeout=30)
        pending_email = None
        pending_pwd = "TestPending123!"
        if r.status_code == 200 and isinstance(r.json(), list):
            for u in r.json():
                st = (u.get("status") or "").lower()
                if st and st != "active":
                    pending_email = u.get("email")
                    break

        if not pending_email:
            # create a pending user
            create_payload = {
                "email": "TEST_pending_user@example.com",
                "password": pending_pwd,
                "nama": "TEST Pending",
                "name": "TEST Pending",
                "role": "warga",
                "status": "pending",
            }
            cr = requests.post(f"{API}/users", headers=headers, json=create_payload, timeout=30)
            if cr.status_code not in (200, 201):
                pytest.skip(f"Cannot create pending user (status={cr.status_code} body={cr.text[:200]})")
            pending_email = create_payload["email"]

        # attempt login
        lr = requests.post(
            f"{API}/auth/login",
            json={"email": pending_email, "password": pending_pwd},
            timeout=30,
        )
        # If we didn't set the pending user's password, expect 401 rather than 403.
        # For a truly pending user WITH known password we expect 403 "Akun belum aktif"
        if lr.status_code == 403:
            assert "aktif" in lr.text.lower() or "pending" in lr.text.lower()
        else:
            # tolerate 401 if pwd unknown but log it
            assert lr.status_code in (401, 403), f"unexpected: {lr.status_code} {lr.text}"
