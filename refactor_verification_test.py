#!/usr/bin/env python3
"""
React Optimization Refactor Verification Test
Tests all backend endpoints after frontend refactor to ensure no regression
"""

import requests
import json
from typing import Dict, List, Any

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

def test_1_health():
    """Test 1: Health endpoint"""
    print_section("TEST 1: Health Check")
    try:
        resp = requests.get(f"{BASE_URL}/", timeout=10)
        data = resp.json()
        
        passed = (
            resp.status_code == 200 and
            "status" in data
        )
        
        details = f"Status: {resp.status_code}, Response: {json.dumps(data)}"
        print_test("GET /api/ → status ok", passed, details)
        return passed
    except Exception as e:
        print_test("GET /api/", False, f"Error: {str(e)}")
        return False

def test_2_public_summary():
    """Test 2: Public summary with specific structure validation"""
    print_section("TEST 2: Public Summary")
    try:
        resp = requests.get(f"{BASE_URL}/public/summary", timeout=10)
        data = resp.json()
        
        # Check structure
        has_kas = "kas" in data
        has_pemasukan = has_kas and "pemasukan" in data["kas"]
        has_pengeluaran = has_kas and "pengeluaran" in data["kas"]
        has_saldo_akhir = has_kas and "saldoAkhir" in data["kas"]
        
        has_belum_bayar = "belum_bayar" in data and isinstance(data["belum_bayar"], list)
        has_belum_bayar_count = "belum_bayar_count" in data and isinstance(data["belum_bayar_count"], int)
        
        has_settings = "settings" in data
        has_bank_account = has_settings and "bankAccount" in data["settings"]
        bank_account_correct = has_bank_account and data["settings"]["bankAccount"] == "7090123456"
        
        has_footer_text = has_settings and "footerText" in data["settings"]
        footer_contains_indra = has_footer_text and "INDRA ARICA" in data["settings"]["footerText"]
        
        passed = (
            resp.status_code == 200 and
            has_kas and has_pemasukan and has_pengeluaran and has_saldo_akhir and
            has_belum_bayar and has_belum_bayar_count and
            bank_account_correct and footer_contains_indra
        )
        
        details = []
        details.append(f"Status: {resp.status_code}")
        if has_kas:
            details.append(f"kas.pemasukan: {data['kas'].get('pemasukan', 'N/A')}")
            details.append(f"kas.pengeluaran: {data['kas'].get('pengeluaran', 'N/A')}")
            details.append(f"kas.saldoAkhir: {data['kas'].get('saldoAkhir', 'N/A')}")
        if has_belum_bayar:
            details.append(f"belum_bayar count: {len(data['belum_bayar'])}")
        if has_belum_bayar_count:
            details.append(f"belum_bayar_count: {data['belum_bayar_count']}")
        if has_bank_account:
            details.append(f"settings.bankAccount: {data['settings']['bankAccount']}")
        if has_footer_text:
            details.append(f"settings.footerText contains 'INDRA ARICA': {footer_contains_indra}")
        
        print_test("GET /api/public/summary → correct structure", passed, "\n       ".join(details))
        return passed
    except Exception as e:
        print_test("GET /api/public/summary", False, f"Error: {str(e)}")
        return False

def test_3_blok():
    """Test 3: Blok endpoint - should return 78 items"""
    print_section("TEST 3: Blok")
    try:
        resp = requests.get(f"{BASE_URL}/blok", timeout=10)
        data = resp.json()
        
        count = len(data) if isinstance(data, list) else 0
        passed = resp.status_code == 200 and count == 78
        
        details = f"Status: {resp.status_code}, Count: {count} (expected: 78)"
        print_test("GET /api/blok → 78 items", passed, details)
        return passed
    except Exception as e:
        print_test("GET /api/blok", False, f"Error: {str(e)}")
        return False

def test_4_jadwal_satpam():
    """Test 4: Jadwal Satpam - should return 62 shifts with specific fields"""
    print_section("TEST 4: Jadwal Satpam")
    try:
        resp = requests.get(f"{BASE_URL}/jadwal-satpam?bulan=2025-08", timeout=10)
        data = resp.json()
        
        count = len(data) if isinstance(data, list) else 0
        
        # Check sample shift structure
        has_correct_structure = False
        if isinstance(data, list) and len(data) > 0:
            sample = data[0]
            has_group_key = "group_key" in sample
            has_personel = "personel" in sample and isinstance(sample["personel"], list)
            personel_count = len(sample["personel"]) if has_personel else 0
            
            has_correct_structure = has_group_key and has_personel and personel_count == 2
        
        passed = resp.status_code == 200 and count == 62 and has_correct_structure
        
        details = f"Status: {resp.status_code}, Count: {count} (expected: 62)"
        if isinstance(data, list) and len(data) > 0:
            sample = data[0]
            details += f"\n       Sample shift has 'group_key': {'group_key' in sample}"
            details += f"\n       Sample shift has 'personel' array: {'personel' in sample}"
            if 'personel' in sample:
                details += f"\n       Personel count: {len(sample['personel'])} (expected: 2)"
        
        print_test("GET /api/jadwal-satpam?bulan=2025-08 → 62 shifts", passed, details)
        return passed
    except Exception as e:
        print_test("GET /api/jadwal-satpam", False, f"Error: {str(e)}")
        return False

