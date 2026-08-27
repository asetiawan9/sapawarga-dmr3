#!/usr/bin/env python3
"""
Backend API Test for 3 New Features:
1. Satpam Personel CRUD
2. Kas Chart
3. Public Summary with on_duty
"""

import requests
import sys
from typing import Dict, Any

# Configuration
BASE_URL = "https://sapawarga-enhanced.preview.emergentagent.com/api"
ADMIN_EMAIL = "ketua@dmr.id"
ADMIN_PASSWORD = "ketua123"
WARGA_EMAIL = "budi@dmr.id"
WARGA_PASSWORD = "warga123"

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'

def print_test(name: str):
    print(f"\n{Colors.BLUE}[TEST]{Colors.END} {name}")

def print_pass(msg: str):
    print(f"  {Colors.GREEN}✓ PASS:{Colors.END} {msg}")

def print_fail(msg: str):
    print(f"  {Colors.RED}✗ FAIL:{Colors.END} {msg}")

def print_info(msg: str):
    print(f"  {Colors.YELLOW}ℹ INFO:{Colors.END} {msg}")

def get_admin_token() -> str:
    """Login as admin and get token."""
    resp = requests.post(f"{BASE_URL}/auth/login", json={
        "email": ADMIN_EMAIL,
        "password": ADMIN_PASSWORD
    })
    if resp.status_code == 200:
        return resp.json()['token']
    raise Exception(f"Admin login failed: {resp.status_code} {resp.text}")

def test_satpam_personel_get():
    """Test 1: GET /api/satpam/personel (public) - should return 6 personnel."""
    print_test("GET /api/satpam/personel (public)")
    
    resp = requests.get(f"{BASE_URL}/satpam/personel")
    
    if resp.status_code != 200:
        print_fail(f"Expected 200, got {resp.status_code}")
        print_info(f"Response: {resp.text}")
        return False
    
    data = resp.json()
    
    if not isinstance(data, list):
        print_fail(f"Expected array, got {type(data)}")
        return False
    
    if len(data) != 6:
        print_fail(f"Expected 6 personnel, got {len(data)}")
        return False
    
    print_pass(f"Returns array of {len(data)} personnel")
    
    # Verify structure
    required_fields = ['id', 'nama', 'kontak', 'group_key', 'foto']
    for p in data:
        for field in required_fields:
            if field not in p:
                print_fail(f"Missing field '{field}' in personnel: {p}")
                return False
    
    print_pass("All personnel have required fields: id, nama, kontak, group_key, foto")
    
    # Verify group assignments
    g1 = [p for p in data if p['group_key'] == 'G1']
    g2 = [p for p in data if p['group_key'] == 'G2']
    g3 = [p for p in data if p['group_key'] == 'G3']
    
    g1_names = [p['nama'] for p in g1]
    g2_names = [p['nama'] for p in g2]
    g3_names = [p['nama'] for p in g3]
    
    if 'Mang Iki' not in g1_names or 'Mang Roni' not in g1_names:
        print_fail(f"G1 should have Mang Iki & Mang Roni, got: {g1_names}")
        return False
    
    if 'Mang Sandi' not in g2_names or 'Mang Ende' not in g2_names:
        print_fail(f"G2 should have Mang Sandi & Mang Ende, got: {g2_names}")
        return False
    
    if 'Mang Ajay' not in g3_names or 'Fadil' not in g3_names:
        print_fail(f"G3 should have Mang Ajay & Fadil, got: {g3_names}")
        return False
    
    print_pass("G1: Mang Iki & Mang Roni ✓")
    print_pass("G2: Mang Sandi & Mang Ende ✓")
    print_pass("G3: Mang Ajay & Fadil ✓")
    
    return True

