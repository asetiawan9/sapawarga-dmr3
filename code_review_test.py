#!/usr/bin/env python3
"""
Code Review Verification Test
Tests specific endpoints after code-review fixes (empty catch blocks + MOCK_USERS removal)
"""

import requests
import json
from typing import Dict, Optional

# Base URL from frontend/.env
BASE_URL = "https://sapawarga-enhanced.preview.emergentagent.com/api"

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    RESET = '\033[0m'

def print_test(name: str, passed: bool, details: str = ""):
    status = f"{Colors.GREEN}✓ PASS{Colors.RESET}" if passed else f"{Colors.RED}✗ FAIL{Colors.RESET}"
    print(f"{status} | {name}")
    if details:
        print(f"       {details}")

def print_section(title: str):
    print(f"\n{Colors.BLUE}{'='*70}{Colors.RESET}")
    print(f"{Colors.BLUE}{title}{Colors.RESET}")
    print(f"{Colors.BLUE}{'='*70}{Colors.RESET}")

def test_public_summary():
    """Test 1: GET /api/public/summary (public, no auth)"""
    print_section("1. PUBLIC SUMMARY ENDPOINT")
    results = []
    
    try:
        resp = requests.get(f"{BASE_URL}/public/summary", timeout=10)
        data = resp.json()
        
        # Check status code
        status_ok = resp.status_code == 200
        print_test("Status code 200", status_ok, f"Status: {resp.status_code}")
        results.append(status_ok)
        
        # Check kas object
        has_kas = "kas" in data
        print_test("Has 'kas' field", has_kas, f"kas present: {has_kas}")
        results.append(has_kas)
        
        if has_kas:
            kas = data["kas"]
            has_pemasukan = "pemasukan" in kas
            has_pengeluaran = "pengeluaran" in kas
            has_saldo = "saldoAkhir" in kas
            
            print_test("kas.pemasukan exists", has_pemasukan, f"pemasukan: {kas.get('pemasukan', 'N/A')}")
            print_test("kas.pengeluaran exists", has_pengeluaran, f"pengeluaran: {kas.get('pengeluaran', 'N/A')}")
            print_test("kas.saldoAkhir exists", has_saldo, f"saldoAkhir: {kas.get('saldoAkhir', 'N/A')}")
            results.extend([has_pemasukan, has_pengeluaran, has_saldo])
        
        # Check belum_bayar array
        has_belum_bayar = "belum_bayar" in data
        print_test("Has 'belum_bayar' field", has_belum_bayar, f"belum_bayar present: {has_belum_bayar}")
        results.append(has_belum_bayar)
        
        if has_belum_bayar:
            is_array = isinstance(data["belum_bayar"], list)
            print_test("belum_bayar is array", is_array, f"Type: {type(data['belum_bayar']).__name__}, Count: {len(data['belum_bayar']) if is_array else 'N/A'}")
            results.append(is_array)
        
        # Check settings object
        has_settings = "settings" in data
        print_test("Has 'settings' field", has_settings, f"settings present: {has_settings}")
        results.append(has_settings)
        
        if has_settings:
            settings = data["settings"]
            has_bank_account = "bankAccount" in settings
            bank_account_correct = settings.get("bankAccount") == "7090123456"
            
            print_test("settings.bankAccount exists", has_bank_account, f"bankAccount: {settings.get('bankAccount', 'N/A')}")
            print_test("settings.bankAccount = '7090123456'", bank_account_correct, f"Expected: 7090123456, Got: {settings.get('bankAccount', 'N/A')}")
            results.extend([has_bank_account, bank_account_correct])
        
        print(f"\n{Colors.YELLOW}Full response:{Colors.RESET}")
        print(json.dumps(data, indent=2))
        
    except Exception as e:
        print_test("GET /api/public/summary", False, f"Error: {str(e)}")
        results.append(False)
    
    return all(results)

def test_auth_login():
    """Test 2: POST /api/auth/login with real email dm.residence24@gmail.com"""
    print_section("2. AUTH LOGIN ENDPOINT")
    results = []
    
    # Test with real email but wrong password (should return 401)
    try:
        login_data = {
            "email": "dm.residence24@gmail.com",
            "password": "wrongpass"
        }
        resp = requests.post(f"{BASE_URL}/auth/login", json=login_data, timeout=10)
        
        is_401 = resp.status_code == 401
        print_test("Login with wrong password → 401", is_401, f"Status: {resp.status_code}, Response: {resp.text[:100]}")
        results.append(is_401)
        
    except Exception as e:
        print_test("POST /api/auth/login (wrong password)", False, f"Error: {str(e)}")
        results.append(False)
    
    # Test with unregistered email (should return 401)
    try:
        login_data = {
            "email": "unregistered@example.com",
            "password": "anypassword"
        }
        resp = requests.post(f"{BASE_URL}/auth/login", json=login_data, timeout=10)
        
        is_401 = resp.status_code == 401
        print_test("Login with unregistered email → 401", is_401, f"Status: {resp.status_code}")
        results.append(is_401)
        
    except Exception as e:
        print_test("POST /api/auth/login (unregistered)", False, f"Error: {str(e)}")
        results.append(False)
    
    # Test endpoint is responsive
    try:
        login_data = {
            "email": "superadmin@dmr.id",
            "password": "admin123"
        }
        resp = requests.post(f"{BASE_URL}/auth/login", json=login_data, timeout=10)
        
        is_responsive = resp.status_code in [200, 401, 403]
        print_test("Login endpoint is responsive", is_responsive, f"Status: {resp.status_code}")
        results.append(is_responsive)
        
    except Exception as e:
        print_test("POST /api/auth/login (responsive check)", False, f"Error: {str(e)}")
        results.append(False)
    
    return all(results)

