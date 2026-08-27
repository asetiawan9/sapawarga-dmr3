#!/usr/bin/env python3
"""
Test script for /api/public/summary verification
Requested by user to verify specific fields and regression checks
"""
import requests
import json
import sys

BASE_URL = "https://sapawarga-enhanced.preview.emergentagent.com"

def test_public_summary():
    """Test GET /api/public/summary with specific field verifications"""
    print("\n" + "="*80)
    print("TEST 1: GET /api/public/summary - Detailed Field Verification")
    print("="*80)
    
    url = f"{BASE_URL}/api/public/summary"
    try:
        response = requests.get(url, timeout=10)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code != 200:
            print(f"❌ FAILED: Expected 200, got {response.status_code}")
            print(f"Response: {response.text}")
            return False
        
        data = response.json()
        print(f"\nFull Response Structure:")
        print(json.dumps(data, indent=2, ensure_ascii=False))
        
        # Track all failures
        failures = []
        
        # 1. Check belum_bayar == ["L2"]
        print(f"\n1. Checking belum_bayar == ['L2']")
        belum_bayar = data.get('belum_bayar', [])
        print(f"   Actual: {belum_bayar}")
        if belum_bayar != ["L2"]:
            failures.append(f"belum_bayar: expected ['L2'], got {belum_bayar}")
        else:
            print("   ✅ PASS")
        
        # 2. Check belum_bayar_count == 1
        print(f"\n2. Checking belum_bayar_count == 1")
        belum_bayar_count = data.get('belum_bayar_count', 0)
        print(f"   Actual: {belum_bayar_count}")
        if belum_bayar_count != 1:
            failures.append(f"belum_bayar_count: expected 1, got {belum_bayar_count}")
        else:
            print("   ✅ PASS")
        
        # 3. Check total_blok == 78
        print(f"\n3. Checking total_blok == 78")
        total_blok = data.get('total_blok', 0)
        print(f"   Actual: {total_blok}")
        if total_blok != 78:
            failures.append(f"total_blok: expected 78, got {total_blok}")
        else:
            print("   ✅ PASS")
        
        # 4. Check settings.posSatpamPhone
        print(f"\n4. Checking settings.posSatpamPhone (not null, not '0812-3456-1111')")
        settings = data.get('settings', {})
        pos_phone = settings.get('posSatpamPhone')
        print(f"   Actual: {pos_phone}")
        if pos_phone is None:
            failures.append(f"settings.posSatpamPhone: is null")
        elif pos_phone == "0812-3456-1111":
            failures.append(f"settings.posSatpamPhone: still using default '0812-3456-1111', should be from Kontak Darurat")
        else:
            print("   ✅ PASS")
        
        # 5. Check settings.heroImage
        print(f"\n5. Checking settings.heroImage (exists and non-empty)")
        hero_image = settings.get('heroImage')
        print(f"   Actual: {hero_image}")
        if not hero_image:
            failures.append(f"settings.heroImage: is empty or missing")
        else:
            print("   ✅ PASS")
        
        # 6. Check settings.footerText contains "INDRA ARICA"
        print(f"\n6. Checking settings.footerText contains 'INDRA ARICA'")
        footer_text = settings.get('footerText', '')
        print(f"   Actual: {footer_text}")
        if "INDRA ARICA" not in footer_text:
            failures.append(f"settings.footerText: does not contain 'INDRA ARICA', got '{footer_text}'")
        else:
            print("   ✅ PASS")
        
        # 7. Check settings.bankAccount == "7090123456"
        print(f"\n7. Checking settings.bankAccount == '7090123456'")
        bank_account = settings.get('bankAccount')
        print(f"   Actual: {bank_account}")
        if bank_account != "7090123456":
            failures.append(f"settings.bankAccount: expected '7090123456', got '{bank_account}'")
        else:
            print("   ✅ PASS")
        
        # 8. Check on_duty.personel array has 2 elements
        print(f"\n8. Checking on_duty.personel array has 2 elements")
        on_duty = data.get('on_duty', {})
        personel = on_duty.get('personel', [])
        print(f"   Actual length: {len(personel)}")
        print(f"   Personel: {json.dumps(personel, indent=2, ensure_ascii=False)}")
        if len(personel) != 2:
            failures.append(f"on_duty.personel: expected 2 elements, got {len(personel)}")
        else:
            print("   ✅ PASS")
        
        # 9. Check kas.saldoAkhir > 0
        print(f"\n9. Checking kas.saldoAkhir > 0")
        kas = data.get('kas', {})
        saldo_akhir = kas.get('saldoAkhir', 0)
        print(f"   Actual: {saldo_akhir}")
        if saldo_akhir <= 0:
            failures.append(f"kas.saldoAkhir: expected > 0, got {saldo_akhir}")
        else:
            print("   ✅ PASS")
        
        # Summary
        print("\n" + "="*80)
        if failures:
            print(f"❌ TEST FAILED - {len(failures)} issue(s) found:")
            for i, failure in enumerate(failures, 1):
                print(f"   {i}. {failure}")
            return False
        else:
            print("✅ ALL CHECKS PASSED")
            return True
            
    except Exception as e:
        print(f"❌ EXCEPTION: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_regression_blok():
    """Test GET /api/blok returns 78 items"""
    print("\n" + "="*80)
    print("REGRESSION TEST 1: GET /api/blok → 78 items")
    print("="*80)
    
    url = f"{BASE_URL}/api/blok"
    try:
        response = requests.get(url, timeout=10)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code != 200:
            print(f"❌ FAILED: Expected 200, got {response.status_code}")
            return False
        
        data = response.json()
        count = len(data)
        print(f"Items returned: {count}")
        
        if count != 78:
            print(f"❌ FAILED: Expected 78 items, got {count}")
            return False
        
        print("✅ PASS")
        return True
        
    except Exception as e:
        print(f"❌ EXCEPTION: {str(e)}")
        return False

def test_regression_satpam_personel():
    """Test GET /api/satpam/personel returns 6 items"""
    print("\n" + "="*80)
    print("REGRESSION TEST 2: GET /api/satpam/personel → 6 items")
    print("="*80)
    
    url = f"{BASE_URL}/api/satpam/personel"
    try:
        response = requests.get(url, timeout=10)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code != 200:
            print(f"❌ FAILED: Expected 200, got {response.status_code}")
            return False
        
        data = response.json()
        count = len(data)
        print(f"Items returned: {count}")
        
        if count != 6:
            print(f"❌ FAILED: Expected 6 items, got {count}")
            return False
        
        print("✅ PASS")
        return True
        
    except Exception as e:
        print(f"❌ EXCEPTION: {str(e)}")
        return False

def test_regression_kas_chart():
    """Test GET /api/kas/chart?bulan=2026-08 returns non-empty array"""
    print("\n" + "="*80)
    print("REGRESSION TEST 3: GET /api/kas/chart?bulan=2026-08 → non-empty array")
    print("="*80)
    
    url = f"{BASE_URL}/api/kas/chart?bulan=2026-08"
    try:
        response = requests.get(url, timeout=10)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code != 200:
            print(f"❌ FAILED: Expected 200, got {response.status_code}")
            return False
        
        data = response.json()
        count = len(data)
        print(f"Items returned: {count}")
        
        if count == 0:
            print(f"❌ FAILED: Expected non-empty array, got empty array")
            return False
        
        print("✅ PASS")
        return True
        
    except Exception as e:
        print(f"❌ EXCEPTION: {str(e)}")
        return False

def test_regression_auth_iuran():
    """Test GET /api/iuran without token returns 401"""
    print("\n" + "="*80)
    print("REGRESSION TEST 4: GET /api/iuran without token → 401")
    print("="*80)
    
    url = f"{BASE_URL}/api/iuran"
    try:
        response = requests.get(url, timeout=10)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code != 401:
            print(f"❌ FAILED: Expected 401, got {response.status_code}")
            return False
        
        print("✅ PASS")
        return True
        
    except Exception as e:
        print(f"❌ EXCEPTION: {str(e)}")
        return False

def test_regression_auth_kas():
    """Test GET /api/kas without token returns 401"""
    print("\n" + "="*80)
    print("REGRESSION TEST 5: GET /api/kas without token → 401")
    print("="*80)
    
    url = f"{BASE_URL}/api/kas"
    try:
        response = requests.get(url, timeout=10)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code != 401:
            print(f"❌ FAILED: Expected 401, got {response.status_code}")
            return False
        
        print("✅ PASS")
        return True
        
    except Exception as e:
        print(f"❌ EXCEPTION: {str(e)}")
        return False

def test_no_5xx_errors():
    """Test that no endpoints return 5xx errors"""
    print("\n" + "="*80)
    print("REGRESSION TEST 6: No 5xx errors on any endpoint")
    print("="*80)
    
    endpoints = [
        "/api/",
        "/api/public/summary",
        "/api/blok",
        "/api/satpam/personel",
        "/api/kas/chart?bulan=2026-08",
        "/api/pengumuman",
        "/api/kegiatan",
        "/api/galeri",
        "/api/umkm",
        "/api/kontak",
        "/api/settings"
    ]
    
    failures = []
    for endpoint in endpoints:
        url = f"{BASE_URL}{endpoint}"
        try:
            response = requests.get(url, timeout=10)
            print(f"{endpoint}: {response.status_code}")
            if 500 <= response.status_code < 600:
                failures.append(f"{endpoint} returned {response.status_code}")
        except Exception as e:
            print(f"{endpoint}: EXCEPTION - {str(e)}")
            failures.append(f"{endpoint} raised exception: {str(e)}")
    
    if failures:
        print(f"\n❌ FAILED - {len(failures)} endpoint(s) with 5xx errors:")
        for failure in failures:
            print(f"   - {failure}")
        return False
    
    print("\n✅ PASS - No 5xx errors detected")
    return True

def main():
    print("\n" + "="*80)
    print("SUMMARY VERIFICATION TEST SUITE")
    print("Testing against: " + BASE_URL)
    print("="*80)
    
    results = {
        "Public Summary Detailed Verification": test_public_summary(),
        "Regression: Blok (78 items)": test_regression_blok(),
        "Regression: Satpam Personel (6 items)": test_regression_satpam_personel(),
        "Regression: Kas Chart (non-empty)": test_regression_kas_chart(),
        "Regression: Iuran Auth (401)": test_regression_auth_iuran(),
        "Regression: Kas Auth (401)": test_regression_auth_kas(),
        "Regression: No 5xx Errors": test_no_5xx_errors()
    }
    
    print("\n" + "="*80)
    print("FINAL RESULTS")
    print("="*80)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 ALL TESTS PASSED!")
        sys.exit(0)
    else:
        print(f"\n⚠️  {total - passed} TEST(S) FAILED")
        sys.exit(1)

if __name__ == "__main__":
    main()