def test_5_auth_401_handling():
    """Test 5: Protected endpoints should return 401 without auth"""
    print_section("TEST 5: Auth 401 Handling")
    results = []
    
    protected_endpoints = [
        "/iuran",
        "/kas",
        "/warga-info",
        "/users"
    ]
    
    for endpoint in protected_endpoints:
        try:
            resp = requests.get(f"{BASE_URL}{endpoint}", timeout=10)
            passed = resp.status_code == 401
            
            details = f"Status: {resp.status_code} (expected: 401)"
            print_test(f"GET /api{endpoint} (no auth) → 401", passed, details)
            results.append(passed)
        except Exception as e:
            print_test(f"GET /api{endpoint}", False, f"Error: {str(e)}")
            results.append(False)
    
    return all(results)

def test_6_login_endpoint():
    """Test 6: Login endpoint responsiveness with wrong credentials"""
    print_section("TEST 6: Login Endpoint Responsiveness")
    results = []
    
    # Test 6.1: Wrong password
    try:
        payload = {"email": "dm.residence24@gmail.com", "password": "wrong"}
        resp = requests.post(f"{BASE_URL}/auth/login", json=payload, timeout=10)
        
        passed = resp.status_code == 401
        details = f"Status: {resp.status_code} (expected: 401)"
        print_test("POST /api/auth/login (wrong password) → 401", passed, details)
        results.append(passed)
    except Exception as e:
        print_test("POST /api/auth/login (wrong password)", False, f"Error: {str(e)}")
        results.append(False)
    
    # Test 6.2: Nonexistent email
    try:
        payload = {"email": "nonexistent@x.com", "password": "x"}
        resp = requests.post(f"{BASE_URL}/auth/login", json=payload, timeout=10)
        
        passed = resp.status_code == 401
        details = f"Status: {resp.status_code} (expected: 401)"
        print_test("POST /api/auth/login (nonexistent email) → 401", passed, details)
        results.append(passed)
    except Exception as e:
        print_test("POST /api/auth/login (nonexistent email)", False, f"Error: {str(e)}")
        results.append(False)
    
    return all(results)

def test_7_settings_public():
    """Test 7: Settings public endpoint"""
    print_section("TEST 7: Settings Public")
    try:
        resp = requests.get(f"{BASE_URL}/settings", timeout=10)
        data = resp.json()
        
        passed = resp.status_code == 200 and isinstance(data, dict)
        
        details = f"Status: {resp.status_code}, Type: {type(data).__name__}"
        if isinstance(data, dict):
            details += f"\n       Keys: {list(data.keys())}"
        
        print_test("GET /api/settings → settings dict", passed, details)
        return passed
    except Exception as e:
        print_test("GET /api/settings", False, f"Error: {str(e)}")
        return False

def test_8_no_5xx_errors():
    """Test 8: Verify no 5xx errors on any endpoint"""
    print_section("TEST 8: No 5xx Errors")
    results = []
    
    # Test all endpoints mentioned in the review request
    test_endpoints = [
        ("GET", "/", None),
        ("GET", "/public/summary", None),
        ("GET", "/blok", None),
        ("GET", "/jadwal-satpam?bulan=2025-08", None),
        ("GET", "/iuran", None),
        ("GET", "/kas", None),
        ("GET", "/warga-info", None),
        ("GET", "/users", None),
        ("POST", "/auth/login", {"email": "test@test.com", "password": "test"}),
        ("GET", "/settings", None),
    ]
    
    has_5xx = False
    
    for method, endpoint, payload in test_endpoints:
        try:
            if method == "GET":
                resp = requests.get(f"{BASE_URL}{endpoint}", timeout=10)
            elif method == "POST":
                resp = requests.post(f"{BASE_URL}{endpoint}", json=payload, timeout=10)
            
            if 500 <= resp.status_code < 600:
                has_5xx = True
                print_test(f"{method} /api{endpoint} → No 5xx", False, f"Got {resp.status_code}")
                results.append(False)
            else:
                print_test(f"{method} /api{endpoint} → No 5xx", True, f"Status: {resp.status_code}")
                results.append(True)
        except Exception as e:
            print_test(f"{method} /api{endpoint}", False, f"Error: {str(e)}")
            results.append(False)
    
    return all(results)

def main():
    print(f"\n{Colors.YELLOW}{'='*70}{Colors.RESET}")
    print(f"{Colors.YELLOW}React Optimization Refactor Verification Test{Colors.RESET}")
    print(f"{Colors.YELLOW}Base URL: {BASE_URL}{Colors.RESET}")
    print(f"{Colors.YELLOW}{'='*70}{Colors.RESET}")
    
    results = {}
    
    # Run all tests in order
    results["1. Health"] = test_1_health()
    results["2. Public Summary"] = test_2_public_summary()
    results["3. Blok"] = test_3_blok()
    results["4. Jadwal Satpam"] = test_4_jadwal_satpam()
    results["5. Auth 401 Handling"] = test_5_auth_401_handling()
    results["6. Login Endpoint"] = test_6_login_endpoint()
    results["7. Settings Public"] = test_7_settings_public()
    results["8. No 5xx Errors"] = test_8_no_5xx_errors()
    
    # Summary
    print_section("FINAL TEST SUMMARY")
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