def test_settings():
    """Test 3: GET /api/settings (public)"""
    print_section("3. SETTINGS ENDPOINT")
    results = []
    
    try:
        resp = requests.get(f"{BASE_URL}/settings", timeout=10)
        data = resp.json()
        
        # Check status code
        status_ok = resp.status_code == 200
        print_test("Status code 200", status_ok, f"Status: {resp.status_code}")
        results.append(status_ok)
        
        # Check required fields
        has_theme = "primary" in data or "primaryDark" in data
        has_footer = "footerText" in data
        has_bank = "bankAccount" in data
        has_phone = "posSatpamPhone" in data
        
        print_test("Has theme fields", has_theme, f"primary: {'primary' in data}, primaryDark: {'primaryDark' in data}")
        print_test("Has footerText", has_footer, f"footerText: {data.get('footerText', 'N/A')[:50]}...")
        print_test("Has bankAccount", has_bank, f"bankAccount: {data.get('bankAccount', 'N/A')}")
        print_test("Has posSatpamPhone", has_phone, f"posSatpamPhone: {data.get('posSatpamPhone', 'N/A')}")
        
        results.extend([has_theme, has_footer, has_bank, has_phone])
        
    except Exception as e:
        print_test("GET /api/settings", False, f"Error: {str(e)}")
        results.append(False)
    
    return all(results)

def test_blok():
    """Test 4: GET /api/blok (should return 78 items sorted)"""
    print_section("4. BLOK MASTER ENDPOINT")
    results = []
    
    try:
        resp = requests.get(f"{BASE_URL}/blok", timeout=10)
        data = resp.json()
        
        # Check status code
        status_ok = resp.status_code == 200
        print_test("Status code 200", status_ok, f"Status: {resp.status_code}")
        results.append(status_ok)
        
        # Check is array
        is_array = isinstance(data, list)
        print_test("Response is array", is_array, f"Type: {type(data).__name__}")
        results.append(is_array)
        
        if is_array:
            # Check count
            count = len(data)
            is_78 = count == 78
            print_test("Has 78 items", is_78, f"Count: {count}, Expected: 78")
            results.append(is_78)
            
            # Check if sorted (sample first few items)
            if count > 0:
                print(f"\n{Colors.YELLOW}First 5 blok items:{Colors.RESET}")
                for i, item in enumerate(data[:5]):
                    print(f"  {i+1}. {item.get('blok', 'N/A')}")
        
    except Exception as e:
        print_test("GET /api/blok", False, f"Error: {str(e)}")
        results.append(False)
    
    return all(results)

def test_iuran_unauth():
    """Test 5: GET /api/iuran without auth (should return 401)"""
    print_section("5. IURAN ENDPOINT (Unauth)")
    results = []
    
    try:
        resp = requests.get(f"{BASE_URL}/iuran", timeout=10)
        
        is_401 = resp.status_code == 401
        print_test("GET /api/iuran without auth → 401", is_401, f"Status: {resp.status_code}")
        results.append(is_401)
        
    except Exception as e:
        print_test("GET /api/iuran (unauth)", False, f"Error: {str(e)}")
        results.append(False)
    
    return all(results)

def test_kas_unauth():
    """Test 6: GET /api/kas?bulan=2026-08 without auth (should return 401)"""
    print_section("6. KAS ENDPOINT (Unauth)")
    results = []
    
    try:
        resp = requests.get(f"{BASE_URL}/kas?bulan=2026-08", timeout=10)
        
        is_401 = resp.status_code == 401
        print_test("GET /api/kas?bulan=2026-08 without auth → 401", is_401, f"Status: {resp.status_code}")
        results.append(is_401)
        
    except Exception as e:
        print_test("GET /api/kas (unauth)", False, f"Error: {str(e)}")
        results.append(False)
    
    return all(results)

