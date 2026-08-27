#!/usr/bin/env python3
"""
Bug Fix Verification Test for /api/public/summary
Tests 3 specific bug fixes:
1. Realtime settings from DB (not hardcoded)
2. Belum Bayar sync (only L2 should remain unpaid for Aug 2026)
3. Kontak Pos Satpam from kontak collection
Plus regression checks for other endpoints.
"""

import requests
import sys
from typing import Dict, Any

# Base URL from frontend/.env
BASE_URL = "https://sapawarga-enhanced.preview.emergentagent.com/api"

# Test credentials
ADMIN_EMAIL = "ketua@dmr.id"
ADMIN_PASSWORD = "ketua123"

def print_section(title: str):
    """Print a section header."""
    print(f"\n{'='*80}")
    print(f"  {title}")
    print(f"{'='*80}")

def print_test(name: str, passed: bool, details: str = ""):
    """Print test result."""
    status = "✅ PASS" if passed else "❌ FAIL"
    print(f"{status} - {name}")
    if details:
        print(f"     {details}")

def get_auth_token() -> str:
    """Get JWT token for authenticated requests."""
    try:
        response = requests.post(f"{BASE_URL}/auth/login", json={
            "email": ADMIN_EMAIL,
            "password": ADMIN_PASSWORD
        }, timeout=10)
        if response.status_code == 200:
            return response.json().get("token", "")
        return ""
    except Exception as e:
        print(f"⚠️  Warning: Could not get auth token: {e}")
        return ""

def test_bug_1_realtime_settings():
    """Bug 1: Settings should be from DB, not hardcoded."""
    print_section("BUG FIX 1: Realtime Settings from DB")
    
    try:
        response = requests.get(f"{BASE_URL}/public/summary", timeout=10)
        if response.status_code != 200:
            print_test("GET /api/public/summary", False, f"Status: {response.status_code}")
            return False
        
        data = response.json()
        settings = data.get("settings", {})
        
        # Check all required settings fields exist and are non-null strings
        required_fields = [
            "heroImage", "logo", "appName", "appTagline", 
            "welcomeText", "footerText", "bankAccount"
        ]
        
        all_passed = True
        for field in required_fields:
            value = settings.get(field)
            is_valid = value is not None and isinstance(value, str) and len(value) > 0
            print_test(f"settings.{field} is non-null string", is_valid, 
                      f"Value: {value[:50] if value else 'None'}..." if value and len(str(value)) > 50 else f"Value: {value}")
            if not is_valid:
                all_passed = False
        
        # Verify specific expected values from seed data
        expected_values = {
            "bankAccount": "7090123456",
            "appName": "WARGA RT DM RESIDENCE",
            "appTagline": "GUYUB - RUKUN - SAUYUNAN"
        }
        
        for field, expected in expected_values.items():
            actual = settings.get(field)
            matches = actual == expected
            print_test(f"settings.{field} matches expected", matches,
                      f"Expected: {expected}, Got: {actual}")
            if not matches:
                all_passed = False
        
        # Check footerText contains expected content
        footer = settings.get("footerText", "")
        contains_indra = "INDRA ARICA" in footer
        print_test("settings.footerText contains 'INDRA ARICA'", contains_indra,
                  f"Value: {footer[:80]}..." if len(footer) > 80 else f"Value: {footer}")
        if not contains_indra:
            all_passed = False
        
        return all_passed
        
    except Exception as e:
        print_test("Bug 1 Test Execution", False, f"Error: {e}")
        return False

