#!/usr/bin/env python3
"""
Comprehensive Backend API Test for WARGA RT DMR
Tests all endpoints as specified in the review request
"""

import requests
import json
from typing import Dict, Optional

# Base URL from frontend/.env
BASE_URL = "https://sapawarga-enhanced.preview.emergentagent.com/api"

# Test credentials from seed_data.py
SUPER_ADMIN = {"email": "superadmin@dmr.id", "password": "admin123"}
ADMIN = {"email": "ketua@dmr.id", "password": "ketua123"}
WARGA = {"email": "budi@dmr.id", "password": "warga123"}
PENDING_USER = {"email": "nia@dmr.id", "password": "warga123"}

# Global tokens storage
tokens = {}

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
    print(f"\n{Colors.BLUE}{'='*60}{Colors.RESET}")
    print(f"{Colors.BLUE}{title}{Colors.RESET}")
    print(f"{Colors.BLUE}{'='*60}{Colors.RESET}")

def test_health():
    """Test 1: Health endpoint"""
    print_section("1. HEALTH CHECK")
    try:
        resp = requests.get(f"{BASE_URL}/", timeout=10)
        data = resp.json()
        
        passed = (
            resp.status_code == 200 and
            "message" in data and
            "status" in data
        )
        
        details = f"Status: {resp.status_code}, Response: {json.dumps(data)}"
        print_test("GET /api/", passed, details)
        return passed
    except Exception as e:
        print_test("GET /api/", False, f"Error: {str(e)}")
        return False

def test_auth_flow():
    """Test 2: Authentication flow"""
    print_section("2. AUTHENTICATION FLOW")
    results = []
    
    # 2.1: Login as super_admin
    try:
        resp = requests.post(f"{BASE_URL}/auth/login", json=SUPER_ADMIN, timeout=10)
        data = resp.json()
        
        passed = (
            resp.status_code == 200 and
            "token" in data and
            "user" in data and
            data["user"]["role"] == "super_admin"
        )
        
        if passed:
            tokens["super_admin"] = data["token"]
        
        details = f"Status: {resp.status_code}, Role: {data.get('user', {}).get('role', 'N/A')}"
        print_test("POST /api/auth/login (super_admin)", passed, details)
        results.append(passed)
    except Exception as e:
        print_test("POST /api/auth/login (super_admin)", False, f"Error: {str(e)}")
        results.append(False)
    
    # 2.2: Login with wrong password
    try:
        wrong_creds = {"email": "superadmin@dmr.id", "password": "wrongpassword"}
        resp = requests.post(f"{BASE_URL}/auth/login", json=wrong_creds, timeout=10)
        
        passed = resp.status_code == 401
        details = f"Status: {resp.status_code}"
        print_test("POST /api/auth/login (wrong password) → 401", passed, details)
        results.append(passed)
    except Exception as e:
        print_test("POST /api/auth/login (wrong password)", False, f"Error: {str(e)}")
        results.append(False)
    
    # 2.3: GET /auth/me with token
    try:
        headers = {"Authorization": f"Bearer {tokens.get('super_admin', '')}"}
        resp = requests.get(f"{BASE_URL}/auth/me", headers=headers, timeout=10)
        data = resp.json()
        
        passed = resp.status_code == 200 and "email" in data
        details = f"Status: {resp.status_code}, Email: {data.get('email', 'N/A')}"
        print_test("GET /api/auth/me (with token)", passed, details)
        results.append(passed)
    except Exception as e:
        print_test("GET /api/auth/me (with token)", False, f"Error: {str(e)}")
        results.append(False)
    
    # 2.4: GET /auth/me without token
    try:
        resp = requests.get(f"{BASE_URL}/auth/me", timeout=10)
        
        passed = resp.status_code == 401
        details = f"Status: {resp.status_code}"
        print_test("GET /api/auth/me (without token) → 401", passed, details)
        results.append(passed)
    except Exception as e:
        print_test("GET /api/auth/me (without token)", False, f"Error: {str(e)}")
        results.append(False)
    
    # 2.5: Login as warga
    try:
        resp = requests.post(f"{BASE_URL}/auth/login", json=WARGA, timeout=10)
        data = resp.json()
        
        passed = (
            resp.status_code == 200 and
            "token" in data and
            data["user"]["role"] == "warga"
        )
        
        if passed:
            tokens["warga"] = data["token"]
        
        details = f"Status: {resp.status_code}, Role: {data.get('user', {}).get('role', 'N/A')}"
        print_test("POST /api/auth/login (warga)", passed, details)
        results.append(passed)
    except Exception as e:
        print_test("POST /api/auth/login (warga)", False, f"Error: {str(e)}")
        results.append(False)
    
    # 2.6: Login as pending user (should fail with 403)
    try:
        resp = requests.post(f"{BASE_URL}/auth/login", json=PENDING_USER, timeout=10)
        
        passed = resp.status_code == 403
        details = f"Status: {resp.status_code}"
        print_test("POST /api/auth/login (pending user) → 403", passed, details)
        results.append(passed)
    except Exception as e:
        print_test("POST /api/auth/login (pending user)", False, f"Error: {str(e)}")
        results.append(False)
    
    return all(results)