def test_kas_chart():
    """Test 2: GET /api/kas/chart?bulan=2026-08 (public)."""
    print_test("GET /api/kas/chart?bulan=2026-08 (public)")
    
    resp = requests.get(f"{BASE_URL}/kas/chart", params={"bulan": "2026-08"})
    
    if resp.status_code != 200:
        print_fail(f"Expected 200, got {resp.status_code}")
        print_info(f"Response: {resp.text}")
        return False
    
    data = resp.json()
    
    if not isinstance(data, list):
        print_fail(f"Expected array, got {type(data)}")
        return False
    
    print_pass(f"Returns array of {len(data)} categories")
    
    if len(data) < 10:
        print_fail(f"Expected at least 10 categories, got {len(data)}")
        print_info(f"Categories: {[c['kategori'] for c in data]}")
        return False
    
    print_pass(f"Has {len(data)} categories (>= 10)")
    
    # Verify structure
    required_fields = ['kategori', 'masuk', 'keluar']
    for cat in data:
        for field in required_fields:
            if field not in cat:
                print_fail(f"Missing field '{field}' in category: {cat}")
                return False
    
    print_pass("All categories have required fields: kategori, masuk, keluar")
    
    # Verify "Iuran K3" with masuk > 0
    iuran_k3 = next((c for c in data if c['kategori'] == 'Iuran K3'), None)
    if not iuran_k3:
        print_fail("Category 'Iuran K3' not found")
        print_info(f"Available categories: {[c['kategori'] for c in data]}")
        return False
    
    if iuran_k3['masuk'] <= 0:
        print_fail(f"'Iuran K3' should have masuk > 0, got {iuran_k3['masuk']}")
        return False
    
    print_pass(f"'Iuran K3' has masuk = {iuran_k3['masuk']} (> 0) ✓")
    
    # Verify "Gaji Satpam" with keluar > 0
    gaji_satpam = next((c for c in data if c['kategori'] == 'Gaji Satpam'), None)
    if not gaji_satpam:
        print_fail("Category 'Gaji Satpam' not found")
        print_info(f"Available categories: {[c['kategori'] for c in data]}")
        return False
    
    if gaji_satpam['keluar'] <= 0:
        print_fail(f"'Gaji Satpam' should have keluar > 0, got {gaji_satpam['keluar']}")
        return False
    
    print_pass(f"'Gaji Satpam' has keluar = {gaji_satpam['keluar']} (> 0) ✓")
    
    return True