def test_bug_2_belum_bayar_sync():
    """Bug 2: belum_bayar should only contain L2 for August 2026."""
    print_section("BUG FIX 2: Belum Bayar Sync (Only L2 unpaid)")
    
    try:
        response = requests.get(f"{BASE_URL}/public/summary", timeout=10)
        if response.status_code != 200:
            print_test("GET /api/public/summary", False, f"Status: {response.status_code}")
            return False
        
        data = response.json()
        belum_bayar = data.get("belum_bayar", [])
        belum_bayar_count = data.get("belum_bayar_count", 0)
        total_blok = data.get("total_blok", 0)
        
        # Expected: only L2 should be unpaid
        expected_belum = ["L2"]
        
        # Test 1: belum_bayar array
        matches_expected = belum_bayar == expected_belum
        print_test("belum_bayar array equals ['L2']", matches_expected,
                  f"Expected: {expected_belum}, Got: {belum_bayar}")
        
        # Test 2: belum_bayar_count
        count_correct = belum_bayar_count == 1
        print_test("belum_bayar_count equals 1", count_correct,
                  f"Expected: 1, Got: {belum_bayar_count}")
        
        # Test 3: total_blok
        total_correct = total_blok == 78
        print_test("total_blok equals 78", total_correct,
                  f"Expected: 78, Got: {total_blok}")
        
        # Additional info: Show kas data
        kas = data.get("kas", {})
        print(f"\n     ℹ️  Kas Info:")
        print(f"         Pemasukan: Rp {kas.get('pemasukan', 0):,}")
        print(f"         Pengeluaran: Rp {kas.get('pengeluaran', 0):,}")
        print(f"         Saldo Akhir: Rp {kas.get('saldoAkhir', 0):,}")
        
        return matches_expected and count_correct and total_correct
        
    except Exception as e:
        print_test("Bug 2 Test Execution", False, f"Error: {e}")
        return False

def test_bug_3_kontak_pos_satpam():
    """Bug 3: posSatpamPhone should be from kontak collection."""
    print_section("BUG FIX 3: Kontak Pos Satpam from Kontak Collection")
    
    try:
        # First, check kontak collection for Satpam entry
        kontak_response = requests.get(f"{BASE_URL}/kontak", timeout=10)
        if kontak_response.status_code != 200:
            print_test("GET /api/kontak", False, f"Status: {kontak_response.status_code}")
            return False
        
        kontak_list = kontak_response.json()
        satpam_kontak = None
        for k in kontak_list:
            nama = k.get("nama", "").lower()
            kategori = k.get("kategori", "").lower()
            if "satpam" in nama or "satpam" in kategori or "keamanan" in kategori:
                satpam_kontak = k
                break
        
        if satpam_kontak:
            print_test("Found Satpam contact in kontak collection", True,
                      f"Name: {satpam_kontak.get('nama')}, Nomor: {satpam_kontak.get('nomor')}")
            expected_phone = satpam_kontak.get("nomor")
        else:
            print_test("Found Satpam contact in kontak collection", False,
                      "No Satpam contact found")
            expected_phone = None
        
        # Now check public/summary
        summary_response = requests.get(f"{BASE_URL}/public/summary", timeout=10)
        if summary_response.status_code != 200:
            print_test("GET /api/public/summary", False, f"Status: {summary_response.status_code}")
            return False
        
        data = summary_response.json()
        settings = data.get("settings", {})
        pos_satpam_phone = settings.get("posSatpamPhone")
        
        # Test 1: Field exists and is not null
        exists = pos_satpam_phone is not None
        print_test("settings.posSatpamPhone is not null", exists,
                  f"Value: {pos_satpam_phone}")
        
        # Test 2: Looks like a phone number (contains digits)
        is_phone_format = False
        if pos_satpam_phone:
            is_phone_format = any(c.isdigit() for c in str(pos_satpam_phone))
        print_test("settings.posSatpamPhone looks like phone number", is_phone_format,
                  f"Contains digits: {is_phone_format}")
        
        # Test 3: Matches expected from kontak collection
        matches_kontak = False
        if expected_phone and pos_satpam_phone:
            matches_kontak = pos_satpam_phone == expected_phone
            print_test("settings.posSatpamPhone matches kontak collection", matches_kontak,
                      f"Expected: {expected_phone}, Got: {pos_satpam_phone}")
        
        return exists and is_phone_format and (matches_kontak if expected_phone else True)
        
    except Exception as e:
        print_test("Bug 3 Test Execution", False, f"Error: {e}")
        return False