def test_users_crud():
    """Test 3: Users CRUD (super_admin only)"""
    print_section("3. USERS CRUD (super_admin only)")
    results = []
    created_user_id = None
    
    headers_admin = {"Authorization": f"Bearer {tokens.get('super_admin', '')}"}
    headers_warga = {"Authorization": f"Bearer {tokens.get('warga', '')}"}
    
    # 3.1: GET /users with super_admin token
    try:
        resp = requests.get(f"{BASE_URL}/users", headers=headers_admin, timeout=10)
        data = resp.json()
        
        passed = resp.status_code == 200 and isinstance(data, list)
        details = f"Status: {resp.status_code}, Users count: {len(data) if isinstance(data, list) else 'N/A'}"
        print_test("GET /api/users (super_admin)", passed, details)
        results.append(passed)
    except Exception as e:
        print_test("GET /api/users (super_admin)", False, f"Error: {str(e)}")
        results.append(False)
    
    # 3.2: POST /users - create new warga
    try:
        new_user = {
            "name": "Test Warga Baru",
            "email": f"testwarga{requests.utils.quote('test')}@dmr.id",
            "password": "test123",
            "role": "warga",
            "phone": "081234567999",
            "blok": "D-01",
            "status": "active"
        }
        resp = requests.post(f"{BASE_URL}/users", json=new_user, headers=headers_admin, timeout=10)
        data = resp.json()
        
        passed = resp.status_code == 200 and "id" in data
        
        if passed:
            created_user_id = data["id"]
        
        details = f"Status: {resp.status_code}, Created ID: {data.get('id', 'N/A')}"
        print_test("POST /api/users (create warga)", passed, details)
        results.append(passed)
    except Exception as e:
        print_test("POST /api/users (create warga)", False, f"Error: {str(e)}")
        results.append(False)
    
    # 3.3: PUT /users/{id} - update phone
    if created_user_id:
        try:
            update_data = {"phone": "081999888777"}
            resp = requests.put(f"{BASE_URL}/users/{created_user_id}", json=update_data, headers=headers_admin, timeout=10)
            data = resp.json()
            
            passed = resp.status_code == 200 and data.get("phone") == "081999888777"
            details = f"Status: {resp.status_code}, Updated phone: {data.get('phone', 'N/A')}"
            print_test("PUT /api/users/{id} (update phone)", passed, details)
            results.append(passed)
        except Exception as e:
            print_test("PUT /api/users/{id} (update phone)", False, f"Error: {str(e)}")
            results.append(False)
    
    # 3.4: POST /users as warga (should fail with 403)
    try:
        new_user = {
            "name": "Unauthorized User",
            "email": "unauthorized@dmr.id",
            "password": "test123",
            "role": "warga"
        }
        resp = requests.post(f"{BASE_URL}/users", json=new_user, headers=headers_warga, timeout=10)
        
        passed = resp.status_code == 403
        details = f"Status: {resp.status_code}"
        print_test("POST /api/users (as warga) → 403", passed, details)
        results.append(passed)
    except Exception as e:
        print_test("POST /api/users (as warga)", False, f"Error: {str(e)}")
        results.append(False)
    
    # 3.5: DELETE /users/{id}
    if created_user_id:
        try:
            resp = requests.delete(f"{BASE_URL}/users/{created_user_id}", headers=headers_admin, timeout=10)
            data = resp.json()
            
            passed = resp.status_code == 200 and data.get("ok") == True
            details = f"Status: {resp.status_code}, Response: {json.dumps(data)}"
            print_test("DELETE /api/users/{id}", passed, details)
            results.append(passed)
        except Exception as e:
            print_test("DELETE /api/users/{id}", False, f"Error: {str(e)}")
            results.append(False)
    
    return all(results)