def test_public_summary_on_duty():
    """Test 3: GET /api/public/summary - verify on_duty field."""
    print_test("GET /api/public/summary - on_duty field")
    
    resp = requests.get(f"{BASE_URL}/public/summary")
    
    if resp.status_code != 200:
        print_fail(f"Expected 200, got {resp.status_code}")
        print_info(f"Response: {resp.text}")
        return False
    
    data = resp.json()
    
    # Verify on_duty exists
    if 'on_duty' not in data:
        print_fail("Missing 'on_duty' field in response")
        print_info(f"Available fields: {list(data.keys())}")
        return False
    
    print_pass("'on_duty' field exists")
    
    on_duty = data['on_duty']
    
    # Verify on_duty.shift
    if 'shift' not in on_duty:
        print_fail("Missing 'shift' in on_duty")
        return False
    
    if on_duty['shift'] not in ['pagi', 'malam']:
        print_fail(f"shift should be 'pagi' or 'malam', got '{on_duty['shift']}'")
        return False
    
    print_pass(f"on_duty.shift = '{on_duty['shift']}' (pagi/malam) ✓")
    
    # Verify on_duty.jam
    if 'jam' not in on_duty:
        print_fail("Missing 'jam' in on_duty")
        return False
    
    if on_duty['jam'] not in ['07:00 - 18:00', '18:00 - 07:00']:
        print_fail(f"jam should be '07:00 - 18:00' or '18:00 - 07:00', got '{on_duty['jam']}'")
        return False
    
    print_pass(f"on_duty.jam = '{on_duty['jam']}' ✓")
    
    # Verify on_duty.group_name
    if 'group_name' not in on_duty:
        print_fail("Missing 'group_name' in on_duty")
        return False
    
    if not isinstance(on_duty['group_name'], str):
        print_fail(f"group_name should be string, got {type(on_duty['group_name'])}")
        return False
    
    print_pass(f"on_duty.group_name = '{on_duty['group_name']}' (string) ✓")
    
    # Verify on_duty.group_key
    if 'group_key' not in on_duty:
        print_fail("Missing 'group_key' in on_duty")
        return False
    
    if on_duty['group_key'] not in ['G1', 'G2', 'G3']:
        print_fail(f"group_key should be G1/G2/G3, got '{on_duty['group_key']}'")
        return False
    
    print_pass(f"on_duty.group_key = '{on_duty['group_key']}' (G1/G2/G3) ✓")
    
    # Verify on_duty.personel
    if 'personel' not in on_duty:
        print_fail("Missing 'personel' in on_duty")
        return False
    
    if not isinstance(on_duty['personel'], list):
        print_fail(f"personel should be array, got {type(on_duty['personel'])}")
        return False
    
    if len(on_duty['personel']) != 2:
        print_fail(f"personel should have 2 items, got {len(on_duty['personel'])}")
        return False
    
    print_pass(f"on_duty.personel is array with {len(on_duty['personel'])} items ✓")
    
    # Verify personel structure
    for p in on_duty['personel']:
        if 'nama' not in p or 'kontak' not in p or 'foto' not in p:
            print_fail(f"personel item missing required fields: {p}")
            return False
    
    print_pass("Each personel has: nama, kontak, foto ✓")
    
    # Verify other fields still exist
    if 'kas' not in data:
        print_fail("Missing 'kas' field")
        return False
    
    if 'belum_bayar' not in data:
        print_fail("Missing 'belum_bayar' field")
        return False
    
    if 'settings' not in data or 'bankAccount' not in data['settings']:
        print_fail("Missing 'settings.bankAccount' field")
        return False
    
    if data['settings']['bankAccount'] != '7090123456':
        print_fail(f"settings.bankAccount should be '7090123456', got '{data['settings']['bankAccount']}'")
        return False
    
    print_pass("Other fields intact: kas, belum_bayar, settings.bankAccount='7090123456' ✓")
    
    return True

def test_satpam_personel_auth_guards():
    """Test 4: Auth guards on Satpam Personel endpoints."""
    print_test("Auth guards on Satpam Personel CRUD")
    
    # POST without token
    resp = requests.post(f"{BASE_URL}/satpam/personel", json={
        "nama": "Test Person",
        "kontak": "0812-1234-5678",
        "group_key": "G1"
    })
    
    if resp.status_code not in [401, 403]:
        print_fail(f"POST without token should return 401/403, got {resp.status_code}")
        return False
    
    print_pass(f"POST /api/satpam/personel without token → {resp.status_code} ✓")
    
    # PUT without token (using dummy ID)
    resp = requests.put(f"{BASE_URL}/satpam/personel/dummy-id", json={
        "nama": "Updated Name"
    })
    
    if resp.status_code not in [401, 403]:
        print_fail(f"PUT without token should return 401/403, got {resp.status_code}")
        return False
    
    print_pass(f"PUT /api/satpam/personel/{{id}} without token → {resp.status_code} ✓")
    
    # DELETE without token
    resp = requests.delete(f"{BASE_URL}/satpam/personel/dummy-id")
    
    if resp.status_code not in [401, 403]:
        print_fail(f"DELETE without token should return 401/403, got {resp.status_code}")
        return False
    
    print_pass(f"DELETE /api/satpam/personel/{{id}} without token → {resp.status_code} ✓")
    
    return True

