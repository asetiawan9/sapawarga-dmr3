#!/usr/bin/env python3
"""
Auto-Sync Iuran ke Kas Testing Script
Tests the automatic synchronization of iuran payments when kas transactions are created.
"""
import requests
import os
from dotenv import load_dotenv
from pymongo import MongoClient
from passlib.context import CryptContext
import uuid

# Load environment
load_dotenv('/app/backend/.env')
load_dotenv('/app/frontend/.env')

MONGO_URL = os.environ['MONGO_URL']
DB_NAME = os.environ['DB_NAME']
BASE_URL = os.environ.get('REACT_APP_BACKEND_URL', 'http://localhost:8001') + '/api'

print(f"🔧 Configuration:")
print(f"   MongoDB: {MONGO_URL}")
print(f"   Database: {DB_NAME}")
print(f"   Base URL: {BASE_URL}")
print()

# MongoDB setup
client = MongoClient(MONGO_URL)
db = client[DB_NAME]
pwd_ctx = CryptContext(schemes=['bcrypt'])

# Test tracking
tests_passed = 0
tests_failed = 0
test_results = []

def log_test(name, passed, details=""):
    global tests_passed, tests_failed
    status = "✅ PASS" if passed else "❌ FAIL"
    print(f"{status}: {name}")
    if details:
        print(f"   {details}")
    test_results.append({'name': name, 'passed': passed, 'details': details})
    if passed:
        tests_passed += 1
    else:
        tests_failed += 1

print("=" * 80)
print("TEST 1: Setup Test User (super_admin)")
print("=" * 80)

# Create test user
test_user_id = str(uuid.uuid4())
test_email = 'test-autosync@dmr.id'
test_password = 'sync123'
hashed_pw = pwd_ctx.hash(test_password)

result = db.users.update_one(
    {'email': test_email},
    {'$set': {
        'id': test_user_id,
        'name': 'Test Sync',
        'email': test_email,
        'password': hashed_pw,
        'role': 'super_admin',
        'status': 'active',
        'phone': '0',
        'blok': '-',
        'joinedAt': '2026-08-01'
    }},
    upsert=True
)
print(f"✓ Test user created/updated: {test_email}")
print()

print("=" * 80)
print("TEST 2: Get JWT Token")
print("=" * 80)

login_response = requests.post(f"{BASE_URL}/auth/login", json={
    'email': test_email,
    'password': test_password
})

if login_response.status_code == 200:
    token = login_response.json().get('token')
    user_data = login_response.json().get('user')
    log_test("Login with test user", True, f"Token received, role: {user_data.get('role')}")
    headers = {'Authorization': f'Bearer {token}'}
else:
    log_test("Login with test user", False, f"Status: {login_response.status_code}, Response: {login_response.text}")
    print("\n❌ Cannot proceed without token. Exiting.")
    exit(1)

print()

print("=" * 80)
print("TEST 3: Reset Iuran L2 Agustus 2026 to 'belum'")
print("=" * 80)

# Find L2 Agustus 2026 iuran record
iuran_l2_aug = db.iuran.find_one({'blok': 'L2', 'bulan': 'Agustus 2026'})
if not iuran_l2_aug:
    log_test("Find L2 Agustus 2026 iuran", False, "Record not found in database")
    print("\n❌ Cannot proceed without L2 Agustus 2026 record. Exiting.")
    exit(1)

iuran_id = iuran_l2_aug['id']
print(f"✓ Found iuran record: {iuran_id}")

# Reset to belum
reset_response = requests.put(
    f"{BASE_URL}/iuran/{iuran_id}",
    json={'status': 'belum', 'tanggal': '-', 'metode': '-'},
    headers=headers
)

if reset_response.status_code == 200:
    # Verify reset
    iuran_after_reset = db.iuran.find_one({'id': iuran_id})
    if iuran_after_reset['status'] == 'belum':
        log_test("Reset L2 Agustus 2026 to 'belum'", True, f"Status: {iuran_after_reset['status']}, tanggal: {iuran_after_reset.get('tanggal')}")
    else:
        log_test("Reset L2 Agustus 2026 to 'belum'", False, f"Status is {iuran_after_reset['status']}, expected 'belum'")