def test_settings():
    """Test 4: Settings"""
    print_section("4. SETTINGS")
    results = []
    
    headers_admin = {"Authorization": f"Bearer {tokens.get('super_admin', '')}"}
    headers_warga = {"Authorization": f"Bearer {tokens.get('warga', '')}"}
    
    # 4.1: GET /settings
    try:
        resp = requests.get(f"{BASE_URL}/settings", timeout=10)
        data = resp.json()
        
        passed = resp.status_code == 200 and isinstance(data, dict)
        details = f"Status: {resp.status_code}, Has primary: {'primary' in data}"
        print_test("GET /api/settings", passed, details)
        results.append(passed)
    except Exception as e:
        print_test("GET /api/settings", False, f"Error: {str(e)}")
        results.append(False)
    
    # 4.2: PUT /settings with super_admin
    try:
        update_data = {"primary": "#123456"}
        resp = requests.put(f"{BASE_URL}/settings", json=update_data, headers=headers_admin, timeout=10)
        data = resp.json()
        
        passed = resp.status_code == 200 and data.get("primary") == "#123456"
        details = f"Status: {resp.status_code}, Primary: {data.get('primary', 'N/A')}"
        print_test("PUT /api/settings (super_admin)", passed, details)
        results.append(passed)
    except Exception as e:
        print_test("PUT /api/settings (super_admin)", False, f"Error: {str(e)}")
        results.append(False)
    
    # 4.3: PUT /settings as warga (should fail with 403)
    try:
        update_data = {"primary": "#999999"}
        resp = requests.put(f"{BASE_URL}/settings", json=update_data, headers=headers_warga, timeout=10)
        
        passed = resp.status_code == 403
        details = f"Status: {resp.status_code}"
        print_test("PUT /api/settings (as warga) → 403", passed, details)
        results.append(passed)
    except Exception as e:
        print_test("PUT /api/settings (as warga)", False, f"Error: {str(e)}")
        results.append(False)
    
    return all(results)