def test_regression_checks():
    """Regression checks: Verify other endpoints still work."""
    print_section("REGRESSION CHECKS")
    
    all_passed = True
    
    # Test 1: GET /api/blok → 78 items
    try:
        response = requests.get(f"{BASE_URL}/blok", timeout=10)
        blok_count = len(response.json()) if response.status_code == 200 else 0
        blok_ok = response.status_code == 200 and blok_count == 78
        print_test("GET /api/blok returns 78 items", blok_ok,
                  f"Status: {response.status_code}, Count: {blok_count}")
        if not blok_ok:
            all_passed = False
    except Exception as e:
        print_test("GET /api/blok", False, f"Error: {e}")
        all_passed = False
    
    # Test 2: GET /api/satpam/personel → 6 items
    try:
        response = requests.get(f"{BASE_URL}/satpam/personel", timeout=10)
        personel_count = len(response.json()) if response.status_code == 200 else 0
        personel_ok = response.status_code == 200 and personel_count == 6
        print_test("GET /api/satpam/personel returns 6 items", personel_ok,
                  f"Status: {response.status_code}, Count: {personel_count}")
        if not personel_ok:
            all_passed = False
    except Exception as e:
        print_test("GET /api/satpam/personel", False, f"Error: {e}")
        all_passed = False
    
    # Test 3: GET /api/kas/chart?bulan=2026-08 → array with categories
    try:
        response = requests.get(f"{BASE_URL}/kas/chart?bulan=2026-08", timeout=10)
        chart_data = response.json() if response.status_code == 200 else []
        has_categories = len(chart_data) > 0 and all("kategori" in item and "masuk" in item and "keluar" in item for item in chart_data)
        print_test("GET /api/kas/chart?bulan=2026-08 returns categories", has_categories,
                  f"Status: {response.status_code}, Categories: {len(chart_data)}")
        if not has_categories:
            all_passed = False
    except Exception as e:
        print_test("GET /api/kas/chart?bulan=2026-08", False, f"Error: {e}")
        all_passed = False
    
    # Test 4: GET /api/iuran without token → 401
    try:
        response = requests.get(f"{BASE_URL}/iuran", timeout=10)
        iuran_protected = response.status_code == 401
        print_test("GET /api/iuran without token returns 401", iuran_protected,
                  f"Status: {response.status_code}")
        if not iuran_protected:
            all_passed = False
    except Exception as e:
        print_test("GET /api/iuran without token", False, f"Error: {e}")
        all_passed = False
    
    # Test 5: GET /api/kas without token → 401
    try:
        response = requests.get(f"{BASE_URL}/kas", timeout=10)
        kas_protected = response.status_code == 401
        print_test("GET /api/kas without token returns 401", kas_protected,
                  f"Status: {response.status_code}")
        if not kas_protected:
            all_passed = False
    except Exception as e:
        print_test("GET /api/kas without token", False, f"Error: {e}")
        all_passed = False
    
    # Test 6: No 5xx errors on any endpoint
    print("\n     ℹ️  Checking for 5xx errors on various endpoints...")
    endpoints_to_check = [
        "/", "/public/summary", "/blok", "/satpam/personel", 
        "/kas/chart?bulan=2026-08", "/pengumuman", "/kegiatan",
        "/galeri", "/umkm", "/kontak", "/settings"
    ]
    
    no_5xx = True
    for endpoint in endpoints_to_check:
        try:
            response = requests.get(f"{BASE_URL}{endpoint}", timeout=10)
            if response.status_code >= 500:
                print_test(f"No 5xx on {endpoint}", False, f"Status: {response.status_code}")
                no_5xx = False
                all_passed = False
        except Exception as e:
            print_test(f"No 5xx on {endpoint}", False, f"Error: {e}")
            no_5xx = False
            all_passed = False
    
    if no_5xx:
        print_test("No 5xx errors on any endpoint", True, "All endpoints returned < 500")
    
    return all_passed

def main():
    """Run all bug fix verification tests."""
    print("\n" + "="*80)
    print("  BUG FIX VERIFICATION TEST - /api/public/summary")
    print("  Base URL:", BASE_URL)
    print("="*80)
    
    results = {
        "Bug 1 - Realtime Settings": test_bug_1_realtime_settings(),
        "Bug 2 - Belum Bayar Sync": test_bug_2_belum_bayar_sync(),
        "Bug 3 - Kontak Pos Satpam": test_bug_3_kontak_pos_satpam(),
        "Regression Checks": test_regression_checks()
    }
    
    # Summary
    print_section("FINAL SUMMARY")
    total = len(results)
    passed = sum(1 for v in results.values() if v)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    print(f"\n{'='*80}")
    print(f"  TOTAL: {passed}/{total} test categories passed")
    print(f"{'='*80}\n")
    
    # Exit with appropriate code
    sys.exit(0 if passed == total else 1)

if __name__ == "__main__":
    main()