else:
    log_test("Reset L2 Agustus 2026 to 'belum'", False, f"Status: {reset_response.status_code}, Response: {reset_response.text}")

print()

print("=" * 80)
print("TEST 4: Create Kas Transaction for L2 (Auto-Sync Test)")
print("=" * 80)

kas_tx_data = {
    'tanggal': '2026-08-27',
    'keterangan': 'Titipan K3 - Blok L2',
    'jenis': 'masuk',
    'jumlah': 100000,
    'kategori': 'Iuran K3'
}

kas_response = requests.post(
    f"{BASE_URL}/kas/transaksi",
    json=kas_tx_data,
    headers=headers
)

if kas_response.status_code == 200:
    kas_tx_id = kas_response.json().get('id')
    log_test("Create kas transaction for L2", True, f"Transaction ID: {kas_tx_id}")
else:
    log_test("Create kas transaction for L2", False, f"Status: {kas_response.status_code}, Response: {kas_response.text}")
    kas_tx_id = None

print()

print("=" * 80)
print("TEST 5: Verify Auto-Sync - L2 Agustus 2026 should be 'lunas'")
print("=" * 80)

# Get iuran via API
iuran_response = requests.get(f"{BASE_URL}/iuran", headers=headers)

if iuran_response.status_code == 200:
    iuran_list = iuran_response.json()
    l2_aug_record = next((r for r in iuran_list if r['blok'] == 'L2' and r['bulan'] == 'Agustus 2026'), None)
    
    if l2_aug_record:
        status = l2_aug_record.get('status')
        tanggal = l2_aug_record.get('tanggal')
        metode = l2_aug_record.get('metode')
        
        if status == 'lunas' and tanggal == '2026-08-27' and metode == 'Transfer':
            log_test("Auto-sync L2 Agustus 2026", True, f"Status: {status}, Tanggal: {tanggal}, Metode: {metode}")
        else:
            log_test("Auto-sync L2 Agustus 2026", False, f"Status: {status} (expected 'lunas'), Tanggal: {tanggal} (expected '2026-08-27'), Metode: {metode} (expected 'Transfer')")
    else:
        log_test("Auto-sync L2 Agustus 2026", False, "L2 Agustus 2026 record not found in API response")
else:
    log_test("Auto-sync L2 Agustus 2026", False, f"Failed to get iuran list: {iuran_response.status_code}")

print()

print("=" * 80)
print("TEST 6: Test Range Parsing - J1 (September s.d. November)")
print("=" * 80)

# First, reset J1 Sep, Oct, Nov 2026 to belum
for month in ['September', 'Oktober', 'November']:
    j1_record = db.iuran.find_one({'blok': 'J1', 'bulan': f'{month} 2026'})
    if j1_record:
        db.iuran.update_one(
            {'id': j1_record['id']},
            {'$set': {'status': 'belum', 'tanggal': '-', 'metode': '-'}}
        )
        print(f"✓ Reset J1 {month} 2026 to 'belum'")

# Create kas transaction with range
kas_range_data = {
    'tanggal': '2026-09-01',
    'keterangan': 'Titipan K3 - Blok J1 (September s.d. November)',
    'jenis': 'masuk',
    'jumlah': 450000,
    'kategori': 'Iuran K3'
}

kas_range_response = requests.post(
    f"{BASE_URL}/kas/transaksi",
    json=kas_range_data,
    headers=headers
)

if kas_range_response.status_code == 200:
    kas_range_tx_id = kas_range_response.json().get('id')
    log_test("Create kas transaction for J1 range", True, f"Transaction ID: {kas_range_tx_id}")
    
    # Verify all three months are lunas
    iuran_response = requests.get(f"{BASE_URL}/iuran", headers=headers)
    if iuran_response.status_code == 200:
        iuran_list = iuran_response.json()
        
        all_lunas = True
        for month in ['September', 'Oktober', 'November']:
            j1_record = next((r for r in iuran_list if r['blok'] == 'J1' and r['bulan'] == f'{month} 2026'), None)
            if j1_record:
                if j1_record['status'] == 'lunas':
                    print(f"   ✓ J1 {month} 2026: lunas")
                else:
                    print(f"   ✗ J1 {month} 2026: {j1_record['status']} (expected 'lunas')")
                    all_lunas = False
            else:
                print(f"   ✗ J1 {month} 2026: not found")
                all_lunas = False
        
        log_test("Range parsing J1 Sep-Nov", all_lunas, "All three months should be 'lunas'")
    else:
        log_test("Range parsing J1 Sep-Nov", False, f"Failed to get iuran list: {iuran_response.status_code}")