def test_pengumuman():
    """Test 5: Pengumuman"""
    print_section("5. PENGUMUMAN")
    results = []
    created_id = None
    
    headers_admin = {"Authorization": f"Bearer {tokens.get('super_admin', '')}"}
    headers_warga = {"Authorization": f"Bearer {tokens.get('warga', '')}"}
    
    # 5.1: GET /pengumuman
    try:
        resp = requests.get(f"{BASE_URL}/pengumuman", timeout=10)
        data = resp.json()
        
        passed = resp.status_code == 200 and isinstance(data, list)
        details = f"Status: {resp.status_code}, Count: {len(data) if isinstance(data, list) else 'N/A'}"
        print_test("GET /api/pengumuman", passed, details)
        results.append(passed)
    except Exception as e:
        print_test("GET /api/pengumuman", False, f"Error: {str(e)}")
        results.append(False)
    
    # 5.2: POST /pengumuman as admin
    try:
        new_pengumuman = {
            "title": "Test Pengumuman API",
            "category": "Info",
            "body": "Ini adalah pengumuman test dari API testing",
            "pinned": False
        }
        resp = requests.post(f"{BASE_URL}/pengumuman", json=new_pengumuman, headers=headers_admin, timeout=10)
        data = resp.json()
        
        passed = resp.status_code == 200 and "id" in data
        
        if passed:
            created_id = data["id"]
        
        details = f"Status: {resp.status_code}, Created ID: {data.get('id', 'N/A')}"
        print_test("POST /api/pengumuman (admin)", passed, details)
        results.append(passed)
    except Exception as e:
        print_test("POST /api/pengumuman (admin)", False, f"Error: {str(e)}")
        results.append(False)
    
    # 5.3: POST /pengumuman as warga (should fail with 403)
    try:
        new_pengumuman = {
            "title": "Unauthorized Pengumuman",
            "category": "Info",
            "body": "This should fail"
        }
        resp = requests.post(f"{BASE_URL}/pengumuman", json=new_pengumuman, headers=headers_warga, timeout=10)
        
        passed = resp.status_code == 403
        details = f"Status: {resp.status_code}"
        print_test("POST /api/pengumuman (as warga) → 403", passed, details)
        results.append(passed)
    except Exception as e:
        print_test("POST /api/pengumuman (as warga)", False, f"Error: {str(e)}")
        results.append(False)
    
    # 5.4: DELETE /pengumuman/{id}
    if created_id:
        try:
            resp = requests.delete(f"{BASE_URL}/pengumuman/{created_id}", headers=headers_admin, timeout=10)
            data = resp.json()
            
            passed = resp.status_code == 200 and data.get("ok") == True
            details = f"Status: {resp.status_code}, Response: {json.dumps(data)}"
            print_test("DELETE /api/pengumuman/{id}", passed, details)
            results.append(passed)
        except Exception as e:
            print_test("DELETE /api/pengumuman/{id}", False, f"Error: {str(e)}")
            results.append(False)
    
    return all(results)

def test_iuran():
    """Test 6: Iuran"""
    print_section("6. IURAN")
    results = []
    
    headers_admin = {"Authorization": f"Bearer {tokens.get('super_admin', '')}"}
    headers_warga = {"Authorization": f"Bearer {tokens.get('warga', '')}"}
    
    # 6.1: GET /iuran with auth
    try:
        resp = requests.get(f"{BASE_URL}/iuran", headers=headers_warga, timeout=10)
        data = resp.json()
        
        passed = resp.status_code == 200 and isinstance(data, list)
        details = f"Status: {resp.status_code}, Count: {len(data) if isinstance(data, list) else 'N/A'}"
        print_test("GET /api/iuran (with auth)", passed, details)
        results.append(passed)
    except Exception as e:
        print_test("GET /api/iuran", False, f"Error: {str(e)}")
        results.append(False)
    
    # 6.2: PUT /iuran/{id} - update status
    try:
        # First get an iuran to update
        resp = requests.get(f"{BASE_URL}/iuran", headers=headers_admin, timeout=10)
        iuran_list = resp.json()
        
        if iuran_list and len(iuran_list) > 0:
            iuran_id = iuran_list[0]["id"]
            update_data = {"status": "lunas", "tanggal": "2025-07-22", "metode": "Test"}
            
            resp = requests.put(f"{BASE_URL}/iuran/{iuran_id}", json=update_data, headers=headers_admin, timeout=10)
            data = resp.json()
            
            passed = resp.status_code == 200 and data.get("status") == "lunas"
            details = f"Status: {resp.status_code}, Updated status: {data.get('status', 'N/A')}"
            print_test("PUT /api/iuran/{id} (update status)", passed, details)
            results.append(passed)
        else:
            print_test("PUT /api/iuran/{id}", False, "No iuran found to update")
            results.append(False)
    except Exception as e:
        print_test("PUT /api/iuran/{id}", False, f"Error: {str(e)}")
        results.append(False)
    
    return all(results)