def test_no_regression():
    """Test 5: Verify existing endpoints still work."""
    print_test("No regression on existing endpoints")
    
    # GET /api/blok
    resp = requests.get(f"{BASE_URL}/blok")
    if resp.status_code != 200:
        print_fail(f"GET /api/blok failed: {resp.status_code}")
        return False
    
    blok_count = len(resp.json())
    if blok_count != 78:
        print_fail(f"GET /api/blok should return 78 items, got {blok_count}")
        return False
    
    print_pass(f"GET /api/blok → 200, {blok_count} items ✓")
    
    # GET /api/jadwal-satpam?bulan=2025-08
    resp = requests.get(f"{BASE_URL}/jadwal-satpam", params={"bulan": "2025-08"})
    if resp.status_code != 200:
        print_fail(f"GET /api/jadwal-satpam failed: {resp.status_code}")
        return False
    
    jadwal_count = len(resp.json())
    if jadwal_count != 62:
        print_fail(f"GET /api/jadwal-satpam?bulan=2025-08 should return 62 items, got {jadwal_count}")
        return False
    
    print_pass(f"GET /api/jadwal-satpam?bulan=2025-08 → 200, {jadwal_count} items ✓")
    
    # GET /api/iuran without token (should be 401)
    resp = requests.get(f"{BASE_URL}/iuran")
    if resp.status_code != 401:
        print_fail(f"GET /api/iuran without token should return 401, got {resp.status_code}")
        return False
    
    print_pass("GET /api/iuran without token → 401 ✓")
    
    # GET /api/kas without token (should be 401)
    resp = requests.get(f"{BASE_URL}/kas")
    if resp.status_code != 401:
        print_fail(f"GET /api/kas without token should return 401, got {resp.status_code}")
        return False
    
    print_pass("GET /api/kas without token → 401 ✓")
    
    return True

def test_no_5xx_errors():
    """Test 6: Verify no 5xx errors on any endpoint."""
    print_test("No 5xx errors on tested endpoints")
    
    endpoints = [
        ("GET", "/satpam/personel", None),
        ("GET", "/kas/chart?bulan=2026-08", None),
        ("GET", "/public/summary", None),
        ("GET", "/blok", None),
        ("GET", "/jadwal-satpam?bulan=2025-08", None),
    ]
    
    for method, path, _ in endpoints:
        url = f"{BASE_URL}{path}"
        resp = requests.get(url)
        
        if 500 <= resp.status_code < 600:
            print_fail(f"{method} {path} returned {resp.status_code} (5xx error)")
            print_info(f"Response: {resp.text}")
            return False
    
    print_pass("No 5xx errors detected on any endpoint ✓")
    return True

def main():
    print(f"\n{'='*70}")
    print(f"  Backend API Test - 3 New Features")
    print(f"  Base URL: {BASE_URL}")
    print(f"{'='*70}")
    
    tests = [
        ("Satpam Personel GET (public)", test_satpam_personel_get),
        ("Kas Chart", test_kas_chart),
        ("Public Summary on_duty", test_public_summary_on_duty),
        ("Satpam Personel Auth Guards", test_satpam_personel_auth_guards),
        ("No Regression", test_no_regression),
        ("No 5xx Errors", test_no_5xx_errors),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print_fail(f"Exception: {str(e)}")
            results.append((name, False))
    
    # Summary
    print(f"\n{'='*70}")
    print(f"  TEST SUMMARY")
    print(f"{'='*70}")
    
    passed = sum(1 for _, r in results if r)
    total = len(results)
    
    for name, result in results:
        status = f"{Colors.GREEN}✓ PASS{Colors.END}" if result else f"{Colors.RED}✗ FAIL{Colors.END}"
        print(f"{status} - {name}")
    
    print(f"\n{Colors.BLUE}Total: {passed}/{total} tests passed{Colors.END}")
    
    if passed == total:
        print(f"{Colors.GREEN}All tests passed!{Colors.END}\n")
        return 0
    else:
        print(f"{Colors.RED}Some tests failed!{Colors.END}\n")
        return 1

if __name__ == "__main__":
    sys.exit(main())