else:
    log_test("Create kas transaction for J1 range", False, f"Status: {kas_range_response.status_code}, Response: {kas_range_response.text}")

print()

print("=" * 80)
print("TEST 7: Test Bulk Sync - POST /api/iuran/sync-from-kas")
print("=" * 80)

bulk_sync_response = requests.post(
    f"{BASE_URL}/iuran/sync-from-kas",
    headers=headers
)

if bulk_sync_response.status_code == 200:
    result = bulk_sync_response.json()
    processed = result.get('processed', 0)
    
    if processed > 100:
        log_test("Bulk sync from kas", True, f"Processed {processed} transactions (> 100)")
    else:
        log_test("Bulk sync from kas", False, f"Processed {processed} transactions (expected > 100)")
else:
    log_test("Bulk sync from kas", False, f"Status: {bulk_sync_response.status_code}, Response: {bulk_sync_response.text}")

print()

print("=" * 80)
print("TEST 8: Regression Test - Public Summary belum_bayar")
print("=" * 80)

summary_response = requests.get(f"{BASE_URL}/public/summary")

if summary_response.status_code == 200:
    summary = summary_response.json()
    belum_bayar = summary.get('belum_bayar', [])
    belum_bayar_count = len(belum_bayar)
    
    print(f"   belum_bayar: {belum_bayar}")
    print(f"   belum_bayar_count: {belum_bayar_count}")
    
    if belum_bayar_count <= 1:
        log_test("Regression: belum_bayar count", True, f"Count: {belum_bayar_count} (≤ 1)")
    else:
        log_test("Regression: belum_bayar count", False, f"Count: {belum_bayar_count} (expected ≤ 1)")
else:
    log_test("Regression: belum_bayar count", False, f"Status: {summary_response.status_code}")

print()

print("=" * 80)
print("TEST 9: Cleanup")
print("=" * 80)

# Delete test kas transactions
if kas_tx_id:
    db.kas_tx.delete_one({'id': kas_tx_id})
    print(f"✓ Deleted kas transaction: {kas_tx_id}")

if 'kas_range_tx_id' in locals() and kas_range_tx_id:
    db.kas_tx.delete_one({'id': kas_range_tx_id})
    print(f"✓ Deleted kas transaction: {kas_range_tx_id}")

# Delete test user
db.users.delete_one({'email': test_email})
print(f"✓ Deleted test user: {test_email}")

# Reset test iuran records back to original state
db.iuran.update_one(
    {'blok': 'L2', 'bulan': 'Agustus 2026'},
    {'$set': {'status': 'belum', 'tanggal': '-', 'metode': '-'}}
)
print(f"✓ Reset L2 Agustus 2026 to original state")

for month in ['September', 'Oktober', 'November']:
    db.iuran.update_one(
        {'blok': 'J1', 'bulan': f'{month} 2026'},
        {'$set': {'status': 'belum', 'tanggal': '-', 'metode': '-'}}
    )
print(f"✓ Reset J1 Sep-Nov 2026 to original state")

print()

print("=" * 80)
print("FINAL RESULTS")
print("=" * 80)
print(f"✅ Tests Passed: {tests_passed}")
print(f"❌ Tests Failed: {tests_failed}")
print(f"📊 Success Rate: {tests_passed}/{tests_passed + tests_failed} ({100 * tests_passed / (tests_passed + tests_failed):.1f}%)")
print()

if tests_failed > 0:
    print("FAILED TESTS:")
    for result in test_results:
        if not result['passed']:
            print(f"  ❌ {result['name']}")
            if result['details']:
                print(f"     {result['details']}")
    print()
    exit(1)
else:
    print("🎉 ALL TESTS PASSED!")
    exit(0)