def test_kas():
    """Test 7: Kas"""
    print_section("7. KAS")
    results = []
    
    headers_admin = {"Authorization": f"Bearer {tokens.get('super_admin', '')}"}
    headers_warga = {"Authorization": f"Bearer {tokens.get('warga', '')}"}
    
    # 7.1: GET /kas
    try:
        resp = requests.get(f"{BASE_URL}/kas", headers=headers_warga, timeout=10)
        data = resp.json()
        
        passed = (
            resp.status_code == 200 and
            "saldoAwal" in data and
            "pemasukan" in data and
            "pengeluaran" in data and
            "saldoAkhir" in data and
            "transaksi" in data
        )
        
        details = f"Status: {resp.status_code}, Saldo Akhir: {data.get('saldoAkhir', 'N/A')}"
        print_test("GET /api/kas", passed, details)
        results.append(passed)
    except Exception as e:
        print_test("GET /api/kas", False, f"Error: {str(e)}")
        results.append(False)
    
    # 7.2: POST /kas/transaksi as admin
    try:
        new_tx = {
            "tanggal": "2025-07-22",
            "keterangan": "Test transaksi API",
            "jenis": "masuk",
            "jumlah": 100000
        }
        resp = requests.post(f"{BASE_URL}/kas/transaksi", json=new_tx, headers=headers_admin, timeout=10)
        data = resp.json()
        
        passed = resp.status_code == 200 and "id" in data
        details = f"Status: {resp.status_code}, Created ID: {data.get('id', 'N/A')}"
        print_test("POST /api/kas/transaksi (admin)", passed, details)
        results.append(passed)
    except Exception as e:
        print_test("POST /api/kas/transaksi", False, f"Error: {str(e)}")
        results.append(False)
    
    return all(results)

def test_laporan():
    """Test 8: Laporan"""
    print_section("8. LAPORAN")
    results = []
    created_id = None
    
    headers_admin = {"Authorization": f"Bearer {tokens.get('super_admin', '')}"}
    headers_warga = {"Authorization": f"Bearer {tokens.get('warga', '')}"}
    
    # 8.1: POST /laporan as warga
    try:
        new_laporan = {
            "title": "Test Laporan API",
            "category": "Infrastruktur",
            "deskripsi": "Ini adalah laporan test dari API testing"
        }
        resp = requests.post(f"{BASE_URL}/laporan", json=new_laporan, headers=headers_warga, timeout=10)
        data = resp.json()
        
        passed = resp.status_code == 200 and "id" in data and data.get("status") == "baru"
        
        if passed:
            created_id = data["id"]
        
        details = f"Status: {resp.status_code}, Created ID: {data.get('id', 'N/A')}, Status: {data.get('status', 'N/A')}"
        print_test("POST /api/laporan (warga, status=baru)", passed, details)
        results.append(passed)
    except Exception as e:
        print_test("POST /api/laporan", False, f"Error: {str(e)}")
        results.append(False)
    
    # 8.2: PUT /laporan/{id} as admin
    if created_id:
        try:
            update_data = {"status": "proses"}
            resp = requests.put(f"{BASE_URL}/laporan/{created_id}", json=update_data, headers=headers_admin, timeout=10)
            data = resp.json()
            
            passed = resp.status_code == 200 and data.get("status") == "proses"
            details = f"Status: {resp.status_code}, Updated status: {data.get('status', 'N/A')}"
            print_test("PUT /api/laporan/{id} (admin change status)", passed, details)
            results.append(passed)
        except Exception as e:
            print_test("PUT /api/laporan/{id}", False, f"Error: {str(e)}")
            results.append(False)
    
    return all(results)