def test_jadwal_satpam():
    """Test 7: GET /api/jadwal-satpam?bulan=2025-08 (public, should return 62 shifts)"""
    print_section("7. JADWAL SATPAM ENDPOINT")
    results = []
    
    try:
        resp = requests.get(f"{BASE_URL}/jadwal-satpam?bulan=2025-08", timeout=10)
        data = resp.json()
        
        # Check status code
        status_ok = resp.status_code == 200
        print_test("Status code 200", status_ok, f"Status: {resp.status_code}")
        results.append(status_ok)
        
        # Check is array
        is_array = isinstance(data, list)
        print_test("Response is array", is_array, f"Type: {type(data).__name__}")
        results.append(is_array)
        
        if is_array:
            # Check count
            count = len(data)
            is_62 = count == 62
            print_test("Has 62 shifts", is_62, f"Count: {count}, Expected: 62")
            results.append(is_62)
            
            # Show sample
            if count > 0:
                print(f"\n{Colors.YELLOW}First 3 jadwal items:{Colors.RESET}")
                for i, item in enumerate(data[:3]):
                    print(f"  {i+1}. Tanggal: {item.get('tanggal', 'N/A')}, Shift: {item.get('shift', 'N/A')}, Group: {item.get('group_name', 'N/A')}")
        
    except Exception as e:
        print_test("GET /api/jadwal-satpam", False, f"Error: {str(e)}")
        results.append(False)
    
    return all(results)

def test_warga_info_unauth():
    """Test 8: GET /api/warga-info without auth (should return 401)"""
    print_section("8. WARGA INFO ENDPOINT (Unauth)")
    results = []
    
    try:
        resp = requests.get(f"{BASE_URL}/warga-info", timeout=10)
        
        is_401 = resp.status_code == 401
        print_test("GET /api/warga-info without auth → 401", is_401, f"Status: {resp.status_code}")
        results.append(is_401)
        
    except Exception as e:
        print_test("GET /api/warga-info (unauth)", False, f"Error: {str(e)}")
        results.append(False)
    
    return all(results)

def check_5xx_errors():
    """Check all endpoints for 5xx errors"""
    print_section("9. CHECK FOR 5XX ERRORS")
    results = []
    
    endpoints = [
        ("GET", "/public/summary", None, None),
        ("GET", "/settings", None, None),
        ("GET", "/blok", None, None),
        ("GET", "/jadwal-satpam?bulan=2025-08", None, None),
        ("GET", "/iuran", None, None),
        ("GET", "/kas", None, None),
        ("GET", "/warga-info", None, None),
        ("POST", "/auth/login", {"email": "test@test.com", "password": "test"}, None),
    ]
    
    for method, path, body, headers in endpoints:
        try:
            url = f"{BASE_URL}{path}"
            if method == "GET":
                resp = requests.get(url, headers=headers, timeout=10)
            elif method == "POST":
                resp = requests.post(url, json=body, headers=headers, timeout=10)
            
            no_5xx = resp.status_code < 500
            status_emoji = "✓" if no_5xx else "✗"
            print_test(f"{method} {path} - No 5xx error", no_5xx, f"Status: {resp.status_code}")
            results.append(no_5xx)
            
        except Exception as e:
            print_test(f"{method} {path}", False, f"Error: {str(e)}")
            results.append(False)
    
    return all(results)

def main():
    print(f"\n{Colors.YELLOW}{'='*70}{Colors.RESET}")
    print(f"{Colors.YELLOW}Code Review Verification Test Suite{Colors.RESET}")
    print(f"{Colors.YELLOW}Base URL: {BASE_URL}{Colors.RESET}")
    print(f"{Colors.YELLOW}Testing after: empty catch blocks fix + MOCK_USERS removal{Colors.RESET}")
    print(f"{Colors.YELLOW}{'='*70}{Colors.RESET}")
    
    results = {}
    
    # Run all tests
    results["1. Public Summary"] = test_public_summary()
    results["2. Auth Login"] = test_auth_login()
    results["3. Settings"] = test_settings()
    results["4. Blok Master"] = test_blok()
    results["5. Iuran (Unauth)"] = test_iuran_unauth()
    results["6. Kas (Unauth)"] = test_kas_unauth()
    results["7. Jadwal Satpam"] = test_jadwal_satpam()
    results["8. Warga Info (Unauth)"] = test_warga_info_unauth()
    results["9. No 5xx Errors"] = check_5xx_errors()
    
    # Summary
    print_section("TEST SUMMARY")
    total = len(results)
    passed = sum(1 for v in results.values() if v)
    failed = total - passed
    
    for test_name, result in results.items():
        status = f"{Colors.GREEN}✓ PASS{Colors.RESET}" if result else f"{Colors.RED}✗ FAIL{Colors.RESET}"
        print(f"{status} | {test_name}")
    
    print(f"\n{Colors.BLUE}{'='*70}{Colors.RESET}")
    print(f"{Colors.GREEN}Passed: {passed}/{total}{Colors.RESET}")
    print(f"{Colors.RED}Failed: {failed}/{total}{Colors.RESET}")
    print(f"{Colors.BLUE}{'='*70}{Colors.RESET}\n")
    
    return failed == 0

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