def test_surat():
    """Test 9: Surat"""
    print_section("9. SURAT")
    results = []
    created_id = None
    
    headers_admin = {"Authorization": f"Bearer {tokens.get('super_admin', '')}"}
    headers_warga = {"Authorization": f"Bearer {tokens.get('warga', '')}"}
    
    # 9.1: POST /surat as warga
    try:
        new_surat = {
            "jenis": "Surat Keterangan Test",
            "keperluan": "Testing API endpoint"
        }
        resp = requests.post(f"{BASE_URL}/surat", json=new_surat, headers=headers_warga, timeout=10)
        data = resp.json()
        
        passed = resp.status_code == 200 and "id" in data
        
        if passed:
            created_id = data["id"]
        
        details = f"Status: {resp.status_code}, Created ID: {data.get('id', 'N/A')}"
        print_test("POST /api/surat (warga)", passed, details)
        results.append(passed)
    except Exception as e:
        print_test("POST /api/surat", False, f"Error: {str(e)}")
        results.append(False)
    
    # 9.2: PUT /surat/{id} as admin
    if created_id:
        try:
            update_data = {"status": "disetujui"}
            resp = requests.put(f"{BASE_URL}/surat/{created_id}", json=update_data, headers=headers_admin, timeout=10)
            data = resp.json()
            
            passed = resp.status_code == 200 and data.get("status") == "disetujui"
            details = f"Status: {resp.status_code}, Updated status: {data.get('status', 'N/A')}"
            print_test("PUT /api/surat/{id} (admin)", passed, details)
            results.append(passed)
        except Exception as e:
            print_test("PUT /api/surat/{id}", False, f"Error: {str(e)}")
            results.append(False)
    
    return all(results)

def test_public_endpoints():
    """Test 10: Kegiatan, Galeri, UMKM, Kontak (public GET)"""
    print_section("10. PUBLIC ENDPOINTS (No Auth Required)")
    results = []
    
    endpoints = ["kegiatan", "galeri", "umkm", "kontak"]
    
    for endpoint in endpoints:
        try:
            resp = requests.get(f"{BASE_URL}/{endpoint}", timeout=10)
            data = resp.json()
            
            passed = resp.status_code == 200 and isinstance(data, list)
            details = f"Status: {resp.status_code}, Count: {len(data) if isinstance(data, list) else 'N/A'}"
            print_test(f"GET /api/{endpoint}", passed, details)
            results.append(passed)
        except Exception as e:
            print_test(f"GET /api/{endpoint}", False, f"Error: {str(e)}")
            results.append(False)
    
    return all(results)

def main():
    print(f"\n{Colors.YELLOW}{'='*60}{Colors.RESET}")
    print(f"{Colors.YELLOW}WARGA RT DMR Backend API Test Suite{Colors.RESET}")
    print(f"{Colors.YELLOW}Base URL: {BASE_URL}{Colors.RESET}")
    print(f"{Colors.YELLOW}{'='*60}{Colors.RESET}")
    
    results = {}
    
    # Run all tests
    results["Health"] = test_health()
    results["Auth Flow"] = test_auth_flow()
    results["Users CRUD"] = test_users_crud()
    results["Settings"] = test_settings()
    results["Pengumuman"] = test_pengumuman()
    results["Iuran"] = test_iuran()
    results["Kas"] = test_kas()
    results["Laporan"] = test_laporan()
    results["Surat"] = test_surat()
    results["Public Endpoints"] = test_public_endpoints()
    
    # Summary
    print_section("TEST SUMMARY")
    total = len(results)
    passed = sum(1 for v in results.values() if v)
    failed = total - passed
    
    for test_name, result in results.items():
        status = f"{Colors.GREEN}✓ PASS{Colors.RESET}" if result else f"{Colors.RED}✗ FAIL{Colors.RESET}"
        print(f"{status} | {test_name}")
    
    print(f"\n{Colors.BLUE}{'='*60}{Colors.RESET}")
    print(f"{Colors.GREEN}Passed: {passed}/{total}{Colors.RESET}")
    print(f"{Colors.RED}Failed: {failed}/{total}{Colors.RESET}")
    print(f"{Colors.BLUE}{'='*60}{Colors.RESET}\n")
    
    return failed == 0

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
