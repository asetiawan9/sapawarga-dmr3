from fastapi import FastAPI, APIRouter, HTTPException, Depends, Header, Response, Cookie, UploadFile, File, Query
from fastapi.responses import StreamingResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
from passlib.context import CryptContext
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional, Literal
from datetime import datetime, timedelta, timezone
from pathlib import Path
import os, uuid, jwt, logging

from seed_data import SEED_USERS, SEED_SETTINGS, SEED_PENGUMUMAN, SEED_KAS, SEED_LAPORAN, SEED_KEGIATAN, SEED_GALERI, SEED_KONTAK, SEED_SURAT, SEED_UMKM, BLOK_MASTER, build_iuran_records, SATPAM_GROUPS, build_jadwal_satpam, SEED_SATPAM_PERSONEL
def now_utc():
    return datetime.now(timezone.utc)
from storage import init_storage, put_object, get_object, guess_content_type, APP_NAME as STORAGE_APP_NAME
import io

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

MONGO_URL = os.environ['MONGO_URL']
DB_NAME = os.environ['DB_NAME']
JWT_SECRET = os.environ.get('JWT_SECRET', 'dmr-warga-secret-key-change-in-prod-2025')
JWT_ALGO = 'HS256'
JWT_EXPIRE_HOURS = 24 * 7

# Auth cookie config (httpOnly for XSS mitigation)
AUTH_COOKIE = 'dmr_access'
COOKIE_MAX_AGE = JWT_EXPIRE_HOURS * 3600
# SameSite=Lax works because frontend & backend share the same host via ingress
COOKIE_SAMESITE = 'lax'
COOKIE_SECURE = True

# Allowed origins for CORS with credentials — must be explicit, not '*'
_cors_env = os.environ.get('CORS_ORIGINS', '*')
if _cors_env == '*':
    # Fall back to allow_origin_regex to accept any https origin while
    # still permitting credentials (browser sends specific origin back).
    ALLOWED_ORIGINS: List[str] = []
    ALLOWED_ORIGIN_REGEX: Optional[str] = r'https?://.*'
else:
    ALLOWED_ORIGINS = [o.strip() for o in _cors_env.split(',') if o.strip()]
    ALLOWED_ORIGIN_REGEX = None

client = AsyncIOMotorClient(MONGO_URL)
db = client[DB_NAME]

pwd_ctx = CryptContext(schemes=['bcrypt'], deprecated='auto')
app = FastAPI(title='WARGA RT DMR API')
api = APIRouter(prefix='/api')
security = HTTPBearer(auto_error=False)
logger = logging.getLogger('dmr')
logging.basicConfig(level=logging.INFO)

# ---------- Models ----------
class LoginIn(BaseModel):
    email: str
    password: str

class UserOut(BaseModel):
    id: str
    name: str
    email: str
    role: str
    phone: str = ''
    blok: str = ''
    status: str = 'active'
    joinedAt: str = ''

class UserIn(BaseModel):
    name: str
    email: str
    password: str
    role: str = 'warga'
    phone: str = ''
    blok: str = ''
    status: str = 'active'

class UserPatch(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    password: Optional[str] = None
    role: Optional[str] = None
    phone: Optional[str] = None
    blok: Optional[str] = None
    status: Optional[str] = None

class SettingsIn(BaseModel):
    primary: Optional[str] = None
    primaryDark: Optional[str] = None
    accent: Optional[str] = None
    logo: Optional[str] = None
    favicon: Optional[str] = None
    heroImage: Optional[str] = None
    appName: Optional[str] = None
    appTagline: Optional[str] = None
    headerTitle: Optional[str] = None
    welcomeText: Optional[str] = None
    footerText: Optional[str] = None
    posSatpamPhone: Optional[str] = None
    bankName: Optional[str] = None
    bankAccount: Optional[str] = None
    bankHolder: Optional[str] = None
    saldoAwalKas: Optional[int] = None
    upahHarianTukangTaman: Optional[int] = None
    upahSatpamPagi: Optional[int] = None
    upahSatpamMalam: Optional[int] = None
    bonusKomandanSatpam: Optional[int] = None

class WargaInfoIn(BaseModel):
    blok: str
    nama: str = ''
    status_kepemilikan: str = 'Pemilik'  # or Kontrak
    alamat: str = ''
    email: str = ''
    phone: str = ''
    ktp: str = ''
    kk: str = ''
    catatan: str = ''

class WargaInfoPatch(BaseModel):
    nama: Optional[str] = None
    status_kepemilikan: Optional[str] = None
    alamat: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    ktp: Optional[str] = None
    kk: Optional[str] = None
    catatan: Optional[str] = None

class KontakPatch(BaseModel):
    nama: Optional[str] = None
    nomor: Optional[str] = None
    kategori: Optional[str] = None
    icon: Optional[str] = None

class GaleriPatch(BaseModel):
    title: Optional[str] = None
    url: Optional[str] = None
    date: Optional[str] = None

class UmkmPatch(BaseModel):
    nama: Optional[str] = None
    pemilik: Optional[str] = None
    kategori: Optional[str] = None
    blok: Optional[str] = None
    kontak: Optional[str] = None
    deskripsi: Optional[str] = None
    image: Optional[str] = None

class PengumumanIn(BaseModel):
    title: str
    category: str = 'Info'
    body: str
    pinned: bool = False
    image: str = ''
    tanggal: str = ''

class PengumumanPatch(BaseModel):
    title: Optional[str] = None
    category: Optional[str] = None
    body: Optional[str] = None
    pinned: Optional[bool] = None
    image: Optional[str] = None
    tanggal: Optional[str] = None

class PetugasLayananIn(BaseModel):
    nama: str
    jenis: Literal['tukang_taman', 'petugas_sampah']
    kontak: str = ''
    foto: str = ''
    jadwal: str = ''  # e.g. "Senin & Kamis, 07:00-10:00"
    catatan: str = ''
    active: bool = True

class PetugasLayananPatch(BaseModel):
    nama: Optional[str] = None
    jenis: Optional[Literal['tukang_taman', 'petugas_sampah']] = None
    kontak: Optional[str] = None
    foto: Optional[str] = None
    jadwal: Optional[str] = None
    catatan: Optional[str] = None
    active: Optional[bool] = None

class AbsensiLayananIn(BaseModel):
    petugas_id: str
    tanggal: str  # YYYY-MM-DD
    jam: str = ''
    status: Literal['hadir', 'izin', 'tidak_hadir'] = 'hadir'
    foto: List[str] = []
    catatan: str = ''
    jadwal_id: Optional[str] = None  # link to jadwal_taman entry (hari-N)

class JadwalTamanIn(BaseModel):
    petugas_id: str
    hari_ke: int
    tanggal: str  # YYYY-MM-DD
    jam: str = '07:00'
    area: str  # e.g. "Blok A, B, E"
    tugas: str = ''
    estimasi_hari: int = 1
    is_lembur: bool = False
    status: Literal['belum', 'berjalan', 'selesai', 'libur'] = 'belum'
    catatan: str = ''

class JadwalTamanPatch(BaseModel):
    hari_ke: Optional[int] = None
    tanggal: Optional[str] = None
    jam: Optional[str] = None
    area: Optional[str] = None
    tugas: Optional[str] = None
    estimasi_hari: Optional[int] = None
    is_lembur: Optional[bool] = None
    status: Optional[Literal['belum', 'berjalan', 'selesai', 'libur']] = None
    catatan: Optional[str] = None

class JadwalTamanGenerateIn(BaseModel):
    petugas_id: str
    tanggal_mulai: str  # YYYY-MM-DD
    jam_default: str = '07:00'
    replace_existing: bool = True

class LaporanKegiatanIn(BaseModel):
    tanggal: str  # YYYY-MM-DD
    kategori: Literal['satpam', 'tukang_taman', 'petugas_sampah']
    petugas_nama: str
    jam: str = ''
    deskripsi: str
    foto: List[str] = []

class LaporanKegiatanPatch(BaseModel):
    tanggal: Optional[str] = None
    kategori: Optional[Literal['satpam', 'tukang_taman', 'petugas_sampah']] = None
    petugas_nama: Optional[str] = None
    jam: Optional[str] = None
    deskripsi: Optional[str] = None
    foto: Optional[List[str]] = None

class IuranIn(BaseModel):
    warga: str
    blok: str
    bulan: str
    jumlah: int
    status: str = 'belum'
    tanggal: str = '-'
    metode: str = '-'

class IuranPatch(BaseModel):
    status: Optional[str] = None
    tanggal: Optional[str] = None
    metode: Optional[str] = None
    jumlah: Optional[int] = None
    bulan: Optional[str] = None
    warga: Optional[str] = None
    blok: Optional[str] = None

class LaporanIn(BaseModel):
    title: str
    category: str
    deskripsi: str

class LaporanPatch(BaseModel):
    status: str

class KasTxIn(BaseModel):
    tanggal: str
    keterangan: str
    jenis: Literal['masuk', 'keluar']
    jumlah: int
    kategori: str = 'Lainnya'

class KasTxPatch(BaseModel):
    tanggal: Optional[str] = None
    keterangan: Optional[str] = None
    jenis: Optional[str] = None
    jumlah: Optional[int] = None
    kategori: Optional[str] = None

class KegiatanIn(BaseModel):
    nama: str
    tanggal: str
    jam: str
    lokasi: str
    pj: str
    image: str = ''
    photos: List[str] = []
    deskripsi: str = ''

class KegiatanPatch(BaseModel):
    nama: Optional[str] = None
    tanggal: Optional[str] = None
    jam: Optional[str] = None
    lokasi: Optional[str] = None
    pj: Optional[str] = None
    image: Optional[str] = None
    photos: Optional[List[str]] = None
    deskripsi: Optional[str] = None

class SponsorIn(BaseModel):
    nama: str
    logo: str
    url: str = ''
    startDate: str  # YYYY-MM-DD
    endDate: str
    active: bool = True

class SponsorPatch(BaseModel):
    nama: Optional[str] = None
    logo: Optional[str] = None
    url: Optional[str] = None
    startDate: Optional[str] = None
    endDate: Optional[str] = None
    active: Optional[bool] = None

class GaleriIn(BaseModel):
    title: str
    url: str
    date: str

class SuratIn(BaseModel):
    jenis: str
    keperluan: str

class SuratPatch(BaseModel):
    status: str

class UmkmIn(BaseModel):
    nama: str
    pemilik: str
    kategori: str
    blok: str
    kontak: str
    deskripsi: str
    image: str = ''

class KontakIn(BaseModel):
    nama: str
    nomor: str
    kategori: str
    icon: str = 'Phone'

class SatpamPersonelIn(BaseModel):
    nama: str
    kontak: str = ''
    group_key: str = 'G1'
    foto: str = ''
    is_komandan: bool = False

class SatpamPersonelPatch(BaseModel):
    nama: Optional[str] = None
    kontak: Optional[str] = None
    group_key: Optional[str] = None
    foto: Optional[str] = None
    is_komandan: Optional[bool] = None

class JadwalSatpamPatch(BaseModel):
    group_key: Optional[str] = None
    group_name: Optional[str] = None
    personel: Optional[List[str]] = None
    catatan: Optional[str] = None
    shift: Optional[str] = None
    jam: Optional[str] = None
    tanggal: Optional[str] = None

class JadwalSatpamIn(BaseModel):
    tanggal: str
    shift: str
    jam: str
    group_key: str
    group_name: str
    personel: List[str]
    catatan: str = ''

# ---------- helpers ----------
def _clean(doc: dict) -> dict:
    if doc is None:
        return doc
    doc.pop('_id', None)
    doc.pop('password', None)
    return doc

def _make_token(user: dict) -> str:
    payload = {
        'sub': user['id'],
        'role': user['role'],
        'exp': datetime.now(timezone.utc) + timedelta(hours=JWT_EXPIRE_HOURS),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGO)

async def get_current_user(
    cred: HTTPAuthorizationCredentials = Depends(security),
    cookie_token: Optional[str] = Cookie(default=None, alias=AUTH_COOKIE),
    session_token: Optional[str] = Cookie(default=None),
):
    # 1) Emergent Google Auth session cookie (checked first — new preferred flow)
    if session_token:
        sess = await db.user_sessions.find_one({'session_token': session_token})
        if sess:
            exp = sess.get('expires_at')
            if isinstance(exp, str):
                try: exp = datetime.fromisoformat(exp)
                except Exception: exp = None
            if exp and exp.tzinfo is None:
                exp = exp.replace(tzinfo=timezone.utc)
            if exp and exp > datetime.now(timezone.utc):
                u = await db.users.find_one({'id': sess.get('user_id')})
                if u:
                    return _clean(dict(u))
    # 2) Existing JWT cookie / Bearer header (email-password flow)
    token = cookie_token
    if not token and cred:
        token = cred.credentials
    # If bearer credential looks like an emergent session_token (present in DB), accept it too
    if token and not cookie_token:
        sess = await db.user_sessions.find_one({'session_token': token})
        if sess:
            u = await db.users.find_one({'id': sess.get('user_id')})
            if u:
                return _clean(dict(u))
    if not token:
        raise HTTPException(401, 'Not authenticated')
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGO])
    except jwt.PyJWTError:
        raise HTTPException(401, 'Invalid token')
    user = await db.users.find_one({'id': payload['sub']})
    if not user:
        raise HTTPException(401, 'User not found')
    return _clean(dict(user))

def require_roles(*roles):
    async def _dep(user=Depends(get_current_user)):
        if user['role'] not in roles:
            raise HTTPException(403, 'Forbidden')
        return user
    return _dep

# ---------- Startup Seed ----------
@app.on_event('startup')
async def seed():
    if await db.users.count_documents({}) == 0:
        for u in SEED_USERS:
            u2 = dict(u)
            u2['password'] = pwd_ctx.hash(u2['password'])
            await db.users.insert_one(u2)
        logger.info(f'Seeded {len(SEED_USERS)} users')
    if await db.settings.count_documents({'id': 'app'}) == 0:
        await db.settings.insert_one({'id': 'app', **SEED_SETTINGS})
    else:
        # Ensure new keys exist on old install (does not overwrite user's edits)
        s = await db.settings.find_one({'id': 'app'}) or {}
        add = {}
        for k, v in SEED_SETTINGS.items():
            if k not in s or s.get(k) in (None, ''):
                add[k] = v
        if add:
            await db.settings.update_one({'id': 'app'}, {'$set': add})
            logger.info(f'Settings extended with keys: {list(add.keys())}')
    if await db.pengumuman.count_documents({}) == 0:
        await db.pengumuman.insert_many([dict(x) for x in SEED_PENGUMUMAN])
    if await db.iuran.count_documents({}) == 0:
        # First-time seed only (Jan 2025 - Dec 2026). NEVER wipe existing production data.
        await db.iuran.insert_many(build_iuran_records())
        logger.info('Iuran records seeded from BLOK_MASTER (first-time)')
    if await db.blok.count_documents({}) == 0:
        await db.blok.insert_many([{**b, 'id': b['blok']} for b in BLOK_MASTER])
    if await db.jadwal_satpam.count_documents({}) == 0:
        await db.jadwal_satpam.insert_many(build_jadwal_satpam())
        logger.info('Jadwal Satpam seeded (Aug 2025 - Dec 2026)')
    if await db.satpam_personel.count_documents({}) == 0:
        await db.satpam_personel.insert_many([{**p, 'id': str(uuid.uuid4())} for p in SEED_SATPAM_PERSONEL])
        logger.info('Satpam personel seeded')
    # Migration: tandai komandan regu default bila field belum ada
    await db.satpam_personel.update_many({'nama': 'Mang Iki', 'is_komandan': {'$exists': False}}, {'$set': {'is_komandan': True}})
    await db.satpam_personel.update_many({'is_komandan': {'$exists': False}}, {'$set': {'is_komandan': False}})
    if await db.kas_tx.count_documents({}) == 0:
        # First-time seed only. NEVER wipe existing financial history.
        docs = []
        for tx in SEED_KAS:
            d = dict(tx)
            if 'id' not in d:
                d['id'] = str(uuid.uuid4())
            if 'kategori' not in d:
                d['kategori'] = 'Lainnya'
            docs.append(d)
        await db.kas_tx.insert_many(docs)
        logger.info(f'Kas transactions seeded (first-time): {len(docs)}')
    if await db.laporan.count_documents({}) == 0:
        await db.laporan.insert_many([dict(x) for x in SEED_LAPORAN])
    if await db.kegiatan.count_documents({}) == 0:
        await db.kegiatan.insert_many([dict(x) for x in SEED_KEGIATAN])
    if await db.galeri.count_documents({}) == 0:
        await db.galeri.insert_many([dict(x) for x in SEED_GALERI])
    if await db.kontak.count_documents({}) == 0:
        await db.kontak.insert_many([dict(x) for x in SEED_KONTAK])
    if await db.surat.count_documents({}) == 0:
        await db.surat.insert_many([dict(x) for x in SEED_SURAT])
    if await db.umkm.count_documents({}) == 0:
        await db.umkm.insert_many([dict(x) for x in SEED_UMKM])
    logger.info('Seed check complete')

# ---------- AUTH ----------
@api.get('/')
async def root():
    return {'message': 'WARGA RT DMR API', 'status': 'ok'}

@api.post('/auth/login')
async def login(data: LoginIn, response: Response):
    u = await db.users.find_one({'email': data.email})
    if not u or not pwd_ctx.verify(data.password, u['password']):
        raise HTTPException(401, 'Email atau password salah')
    if u.get('status') != 'active':
        raise HTTPException(403, 'Akun belum aktif')
    token = _make_token(u)
    # Set httpOnly cookie (primary transport); token also returned in JSON for backward compat
    response.set_cookie(
        key=AUTH_COOKIE,
        value=token,
        max_age=COOKIE_MAX_AGE,
        path='/',
        secure=COOKIE_SECURE,
        httponly=True,
        samesite=COOKIE_SAMESITE,
    )
    return {'token': token, 'user': _clean(dict(u))}

@api.post('/auth/emergent-session')
async def emergent_session(response: Response, x_session_id: str = Header(..., alias='X-Session-ID')):
    """Exchange an Emergent Auth session_id (from URL fragment) for our own session cookie.

    Flow: frontend redirects to auth.emergentagent.com → user returns with #session_id → frontend
    POSTs the session_id here → we call Emergent's /session-data to get user profile + session_token,
    upsert local user (auto-provision role='warga', status='pending' for NEW emails), store the
    session token, and set an httpOnly `session_token` cookie.
    """
    import httpx as _httpx
    try:
        async with _httpx.AsyncClient(timeout=_httpx.Timeout(15.0)) as http:
            r = await http.get(
                'https://demobackend.emergentagent.com/auth/v1/env/oauth/session-data',
                headers={'X-Session-ID': x_session_id},
            )
        if r.status_code >= 400:
            raise HTTPException(401, f'Invalid Emergent session ({r.status_code})')
        data = r.json()
    except _httpx.HTTPError as e:
        raise HTTPException(502, f'Failed to reach Emergent Auth: {e}')

    email = (data.get('email') or '').lower().strip()
    name = data.get('name') or email.split('@')[0]
    picture = data.get('picture') or ''
    session_token = data.get('session_token')
    if not email or not session_token:
        raise HTTPException(500, 'Emergent Auth returned incomplete data')

    # Upsert user (auto-provision as pending warga if new)
    user = await db.users.find_one({'email': email})
    if not user:
        uid = f'user_{uuid.uuid4().hex[:12]}'
        user = {
            'id': uid,
            'name': name,
            'email': email,
            'password': '',  # OAuth users have no local password
            'role': 'warga',
            'status': 'pending',
            'picture': picture,
            'auth_provider': 'google',
            'joinedAt': now_utc().isoformat(),
        }
        await db.users.insert_one(user)
    else:
        # Update profile bits (name/picture) if changed; keep role/status intact
        patch = {}
        if name and name != user.get('name'): patch['name'] = name
        if picture and picture != user.get('picture'): patch['picture'] = picture
        if 'auth_provider' not in user: patch['auth_provider'] = 'google'
        if patch:
            await db.users.update_one({'id': user['id']}, {'$set': patch})
            user.update(patch)

    # Store session first — even for pending users — so admin can see who tried to sign in.
    expires_at = datetime.now(timezone.utc) + timedelta(days=7)
    await db.user_sessions.update_one(
        {'session_token': session_token},
        {'$set': {
            'user_id': user['id'],
            'session_token': session_token,
            'expires_at': expires_at.isoformat(),
            'created_at': now_utc().isoformat(),
        }},
        upsert=True,
    )

    if user.get('status') != 'active':
        raise HTTPException(403, 'Akun Anda belum aktif. Mohon tunggu persetujuan admin.')

    # Set httpOnly session cookie (SameSite=None for cross-origin OAuth callback flow safety)
    response.set_cookie(
        key='session_token',
        value=session_token,
        max_age=7 * 24 * 3600,
        path='/',
        secure=True,
        httponly=True,
        samesite='none',
    )
    return {'user': _clean(dict(user))}

@api.post('/auth/logout')
async def logout(response: Response, session_token: Optional[str] = Cookie(default=None)):
    if session_token:
        await db.user_sessions.delete_one({'session_token': session_token})
    response.delete_cookie(key=AUTH_COOKIE, path='/', secure=COOKIE_SECURE, httponly=True, samesite=COOKIE_SAMESITE)
    response.delete_cookie(key='session_token', path='/', secure=True, httponly=True, samesite='none')
    return {'ok': True}

@api.get('/auth/me')
async def me(user=Depends(get_current_user)):
    return user

# ---------- FILE UPLOAD (Emergent Object Storage) ----------
UPLOAD_MAX_BYTES = 5 * 1024 * 1024  # 5 MB
UPLOAD_ALLOWED_MIME = {'image/jpeg', 'image/png', 'image/webp', 'image/gif', 'image/svg+xml'}


def _public_file_url(request_base: str, storage_path: str) -> str:
    """Construct a public URL to /api/files/{path} the frontend can put in <img src>."""
    return f"/api/files/{storage_path}"


@api.post('/upload')
async def upload_file(file: UploadFile = File(...), user=Depends(get_current_user)):
    """Upload an image to Emergent Object Storage. Returns {url, path, size, content_type}."""
    data = await file.read()
    if len(data) > UPLOAD_MAX_BYTES:
        raise HTTPException(413, f'Ukuran file maksimal {UPLOAD_MAX_BYTES // (1024 * 1024)}MB')
    content_type = (file.content_type or guess_content_type(file.filename or 'upload.bin')).lower()
    if content_type not in UPLOAD_ALLOWED_MIME:
        raise HTTPException(415, f'Tipe file tidak didukung: {content_type}. Gunakan JPG/PNG/WEBP/GIF/SVG')
    ext = (file.filename or 'bin').rsplit('.', 1)[-1].lower() if file.filename and '.' in file.filename else 'bin'
    if len(ext) > 5 or not ext.isalnum():
        ext = 'bin'
    uid = user.get('id', 'anon')
    path = f'{STORAGE_APP_NAME}/uploads/{uid}/{uuid.uuid4()}.{ext}'
    result: dict = {}
    try:
        result = put_object(path, data, content_type)
    except Exception as e:
        logger.error(f'Object storage upload failed: {e}')
        raise HTTPException(502, 'Upload gagal ke object storage')
    if not result or 'path' not in result:
        raise HTTPException(502, 'Upload gagal: storage tidak mengembalikan path')
    # Track in DB (source of truth for future soft-delete)
    await db.files.insert_one({
        'id': str(uuid.uuid4()),
        'storage_path': result['path'],
        'original_filename': file.filename,
        'content_type': content_type,
        'size': result.get('size', len(data)),
        'uploader_id': uid,
        'is_deleted': False,
        'created_at': now_utc().isoformat(),
    })
    return {
        'url': f"/api/files/{result['path']}",
        'path': result['path'],
        'size': result.get('size', len(data)),
        'content_type': content_type,
    }


@api.get('/files/{path:path}')
async def download_file(path: str):
    """Serve any object from storage as a public GET. Safe because uploads are auth-gated."""
    # Only allow paths inside our app prefix (defense in depth)
    if not path.startswith(f'{STORAGE_APP_NAME}/'):
        raise HTTPException(404, 'Not found')
    # DB check: refuse if the file was soft-deleted
    record = await db.files.find_one({'storage_path': path})
    if record and record.get('is_deleted'):
        raise HTTPException(404, 'File dihapus')
    try:
        content, content_type = get_object(path)
    except Exception as e:
        logger.warning(f'Object storage download {path}: {e}')
        raise HTTPException(404, 'File tidak ditemukan')
    if record and record.get('content_type'):
        content_type = record['content_type']
    return StreamingResponse(io.BytesIO(content), media_type=content_type, headers={
        'Cache-Control': 'public, max-age=86400',
    })

# ---------- USERS ----------
@api.get('/users')
async def list_users(user=Depends(get_current_user)):
    rows = await db.users.find().to_list(1000)
    return [_clean(dict(r)) for r in rows]

@api.post('/users')
async def create_user(data: UserIn, user=Depends(get_current_user)):
    # super_admin can create any role; admin can create warga only
    if user['role'] == 'super_admin':
        pass
    elif user['role'] == 'admin' and data.role == 'warga':
        pass
    else:
        raise HTTPException(403, 'Forbidden')
    if await db.users.find_one({'email': data.email}):
        raise HTTPException(400, 'Email sudah terdaftar')
    doc = data.model_dump()
    doc['password'] = pwd_ctx.hash(doc['password'])
    doc['id'] = str(uuid.uuid4())
    doc['joinedAt'] = datetime.utcnow().strftime('%Y-%m-%d')
    await db.users.insert_one(doc)
    return _clean(dict(doc))

@api.put('/users/{uid}')
async def update_user(uid: str, data: UserPatch, user=Depends(require_roles('super_admin'))):
    patch = {k: v for k, v in data.model_dump().items() if v is not None}
    if 'password' in patch and patch['password']:
        patch['password'] = pwd_ctx.hash(patch['password'])
    else:
        patch.pop('password', None)
    if not patch:
        raise HTTPException(400, 'No changes')
    res = await db.users.update_one({'id': uid}, {'$set': patch})
    if res.matched_count == 0:
        raise HTTPException(404, 'User not found')
    u = await db.users.find_one({'id': uid})
    return _clean(dict(u))

@api.delete('/users/{uid}')
async def delete_user(uid: str, user=Depends(require_roles('super_admin'))):
    if uid == user['id']:
        raise HTTPException(400, 'Tidak bisa menghapus akun sendiri')
    res = await db.users.delete_one({'id': uid})
    if res.deleted_count == 0:
        raise HTTPException(404, 'User not found')
    return {'ok': True}

# ---------- SETTINGS ----------
@api.get('/settings')
async def get_settings():
    s = await db.settings.find_one({'id': 'app'})
    return _clean(dict(s)) if s else {}

@api.put('/settings')
async def update_settings(data: SettingsIn, user=Depends(require_roles('super_admin'))):
    patch = {k: v for k, v in data.model_dump().items() if v is not None}
    await db.settings.update_one({'id': 'app'}, {'$set': patch}, upsert=True)
    s = await db.settings.find_one({'id': 'app'})
    return _clean(dict(s))

# ---------- PUBLIC LANDING PAGE SUMMARY ----------
@api.get('/public/summary')
async def public_summary():
    """Public endpoint for landing page: kas summary, blok belum bayar bulan berjalan, settings info."""
    from datetime import datetime as _dt
    import pytz
    try:
        wib = pytz.timezone('Asia/Jakarta')
        now = _dt.now(wib)
    except Exception:
        now = _dt.utcnow()
    BULAN = ['Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni', 'Juli', 'Agustus', 'September', 'Oktober', 'November', 'Desember']
    bulan_now = f"{BULAN[now.month - 1]} {now.year}"
    tanggal_iso = now.strftime('%Y-%m-%d')
    hour = now.hour
    # Shift pagi 07-18, malam 18-07 (crosses midnight)
    if 7 <= hour < 18:
        shift_now = 'pagi'
        tgl_shift = tanggal_iso
    else:
        shift_now = 'malam'
        # If it's early morning (0-6), the "malam" shift started previous day
        from datetime import timedelta as _td
        tgl_shift = (now - _td(days=1)).strftime('%Y-%m-%d') if hour < 7 else tanggal_iso
    on_duty = await db.jadwal_satpam.find_one({'tanggal': tgl_shift, 'shift': shift_now})
    personel_rows = await db.satpam_personel.find().to_list(100)
    on_duty_personel = []
    if on_duty:
        for name in on_duty.get('personel', []):
            p = next((x for x in personel_rows if x.get('nama') == name), None)
            on_duty_personel.append({
                'nama': name,
                'kontak': p.get('kontak', '') if p else '',
                'foto': p.get('foto', '') if p else '',
            })
    # Kas totals
    all_tx = await db.kas_tx.find().to_list(5000)
    masuk = sum(t.get('jumlah', 0) for t in all_tx if t.get('jenis') == 'masuk')
    keluar = sum(t.get('jumlah', 0) for t in all_tx if t.get('jenis') == 'keluar')
    # Kas bulan berjalan (this month only) — supports both YYYY-MM-DD and DD/MM/YYYY tanggal formats
    _yyyy_mm = f"{now.year}-{now.month:02d}"
    _dd_mm_yy = f"/{now.month:02d}/{now.year}"
    def _in_this_month(t):
        tg = str(t.get('tanggal') or '')
        return tg.startswith(_yyyy_mm) or (tg.endswith(_dd_mm_yy))
    tx_this_month = [t for t in all_tx if _in_this_month(t)]
    masuk_bulan = sum(t.get('jumlah', 0) for t in tx_this_month if t.get('jenis') == 'masuk')
    keluar_bulan = sum(t.get('jumlah', 0) for t in tx_this_month if t.get('jenis') == 'keluar')
    # Recent 8 transactions (sorted by tanggal desc)
    all_tx_sorted = sorted(all_tx, key=lambda x: str(x.get('tanggal') or ''), reverse=True)
    recent_tx = [{
        'tanggal': t.get('tanggal'),
        'uraian': t.get('keterangan') or t.get('uraian') or '-',
        'jenis': t.get('jenis'),
        'jumlah': t.get('jumlah', 0),
        'kategori': t.get('kategori', ''),
    } for t in all_tx_sorted[:8]]
    # Blok belum bayar: hybrid check — belum di iuran collection AND tidak ada pembayaran di kas
    import re as _re
    belum_iuran = await db.iuran.find({'bulan': bulan_now, 'status': 'belum'}).to_list(1000)
    belum_set = {b.get('blok', '') for b in belum_iuran}
    # Subtract blok yang sudah bayar via kas_tx bulan ini (kategori Iuran K3)
    kas_this_month = await db.kas_tx.find({'kategori': 'Iuran K3', 'tanggal': {'$regex': f'^{now.year}-{now.month:02d}'}}).to_list(500)
    all_bloks = [b.get('blok', '') async for b in db.blok.find()] if hasattr(db.blok.find(), '__aiter__') else [b['blok'] for b in await db.blok.find().to_list(500)]
    all_bloks = [b['blok'] for b in await db.blok.find().to_list(500)]
    sudah_via_kas = set()
    for tx in kas_this_month:
        ket = tx.get('keterangan', '')
        for bk in all_bloks:
            # Match "Blok F8", "Blok C2-C3", "Blok A1a", boundary before/after
            if _re.search(r'\bBlok\s+' + _re.escape(bk) + r'\b', ket) or _re.search(r'\bBlok\s+[A-Z0-9,-]*' + _re.escape(bk) + r'\b', ket):
                sudah_via_kas.add(bk)
    belum_set = belum_set - sudah_via_kas
    belum_bloks = sorted(belum_set, key=lambda x: (x[0], int(''.join(c for c in x[1:] if c.isdigit()) or 0)))
    # Sponsor aktif (in periode kontrak)
    tanggal_now = now.strftime('%Y-%m-%d')
    sponsors_active = await db.sponsors.find({
        'active': True,
        'startDate': {'$lte': tanggal_now},
        'endDate': {'$gte': tanggal_now},
    }).sort('startDate', 1).to_list(50)
    sponsors_active_out = [{'nama': sp.get('nama'), 'logo': sp.get('logo'), 'url': sp.get('url', ''), 'endDate': sp.get('endDate')} for sp in sponsors_active]

    # Kegiatan mendatang (>= hari ini, urut tanggal)
    kegiatan_upcoming = await db.kegiatan.find({'tanggal': {'$gte': tanggal_now}}).sort('tanggal', 1).to_list(5)
    kegiatan_out = [{'nama': k.get('nama'), 'tanggal': k.get('tanggal'), 'jam': k.get('jam'), 'lokasi': k.get('lokasi')} for k in kegiatan_upcoming]

    # Aktivitas petugas layanan terbaru (3 latest, hanya yang hadir dengan foto)
    absensi_recent = await db.absensi_layanan.find({'status': 'hadir'}).sort('tanggal', -1).to_list(3)
    p_map = {p['id']: p async for p in db.petugas_layanan.find()}
    petugas_out = []
    for a in absensi_recent:
        p = p_map.get(a.get('petugas_id'))
        petugas_out.append({
            'nama': (p or {}).get('nama', '-'),
            'jenis': (p or {}).get('jenis', ''),
            'foto_profil': (p or {}).get('foto', ''),
            'foto_bertugas': a.get('foto', []),
            'tanggal': a.get('tanggal'),
            'jam': a.get('jam', ''),
            'catatan': a.get('catatan', ''),
        })

    # Tukang Taman sedang bertugas hari ini (based on jadwal_taman + petugas aktif jenis tukang_taman)
    tukang_taman_today = []
    tukang_taman_libur_today = []
    jadwal_hari_ini = await db.jadwal_taman.find({'tanggal': tanggal_now}).to_list(50)
    for j in jadwal_hari_ini:
        p = p_map.get(j.get('petugas_id'))
        if not p or p.get('jenis') != 'tukang_taman':
            continue
        if j.get('status') == 'libur':
            tukang_taman_libur_today.append({
                'nama': p.get('nama', '-'),
                'foto_profil': p.get('foto', ''),
                'kontak': p.get('kontak', ''),
                'area': j.get('area'),
                'catatan': j.get('catatan', ''),
            })
            continue
        # Cek absensi hari ini (foto & catatan)
        absen_hari_ini = await db.absensi_layanan.find_one({
            'petugas_id': j.get('petugas_id'),
            'tanggal': tanggal_now,
        })
        tukang_taman_today.append({
            'nama': p.get('nama', '-'),
            'foto_profil': p.get('foto', ''),
            'kontak': p.get('kontak', ''),
            'hari_ke': j.get('hari_ke'),
            'jam': j.get('jam'),
            'area': j.get('area'),
            'tugas': j.get('tugas'),
            'estimasi_hari': j.get('estimasi_hari'),
            'is_lembur': j.get('is_lembur', False),
            'status': j.get('status', 'belum'),
            'foto_bertugas': (absen_hari_ini or {}).get('foto', []),
            'catatan_absen': (absen_hari_ini or {}).get('catatan', ''),
            'jam_absen': (absen_hari_ini or {}).get('jam', ''),
            'sudah_absen': bool(absen_hari_ini),
        })

    # Laporan kegiatan hari ini (Satpam / Tukang Taman / Petugas Sampah) — diinput admin dari menu jadwal
    laporan_rows = await db.laporan_kegiatan.find({'tanggal': tanggal_now}).sort('created_at', -1).to_list(50)
    laporan_kegiatan_today = [
        {
            'id': l.get('id'),
            'kategori': l.get('kategori'),
            'petugas_nama': l.get('petugas_nama'),
            'jam': l.get('jam', ''),
            'deskripsi': l.get('deskripsi', ''),
            'foto': l.get('foto', []),
        }
        for l in laporan_rows
    ]

    # Kontak Pos Satpam: prefer live from kontak collection, fallback settings
    kontak_satpam = await db.kontak.find_one({'$or': [{'nama': {'$regex': 'Satpam', '$options': 'i'}}, {'kategori': {'$regex': 'Keamanan|Satpam', '$options': 'i'}}]})
    pos_satpam_live = (kontak_satpam or {}).get('nomor')
    # Settings
    s = await db.settings.find_one({'id': 'app'}) or {}
    ledger_opening = int(s.get('saldoAwalKas', 0) or 0)
    return {
        # KONSISTEN dengan /api/kas: saldoAkhir = opening ledger + semua transaksi
        'kas': {'pemasukan': masuk, 'pengeluaran': keluar, 'saldoAkhir': ledger_opening + masuk - keluar, 'ledgerOpening': ledger_opening},
        'kas_bulan_ini': {'pemasukan': masuk_bulan, 'pengeluaran': keluar_bulan, 'bulan': bulan_now},
        'kas_recent': recent_tx,
        'bulan_now': bulan_now,
        'belum_bayar': belum_bloks,
        'belum_bayar_count': len(belum_bloks),
        'total_blok': await db.blok.count_documents({}),
        'on_duty': {
            'shift': shift_now,
            'jam': '07:00 - 18:00' if shift_now == 'pagi' else '18:00 - 07:00',
            'tanggal': tgl_shift,
            'group_name': on_duty.get('group_name') if on_duty else None,
            'group_key': on_duty.get('group_key') if on_duty else None,
            'personel': on_duty_personel,
        },
        'settings': {
            'appName': s.get('appName'),
            'appTagline': s.get('appTagline'),
            'headerTitle': s.get('headerTitle'),
            'welcomeText': s.get('welcomeText'),
            'logo': s.get('logo'),
            'heroImage': s.get('heroImage'),
            'footerText': s.get('footerText'),
            'posSatpamPhone': pos_satpam_live or s.get('posSatpamPhone'),
            'bankName': s.get('bankName'),
            'bankAccount': s.get('bankAccount'),
            'bankHolder': s.get('bankHolder'),
        },
        'sponsors': sponsors_active_out,
        'kegiatan': kegiatan_out,
        'petugas_layanan_recent': petugas_out,
        'tukang_taman_today': tukang_taman_today,
        'tukang_taman_libur_today': tukang_taman_libur_today,
        'laporan_kegiatan_today': laporan_kegiatan_today,
    }

# ---------- WARGA INFO (per blok) ----------
@api.get('/warga-info')
async def list_warga_info(user=Depends(get_current_user)):
    rows = await db.warga_info.find().to_list(500)
    return [_clean(dict(r)) for r in rows]

@api.post('/warga-info')
async def upsert_warga_info(data: WargaInfoIn, user=Depends(require_roles('admin', 'super_admin'))):
    """Upsert by blok."""
    doc = data.model_dump()
    existing = await db.warga_info.find_one({'blok': data.blok})
    if existing:
        await db.warga_info.update_one({'blok': data.blok}, {'$set': doc})
        r = await db.warga_info.find_one({'blok': data.blok})
        return _clean(dict(r))
    doc['id'] = str(uuid.uuid4())
    await db.warga_info.insert_one(doc)
    return _clean(dict(doc))

@api.put('/warga-info/{wid}')
async def update_warga_info(wid: str, data: WargaInfoPatch, user=Depends(require_roles('admin', 'super_admin'))):
    patch = {k: v for k, v in data.model_dump().items() if v is not None}
    if not patch:
        raise HTTPException(400, 'No changes')
    await db.warga_info.update_one({'id': wid}, {'$set': patch})
    r = await db.warga_info.find_one({'id': wid})
    return _clean(dict(r)) if r else {'ok': True}

@api.delete('/warga-info/{wid}')
async def delete_warga_info(wid: str, user=Depends(require_roles('admin', 'super_admin'))):
    await db.warga_info.delete_one({'id': wid})
    return {'ok': True}

# ---------- Generic CRUD builder ----------
def _crud(name: str, collection, model_in, roles_write=('admin', 'super_admin'), extra_fields=None):
    @api.get(f'/{name}')
    async def _list():
        rows = await collection.find().sort('date', -1).to_list(1000) if 'date' in (extra_fields or {}) else await collection.find().to_list(1000)
        return [_clean(dict(r)) for r in rows]
    _list.__name__ = f'list_{name}'
    return _list

# ---------- PENGUMUMAN ----------
@api.get('/pengumuman')
async def list_pengumuman():
    rows = await db.pengumuman.find().sort('date', -1).to_list(1000)
    return [_clean(dict(r)) for r in rows]

@api.post('/pengumuman')
async def create_pengumuman(data: PengumumanIn, user=Depends(require_roles('admin', 'super_admin'))):
    doc = {**data.model_dump(), 'id': str(uuid.uuid4()), 'author': user['name'], 'date': datetime.utcnow().strftime('%Y-%m-%d')}
    if not doc.get('tanggal'): doc['tanggal'] = doc['date']
    await db.pengumuman.insert_one(doc)
    return _clean(dict(doc))

@api.put('/pengumuman/{pid}')
async def update_pengumuman(pid: str, data: PengumumanPatch, user=Depends(require_roles('admin', 'super_admin'))):
    patch = {k: v for k, v in data.model_dump().items() if v is not None}
    if not patch: raise HTTPException(400, 'No changes')
    r = await db.pengumuman.update_one({'id': pid}, {'$set': patch})
    if r.matched_count == 0: raise HTTPException(404, 'Not found')
    return _clean(dict(await db.pengumuman.find_one({'id': pid})))

@api.delete('/pengumuman/{pid}')
async def delete_pengumuman(pid: str, user=Depends(require_roles('admin', 'super_admin'))):
    await db.pengumuman.delete_one({'id': pid})
    return {'ok': True}

# ---------- PETUGAS LAYANAN (Tukang Taman & Petugas Sampah) + ABSENSI ----------
@api.get('/petugas-layanan')
async def list_petugas_layanan(jenis: Optional[str] = None):
    q = {'jenis': jenis} if jenis else {}
    rows = await db.petugas_layanan.find(q).sort('nama', 1).to_list(200)
    return [_clean(dict(r)) for r in rows]

@api.post('/petugas-layanan')
async def create_petugas_layanan(data: PetugasLayananIn, user=Depends(require_roles('admin', 'super_admin'))):
    doc = {**data.model_dump(), 'id': str(uuid.uuid4()), 'created_at': now_utc().isoformat()}
    await db.petugas_layanan.insert_one(doc)
    return _clean(dict(doc))

@api.put('/petugas-layanan/{pid}')
async def update_petugas_layanan(pid: str, data: PetugasLayananPatch, user=Depends(require_roles('admin', 'super_admin'))):
    patch = {k: v for k, v in data.model_dump().items() if v is not None}
    if not patch: raise HTTPException(400, 'No changes')
    r = await db.petugas_layanan.update_one({'id': pid}, {'$set': patch})
    if r.matched_count == 0: raise HTTPException(404, 'Not found')
    return _clean(dict(await db.petugas_layanan.find_one({'id': pid})))

@api.delete('/petugas-layanan/{pid}')
async def delete_petugas_layanan(pid: str, user=Depends(require_roles('admin', 'super_admin'))):
    await db.petugas_layanan.delete_one({'id': pid})
    await db.absensi_layanan.delete_many({'petugas_id': pid})
    return {'ok': True}

@api.get('/absensi-layanan')
async def list_absensi_layanan(petugas_id: Optional[str] = None, jenis: Optional[str] = None, limit: int = 200):
    q = {}
    if petugas_id: q['petugas_id'] = petugas_id
    rows = await db.absensi_layanan.find(q).sort('tanggal', -1).to_list(limit)
    p_map = {p['id']: p async for p in db.petugas_layanan.find()}
    out = []
    for r in rows:
        clean = _clean(dict(r))
        p = p_map.get(clean.get('petugas_id'))
        if p:
            if jenis and p.get('jenis') != jenis: continue
            clean['petugas_nama'] = p.get('nama')
            clean['petugas_jenis'] = p.get('jenis')
            clean['petugas_foto'] = p.get('foto')
        out.append(clean)
    return out

@api.post('/absensi-layanan')
async def create_absensi_layanan(data: AbsensiLayananIn, user=Depends(require_roles('admin', 'super_admin'))):
    petugas = await db.petugas_layanan.find_one({'id': data.petugas_id})
    if not petugas: raise HTTPException(404, 'Petugas tidak ditemukan')
    doc = {**data.model_dump(), 'id': str(uuid.uuid4()), 'created_at': now_utc().isoformat()}
    await db.absensi_layanan.insert_one(doc)
    return _clean(dict(doc))

@api.delete('/absensi-layanan/{aid}')
async def delete_absensi_layanan(aid: str, user=Depends(require_roles('admin', 'super_admin'))):
    await db.absensi_layanan.delete_one({'id': aid})
    return {'ok': True}

# ---------- JADWAL TUKANG TAMAN (15 hari kerja rotasi) ----------
# Template default berdasarkan permintaan warga:
#   Hari 1-4  : Blok A, B, E           (4 hari)
#   Hari 5-8  : Blok C, D, F           (4 hari)
#   Hari 9-14 : Blok G, H, I, J        (6 hari)
#   Hari 15+  : Blok K, L, Taman Depan (2-3 hari, kelebihan = lembur)
JADWAL_TAMAN_TEMPLATE = [
    {'hari_range': (1, 4), 'area': 'Blok A, B, E', 'tugas': 'Menyapu jalan, membersihkan taman & saluran air blok A, B, E', 'estimasi_hari': 4},
    {'hari_range': (5, 8), 'area': 'Blok C, D, F', 'tugas': 'Menyapu jalan, membersihkan taman & saluran air blok C, D, F', 'estimasi_hari': 4},
    {'hari_range': (9, 14), 'area': 'Blok G, H, I, J', 'tugas': 'Menyapu jalan, memangkas rumput & membersihkan taman blok G, H, I, J', 'estimasi_hari': 6},
    {'hari_range': (15, 17), 'area': 'Blok K, L, Taman Depan', 'tugas': 'Membersihkan taman depan & merapikan tanaman blok K, L', 'estimasi_hari': 3},
]

def _template_for_hari(hari_ke: int) -> dict:
    for t in JADWAL_TAMAN_TEMPLATE:
        lo, hi = t['hari_range']
        if lo <= hari_ke <= hi:
            return {'area': t['area'], 'tugas': t['tugas'], 'estimasi_hari': t['estimasi_hari']}
    # Fallback if extending beyond 17
    return {'area': 'Blok K, L, Taman Depan', 'tugas': 'Melanjutkan pekerjaan area sebelumnya', 'estimasi_hari': 3}

@api.get('/jadwal-taman')
async def list_jadwal_taman(petugas_id: Optional[str] = None):
    q = {'petugas_id': petugas_id} if petugas_id else {}
    rows = await db.jadwal_taman.find(q).sort('hari_ke', 1).to_list(500)
    return [_clean(dict(r)) for r in rows]

@api.post('/jadwal-taman/generate')
async def generate_jadwal_taman(data: JadwalTamanGenerateIn, user=Depends(require_roles('admin', 'super_admin'))):
    """Auto-generate 15 hari kerja untuk seorang tukang taman berdasarkan template.
    - `tanggal_mulai` = tanggal Hari-1 (YYYY-MM-DD).
    - Hari-15+ akan otomatis ditandai `is_lembur=True` bila estimasi total > 15.
    - Kalau `replace_existing=True`, jadwal lama untuk petugas ini dihapus dulu."""
    from datetime import datetime as _dt, timedelta as _td
    petugas = await db.petugas_layanan.find_one({'id': data.petugas_id})
    if not petugas:
        raise HTTPException(404, 'Petugas tidak ditemukan')
    if petugas.get('jenis') != 'tukang_taman':
        raise HTTPException(400, 'Hanya berlaku untuk petugas jenis tukang_taman')
    try:
        start = _dt.strptime(data.tanggal_mulai, '%Y-%m-%d').date()
    except ValueError:
        raise HTTPException(400, 'Format tanggal_mulai harus YYYY-MM-DD')
    if data.replace_existing:
        await db.jadwal_taman.delete_many({'petugas_id': data.petugas_id})
    # Total durasi = jumlah estimasi_hari semua kelompok (dari template)
    total_days = sum(t['estimasi_hari'] for t in JADWAL_TAMAN_TEMPLATE)
    docs = []
    for hari_ke in range(1, total_days + 1):
        tpl = _template_for_hari(hari_ke)
        tgl = start + _td(days=hari_ke - 1)
        docs.append({
            'id': str(uuid.uuid4()),
            'petugas_id': data.petugas_id,
            'hari_ke': hari_ke,
            'tanggal': tgl.strftime('%Y-%m-%d'),
            'jam': data.jam_default,
            'area': tpl['area'],
            'tugas': tpl['tugas'],
            'estimasi_hari': tpl['estimasi_hari'],
            'is_lembur': hari_ke > 15,
            'status': 'belum',
            'catatan': '',
            'created_at': now_utc().isoformat(),
        })
    if docs:
        await db.jadwal_taman.insert_many(docs)
    return {'ok': True, 'count': len(docs), 'jadwal': [_clean(dict(d)) for d in docs]}

@api.put('/jadwal-taman/{jid}')
async def update_jadwal_taman(jid: str, data: JadwalTamanPatch, user=Depends(require_roles('admin', 'super_admin'))):
    patch = {k: v for k, v in data.model_dump().items() if v is not None}
    if not patch:
        raise HTTPException(400, 'No changes')
    r = await db.jadwal_taman.update_one({'id': jid}, {'$set': patch})
    if r.matched_count == 0:
        raise HTTPException(404, 'Not found')
    return _clean(dict(await db.jadwal_taman.find_one({'id': jid})))

@api.delete('/jadwal-taman/{jid}')
async def delete_jadwal_taman(jid: str, user=Depends(require_roles('admin', 'super_admin'))):
    await db.jadwal_taman.delete_one({'id': jid})
    # Also unlink any absensi that referenced this jadwal
    await db.absensi_layanan.update_many({'jadwal_id': jid}, {'$unset': {'jadwal_id': ''}})
    return {'ok': True}

@api.delete('/jadwal-taman/petugas/{petugas_id}')
async def clear_jadwal_taman(petugas_id: str, user=Depends(require_roles('admin', 'super_admin'))):
    r = await db.jadwal_taman.delete_many({'petugas_id': petugas_id})
    return {'ok': True, 'deleted': r.deleted_count}


async def _geser_jadwal_setelah(petugas_id: str, setelah_tanggal: str, days: int = 1, renumber: bool = False):
    """Geser tanggal semua jadwal setelah `setelah_tanggal` sebanyak `days` hari."""
    from datetime import datetime as _dt, timedelta as _td
    rows = await db.jadwal_taman.find({'petugas_id': petugas_id, 'tanggal': {'$gt': setelah_tanggal}}).sort('hari_ke', -1).to_list(500)
    for r in rows:
        tgl = (_dt.strptime(r['tanggal'], '%Y-%m-%d').date() + _td(days=days)).strftime('%Y-%m-%d')
        upd = {'tanggal': tgl}
        if renumber:
            upd['hari_ke'] = r['hari_ke'] + days
        await db.jadwal_taman.update_one({'id': r['id']}, {'$set': upd})


@api.post('/jadwal-taman/{jid}/libur')
async def libur_jadwal_taman(jid: str, user=Depends(require_roles('admin', 'super_admin'))):
    """Tandai baris jadwal sebagai LIBUR / tidak masuk. Semua jadwal berikutnya bergeser +1 hari."""
    row = await db.jadwal_taman.find_one({'id': jid})
    if not row:
        raise HTTPException(404, 'Not found')
    await db.jadwal_taman.update_one({'id': jid}, {'$set': {'status': 'libur'}})
    await _geser_jadwal_setelah(row['petugas_id'], row['tanggal'], days=1)
    return _clean(dict(await db.jadwal_taman.find_one({'id': jid})))


class JadwalTamanTambahHariIn(BaseModel):
    after_id: str
    catatan: str = ''


@api.post('/jadwal-taman/tambah-hari')
async def tambah_hari_jadwal_taman(data: JadwalTamanTambahHariIn, user=Depends(require_roles('admin', 'super_admin'))):
    """Sisipkan 1 hari kerja ekstra setelah baris tertentu (area/tugas sama — untuk pekerjaan yang
    ternyata butuh 4-5 hari). Semua jadwal berikutnya bergeser +1 hari dan nomor hari di-renumber."""
    from datetime import datetime as _dt, timedelta as _td
    row = await db.jadwal_taman.find_one({'id': data.after_id})
    if not row:
        raise HTTPException(404, 'Jadwal acuan tidak ditemukan')
    await _geser_jadwal_setelah(row['petugas_id'], row['tanggal'], days=1, renumber=True)
    tgl = (_dt.strptime(row['tanggal'], '%Y-%m-%d').date() + _td(days=1)).strftime('%Y-%m-%d')
    doc = {
        'id': str(uuid.uuid4()),
        'petugas_id': row['petugas_id'],
        'hari_ke': row['hari_ke'] + 1,
        'tanggal': tgl,
        'jam': row.get('jam', '07:00'),
        'area': row.get('area', ''),
        'tugas': row.get('tugas', ''),
        'estimasi_hari': row.get('estimasi_hari', 1),
        'is_lembur': row.get('is_lembur', False),
        'status': 'belum',
        'catatan': data.catatan,
        'created_at': now_utc().isoformat(),
    }
    await db.jadwal_taman.insert_one(doc)
    doc.pop('_id', None)
    return {'ok': True, 'jadwal': _clean(dict(doc))}


class JadwalTamanLanjutIn(BaseModel):
    petugas_id: str
    jam_default: str = '07:00'


@api.post('/jadwal-taman/lanjutkan')
async def lanjutkan_jadwal_taman(data: JadwalTamanLanjutIn, user=Depends(require_roles('admin', 'super_admin'))):
    """Lanjutkan rotasi ke siklus berikutnya (bulan berikutnya): tanggal mulai = sehari setelah
    jadwal terakhir, nomor hari berlanjut, dan semua hari siklus baru dihitung NORMAL (bukan lembur)."""
    from datetime import datetime as _dt, timedelta as _td
    petugas = await db.petugas_layanan.find_one({'id': data.petugas_id})
    if not petugas:
        raise HTTPException(404, 'Petugas tidak ditemukan')
    if petugas.get('jenis') != 'tukang_taman':
        raise HTTPException(400, 'Hanya berlaku untuk petugas jenis tukang_taman')
    last_rows = await db.jadwal_taman.find({'petugas_id': data.petugas_id}).sort('hari_ke', -1).to_list(1)
    if not last_rows:
        raise HTTPException(400, 'Belum ada jadwal — gunakan Generate Jadwal Kerja terlebih dahulu')
    last = last_rows[0]
    cycle = sum(t['estimasi_hari'] for t in JADWAL_TAMAN_TEMPLATE)
    start_hari = last['hari_ke'] + 1
    start_date = _dt.strptime(last['tanggal'], '%Y-%m-%d').date() + _td(days=1)
    docs = []
    for i in range(cycle):
        hari_ke = start_hari + i
        tpl = _template_for_hari(((hari_ke - 1) % cycle) + 1)
        tgl = start_date + _td(days=i)
        docs.append({
            'id': str(uuid.uuid4()),
            'petugas_id': data.petugas_id,
            'hari_ke': hari_ke,
            'tanggal': tgl.strftime('%Y-%m-%d'),
            'jam': data.jam_default,
            'area': tpl['area'],
            'tugas': tpl['tugas'],
            'estimasi_hari': tpl['estimasi_hari'],
            'is_lembur': False,
            'status': 'belum',
            'catatan': '',
            'created_at': now_utc().isoformat(),
        })
    if docs:
        await db.jadwal_taman.insert_many(docs)
    return {'ok': True, 'count': len(docs), 'mulai_hari_ke': start_hari}

@api.get('/jadwal-taman/rekap/{petugas_id}')
async def rekap_jadwal_taman(petugas_id: str, user=Depends(get_current_user)):
    """Ringkasan upah tukang taman: hari kerja normal, lembur, dan total upah harian.
    Basis upah diambil dari settings.upahHarianTukangTaman (default 60000).
    Yang dihitung upahnya adalah entri dengan status='selesai'."""
    rows = await db.jadwal_taman.find({'petugas_id': petugas_id}).sort('hari_ke', 1).to_list(500)
    s = await db.settings.find_one({'id': 'app'}) or {}
    upah_harian = int(s.get('upahHarianTukangTaman') or 60000)
    total_hari = len(rows)
    hari_libur = sum(1 for r in rows if r.get('status') == 'libur')
    hari_normal = sum(1 for r in rows if not r.get('is_lembur') and r.get('status') != 'libur')
    hari_lembur = sum(1 for r in rows if r.get('is_lembur') and r.get('status') != 'libur')
    hari_selesai = sum(1 for r in rows if r.get('status') == 'selesai')
    hari_selesai_normal = sum(1 for r in rows if r.get('status') == 'selesai' and not r.get('is_lembur'))
    hari_selesai_lembur = sum(1 for r in rows if r.get('status') == 'selesai' and r.get('is_lembur'))
    upah_normal = hari_selesai_normal * upah_harian
    upah_lembur = hari_selesai_lembur * upah_harian  # tarif sama, ditandai lembur
    return {
        'petugas_id': petugas_id,
        'upah_harian': upah_harian,
        'total_hari': total_hari,
        'hari_libur': hari_libur,
        'hari_normal': hari_normal,
        'hari_lembur': hari_lembur,
        'hari_selesai': hari_selesai,
        'hari_selesai_normal': hari_selesai_normal,
        'hari_selesai_lembur': hari_selesai_lembur,
        'upah_normal': upah_normal,
        'upah_lembur': upah_lembur,
        'upah_total': upah_normal + upah_lembur,
    }

# ---------- LAPORAN KEGIATAN (Satpam / Tukang Taman / Petugas Sampah) ----------
@api.get('/laporan-kegiatan')
async def list_laporan_kegiatan(tanggal: Optional[str] = None, kategori: Optional[str] = None, user=Depends(get_current_user)):
    q = {}
    if tanggal:
        q['tanggal'] = tanggal
    if kategori:
        q['kategori'] = kategori
    rows = await db.laporan_kegiatan.find(q).sort([('tanggal', -1), ('created_at', -1)]).to_list(500)
    return [_clean(dict(r)) for r in rows]

@api.post('/laporan-kegiatan')
async def create_laporan_kegiatan(data: LaporanKegiatanIn, user=Depends(require_roles('admin', 'super_admin'))):
    doc = {**data.model_dump(), 'id': str(uuid.uuid4()), 'created_by': user.get('name', ''), 'created_at': now_utc().isoformat()}
    await db.laporan_kegiatan.insert_one(doc)
    return _clean(dict(doc))

@api.put('/laporan-kegiatan/{lid}')
async def update_laporan_kegiatan(lid: str, data: LaporanKegiatanPatch, user=Depends(require_roles('admin', 'super_admin'))):
    patch = {k: v for k, v in data.model_dump().items() if v is not None}
    if not patch:
        raise HTTPException(400, 'No changes')
    r = await db.laporan_kegiatan.update_one({'id': lid}, {'$set': patch})
    if r.matched_count == 0:
        raise HTTPException(404, 'Not found')
    return _clean(dict(await db.laporan_kegiatan.find_one({'id': lid})))

@api.delete('/laporan-kegiatan/{lid}')
async def delete_laporan_kegiatan(lid: str, user=Depends(require_roles('admin', 'super_admin'))):
    await db.laporan_kegiatan.delete_one({'id': lid})
    return {'ok': True}

# ---------- IURAN ----------
@api.get('/iuran')
async def list_iuran(user=Depends(get_current_user)):
    rows = await db.iuran.find().to_list(5000)
    return [_clean(dict(r)) for r in rows]

@api.post('/iuran')
async def create_iuran(data: IuranIn, user=Depends(require_roles('admin', 'super_admin'))):
    doc = {**data.model_dump(), 'id': str(uuid.uuid4())}
    await db.iuran.insert_one(doc)
    return _clean(dict(doc))

@api.put('/iuran/{iid}')
async def update_iuran(iid: str, data: IuranPatch, user=Depends(require_roles('admin', 'super_admin'))):
    patch = {k: v for k, v in data.model_dump().items() if v is not None}
    await db.iuran.update_one({'id': iid}, {'$set': patch})
    r = await db.iuran.find_one({'id': iid})
    return _clean(dict(r))

@api.post('/iuran/sync-from-kas')
async def sync_iuran_bulk(user=Depends(require_roles('admin', 'super_admin'))):
    """Loop all kas_tx category 'Iuran K3' and sync iuran collection."""
    txs = await db.kas_tx.find({'kategori': 'Iuran K3'}).to_list(5000)
    count = 0
    for tx in txs:
        await sync_iuran_from_kas(dict(tx))
        count += 1
    return {'ok': True, 'processed': count}

@api.delete('/iuran/{iid}')
async def delete_iuran(iid: str, user=Depends(require_roles('super_admin'))):
    await db.iuran.delete_one({'id': iid})
    return {'ok': True}

@api.post('/iuran/generate')
async def generate_iuran(user=Depends(require_roles('super_admin'))):
    """Idempotent: hanya menambahkan kombinasi (blok, bulan) yang belum ada.
    TIDAK menghapus record existing — pembayaran/status warga aman.
    """
    existing = await db.iuran.find({}, {'blok': 1, 'bulan': 1}).to_list(20000)
    seen = {(e.get('blok'), e.get('bulan')) for e in existing}
    to_insert = [r for r in build_iuran_records() if (r.get('blok'), r.get('bulan')) not in seen]
    if to_insert:
        await db.iuran.insert_many(to_insert)
    return {'ok': True, 'inserted': len(to_insert), 'kept': len(existing), 'count': len(existing) + len(to_insert)}

class KasbonSatpamIn(BaseModel):
    bulan: str  # YYYY-MM
    personel: str
    jumlah: int
    keterangan: str = ''

@api.get('/jadwal-satpam/payroll')
async def payroll_satpam(bulan: str, user=Depends(get_current_user)):
    """Perhitungan upah satpam per bulan (YYYY-MM): shift pagi/malam x tarif + bonus komandan - kasbon."""
    s = await db.settings.find_one({'id': 'app'}) or {}
    upah_pagi = int(s.get('upahSatpamPagi') or 50000)
    upah_malam = int(s.get('upahSatpamMalam') or 65000)
    bonus_komandan = int(s.get('bonusKomandanSatpam') or 300000)
    shifts = await db.jadwal_satpam.find({'tanggal': {'$regex': f'^{bulan}'}}).to_list(100)
    personel_rows = await db.satpam_personel.find().to_list(100)
    p_map = {p.get('nama'): p for p in personel_rows}
    count = {}
    for sh in shifts:
        for nama in sh.get('personel', []):
            c = count.setdefault(nama, {'pagi': 0, 'malam': 0})
            c[sh.get('shift', 'pagi')] = c.get(sh.get('shift', 'pagi'), 0) + 1
    await _auto_import_kasbon()
    kasbon_docs = await db.kasbon_satpam.find({}).to_list(2000)
    potongan_by = {}      # potongan gaji (cicilan) pada bulan ini per personel
    outstanding_by = {}   # sisa kasbon belum lunas (semua bulan) per personel
    for kb in kasbon_docs:
        cic = kb.get('cicilan', [])
        terbayar = sum(int(c.get('jumlah') or 0) for c in cic)
        outstanding_by[kb['personel']] = outstanding_by.get(kb['personel'], 0) + max(int(kb.get('jumlah') or 0) - terbayar, 0)
        pot_bulan = sum(int(c.get('jumlah') or 0) for c in cic if c.get('bulan') == bulan)
        potongan_by[kb['personel']] = potongan_by.get(kb['personel'], 0) + pot_bulan
    names = sorted(set(list(count.keys()) + [p.get('nama') for p in personel_rows if p.get('nama')]))
    items = []
    for nama in names:
        p = p_map.get(nama, {})
        c = count.get(nama, {'pagi': 0, 'malam': 0})
        is_kmd = bool(p.get('is_komandan'))
        u_pagi = c.get('pagi', 0) * upah_pagi
        u_malam = c.get('malam', 0) * upah_malam
        bonus = bonus_komandan if is_kmd else 0
        total = u_pagi + u_malam + bonus
        kasbon = potongan_by.get(nama, 0)
        items.append({
            'nama': nama, 'group_key': p.get('group_key', ''), 'is_komandan': is_kmd,
            'shift_pagi': c.get('pagi', 0), 'shift_malam': c.get('malam', 0),
            'upah_pagi': u_pagi, 'upah_malam': u_malam, 'bonus': bonus,
            'total': total, 'kasbon': kasbon, 'sisa_kasbon': outstanding_by.get(nama, 0), 'sisa': total - kasbon,
        })
    return {
        'bulan': bulan, 'upah_satpam_pagi': upah_pagi, 'upah_satpam_malam': upah_malam,
        'bonus_komandan': bonus_komandan, 'items': items,
        'grand_total': sum(i['total'] for i in items),
        'grand_kasbon': sum(i['kasbon'] for i in items),
        'grand_sisa': sum(i['sisa'] for i in items),
    }

def _kasbon_tx_keterangan(personel: str, keterangan: str) -> str:
    base = f'Kasbon {personel}'
    return f'{base} — {keterangan}' if keterangan else base


def _kasbon_tx_tanggal(bulan: str) -> str:
    """Tanggal transaksi kas: hari ini (WIB) bila masih di bulan yang sama, else tanggal 1 bulan tsb."""
    today = (now_utc() + timedelta(hours=7)).strftime('%Y-%m-%d')
    return today if today.startswith(bulan) else f'{bulan}-01'


async def _auto_import_kasbon():
    """Tarik transaksi kategori 'Kasbon' jenis keluar di Kas RT yang belum tertaut ke kasbon_satpam.
    Personel dicocokkan dari nama pada keterangan — menjadikan Kas RT sumber kebenaran."""
    import re as _re
    txs = await db.kas_tx.find({'kategori': 'Kasbon', 'jenis': 'keluar'}).to_list(2000)
    if not txs:
        return
    personel_rows = await db.satpam_personel.find().to_list(100)
    names = [p.get('nama') for p in personel_rows if p.get('nama')]
    for tx in txs:
        linked = await db.kasbon_satpam.find_one({'kas_tx_id': tx['id']})
        if linked:
            continue
        ket = (tx.get('keterangan') or '').lower()
        match = next((n for n in names if n.lower() in ket), None)
        if not match:
            continue
        ket_clean = _re.sub(r'^kasbon\s+' + _re.escape(match) + r'\s*[—\-]?\s*', '', tx.get('keterangan') or '', flags=_re.IGNORECASE).strip()
        doc = {
            'id': str(uuid.uuid4()),
            'bulan': (tx.get('tanggal') or '')[:7],
            'personel': match,
            'jumlah': int(tx.get('jumlah') or 0),
            'keterangan': ket_clean,
            'cicilan': [],
            'kas_tx_id': tx['id'],
            'created_by': 'Kas RT (otomatis)',
            'created_at': now_utc().isoformat(),
        }
        await db.kasbon_satpam.insert_one(doc)
    # 2) Transaksi MASUK kategori Kasbon (pelunasan/potongan) -> alokasikan sebagai cicilan
    #    ke kasbon outstanding terlama milik personel yang cocok.
    txs_in = await db.kas_tx.find({'kategori': 'Kasbon', 'jenis': 'masuk'}).sort('tanggal', 1).to_list(2000)
    for tx in txs_in:
        used = await db.kasbon_satpam.find_one({'cicilan.kas_tx_id': tx['id']})
        if used:
            continue
        ket = (tx.get('keterangan') or '').lower()
        match = next((n for n in names if n.lower() in ket), None)
        if not match:
            continue
        remaining = int(tx.get('jumlah') or 0)
        kbs = await db.kasbon_satpam.find({'personel': match}).sort('created_at', 1).to_list(50)
        first_alloc = True
        for kb in kbs:
            if remaining <= 0:
                break
            cic = kb.get('cicilan', [])
            terbayar = sum(int(c.get('jumlah') or 0) for c in cic)
            sisa = int(kb.get('jumlah') or 0) - terbayar
            if sisa <= 0:
                continue
            alokasi = min(sisa, remaining)
            cic.append({'ke': len(cic) + 1, 'jumlah': alokasi, 'bulan': (tx.get('tanggal') or '')[:7],
                        'tanggal': tx.get('tanggal'),
                        'kas_tx_id': tx['id'] if first_alloc else None,
                        'created_at': now_utc().isoformat()})
            await db.kasbon_satpam.update_one({'id': kb['id']}, {'$set': {'cicilan': cic}})
            remaining -= alokasi
            first_alloc = False


@api.get('/kasbon-satpam')
async def list_kasbon_satpam(bulan: Optional[str] = None, personel: Optional[str] = None, user=Depends(get_current_user)):
    await _auto_import_kasbon()
    q = {}
    if bulan:
        q['bulan'] = bulan
    if personel:
        q['personel'] = personel
    rows = await db.kasbon_satpam.find(q).sort('created_at', -1).to_list(500)
    return [_clean(dict(r)) for r in rows]


@api.post('/kasbon-satpam')
async def create_kasbon_satpam(data: KasbonSatpamIn, user=Depends(require_roles('admin', 'super_admin'))):
    if data.jumlah <= 0:
        raise HTTPException(400, 'Jumlah kasbon harus lebih dari 0')
    # Catat juga sebagai pengeluaran di Kas RT (kategori 'Kasbon') agar pembukuan sinkron
    tx_doc = {
        'id': str(uuid.uuid4()),
        'tanggal': _kasbon_tx_tanggal(data.bulan),
        'keterangan': _kasbon_tx_keterangan(data.personel, data.keterangan),
        'jenis': 'keluar',
        'jumlah': data.jumlah,
        'kategori': 'Kasbon',
    }
    await db.kas_tx.insert_one(tx_doc)
    doc = {**data.model_dump(), 'id': str(uuid.uuid4()), 'cicilan': [], 'kas_tx_id': tx_doc['id'], 'created_by': user.get('name', ''), 'created_at': now_utc().isoformat()}
    await db.kasbon_satpam.insert_one(doc)
    return _clean(dict(doc))


class KasbonSatpamPatch(BaseModel):
    jumlah: Optional[int] = None
    keterangan: Optional[str] = None


@api.put('/kasbon-satpam/{kid}')
async def update_kasbon_satpam(kid: str, data: KasbonSatpamPatch, user=Depends(require_roles('admin', 'super_admin'))):
    row = await db.kasbon_satpam.find_one({'id': kid})
    if not row:
        raise HTTPException(404, 'Not found')
    patch = {k: v for k, v in data.model_dump().items() if v is not None}
    if not patch:
        raise HTTPException(400, 'No changes')
    if patch.get('jumlah') is not None:
        if patch['jumlah'] <= 0:
            raise HTTPException(400, 'Jumlah kasbon harus lebih dari 0')
        terbayar = sum(int(c.get('jumlah') or 0) for c in row.get('cicilan', []))
        if patch['jumlah'] < terbayar:
            raise HTTPException(400, f'Jumlah kasbon tidak boleh lebih kecil dari total cicilan ({terbayar})')
    await db.kasbon_satpam.update_one({'id': kid}, {'$set': patch})
    # Sinkronkan transaksi kas terkait (buat bila kasbon lama belum tertaut)
    jumlah = patch.get('jumlah', row['jumlah'])
    keterangan = patch.get('keterangan', row.get('keterangan', ''))
    tx_ket = _kasbon_tx_keterangan(row['personel'], keterangan)
    if row.get('kas_tx_id'):
        await db.kas_tx.update_one({'id': row['kas_tx_id']}, {'$set': {'jumlah': jumlah, 'keterangan': tx_ket}})
    else:
        tx_doc = {'id': str(uuid.uuid4()), 'tanggal': _kasbon_tx_tanggal(row['bulan']), 'keterangan': tx_ket,
                  'jenis': 'keluar', 'jumlah': jumlah, 'kategori': 'Kasbon'}
        await db.kas_tx.insert_one(tx_doc)
        await db.kasbon_satpam.update_one({'id': kid}, {'$set': {'kas_tx_id': tx_doc['id']}})
    return _clean(dict(await db.kasbon_satpam.find_one({'id': kid})))


class KasbonCicilanIn(BaseModel):
    jumlah: int
    bulan: str  # bulan potongan gaji (YYYY-MM)


@api.post('/kasbon-satpam/{kid}/cicilan')
async def add_cicilan_kasbon(kid: str, data: KasbonCicilanIn, user=Depends(require_roles('admin', 'super_admin'))):
    """Catat potongan gaji (cicilan) kasbon — otomatis jadi PEMASUKAN di Kas RT dengan keterangan cicilan ke-N."""
    row = await db.kasbon_satpam.find_one({'id': kid})
    if not row:
        raise HTTPException(404, 'Not found')
    if data.jumlah <= 0:
        raise HTTPException(400, 'Jumlah cicilan harus lebih dari 0')
    cic = row.get('cicilan', [])
    terbayar = sum(int(c.get('jumlah') or 0) for c in cic)
    sisa = int(row.get('jumlah') or 0) - terbayar
    if data.jumlah > sisa:
        raise HTTPException(400, f'Cicilan melebihi sisa kasbon ({sisa})')
    ke = len(cic) + 1
    tx_doc = {
        'id': str(uuid.uuid4()),
        'tanggal': _kasbon_tx_tanggal(data.bulan),
        'keterangan': f"Cicilan Kasbon ke-{ke} {row['personel']}",
        'jenis': 'masuk',
        'jumlah': data.jumlah,
        'kategori': 'Kasbon',
    }
    await db.kas_tx.insert_one(tx_doc)
    cic.append({'ke': ke, 'jumlah': data.jumlah, 'bulan': data.bulan, 'tanggal': tx_doc['tanggal'],
                'kas_tx_id': tx_doc['id'], 'created_at': now_utc().isoformat()})
    await db.kasbon_satpam.update_one({'id': kid}, {'$set': {'cicilan': cic}})
    return _clean(dict(await db.kasbon_satpam.find_one({'id': kid})))


@api.delete('/kasbon-satpam/{kid}/cicilan/{ke}')
async def delete_cicilan_kasbon(kid: str, ke: int, user=Depends(require_roles('admin', 'super_admin'))):
    row = await db.kasbon_satpam.find_one({'id': kid})
    if not row:
        raise HTTPException(404, 'Not found')
    cic = row.get('cicilan', [])
    target = next((c for c in cic if c.get('ke') == ke), None)
    if not target:
        raise HTTPException(404, 'Cicilan tidak ditemukan')
    if target.get('kas_tx_id'):
        await db.kas_tx.delete_one({'id': target['kas_tx_id']})
    # Hapus + rapikan nomor urut cicilan (beserta keterangan tx terkait)
    cic = [c for c in cic if c.get('ke') != ke]
    for i, c in enumerate(cic, start=1):
        if c.get('ke') != i:
            c['ke'] = i
            if c.get('kas_tx_id'):
                await db.kas_tx.update_one({'id': c['kas_tx_id']}, {'$set': {'keterangan': f"Cicilan Kasbon ke-{i} {row['personel']}"}})
    await db.kasbon_satpam.update_one({'id': kid}, {'$set': {'cicilan': cic}})
    return _clean(dict(await db.kasbon_satpam.find_one({'id': kid})))


@api.delete('/kasbon-satpam/{kid}')
async def delete_kasbon_satpam(kid: str, user=Depends(require_roles('admin', 'super_admin'))):
    row = await db.kasbon_satpam.find_one({'id': kid})
    if row:
        if row.get('kas_tx_id'):
            # Hapus juga catatan pengeluaran di Kas RT agar saldo kembali benar
            await db.kas_tx.delete_one({'id': row['kas_tx_id']})
        for c in row.get('cicilan', []):
            if c.get('kas_tx_id'):
                await db.kas_tx.delete_one({'id': c['kas_tx_id']})
    await db.kasbon_satpam.delete_one({'id': kid})
    return {'ok': True}

@api.get('/blok')
async def list_blok():
    rows = await db.blok.find().to_list(500)
    return [_clean(dict(r)) for r in rows]

DEFAULT_KAS_KATEGORI = ['Iuran K3', 'Sumbangan 17an', 'Gaji Satpam', 'Kasbon', 'Operasional', 'Perbaikan', 'HUT RI', 'Konsumsi', 'Utilitas', 'Retribusi', 'Admin Bank', 'Sosial', 'Transfer Awal', 'Catatan', 'Lainnya']
PROTECTED_KAS_KATEGORI = {'Iuran K3'}  # dipakai logika sync iuran — jangan dihapus/diubah namanya


async def _get_kas_kategori():
    s = await db.settings.find_one({'id': 'app'}) or {}
    lst = s.get('kasKategoriList')
    if not lst:
        lst = list(DEFAULT_KAS_KATEGORI)
        await db.settings.update_one({'id': 'app'}, {'$set': {'kasKategoriList': lst}}, upsert=True)
    return lst


class KasKategoriIn(BaseModel):
    nama: str

class KasKategoriRenameIn(BaseModel):
    lama: str
    baru: str


@api.get('/kas-kategori')
async def list_kas_kategori(user=Depends(get_current_user)):
    return await _get_kas_kategori()


@api.post('/kas-kategori')
async def add_kas_kategori(data: KasKategoriIn, user=Depends(require_roles('admin', 'super_admin'))):
    nama = data.nama.strip()
    if not nama:
        raise HTTPException(400, 'Nama kategori wajib diisi')
    lst = await _get_kas_kategori()
    if nama.lower() in [k.lower() for k in lst]:
        raise HTTPException(400, 'Kategori sudah ada')
    lst.append(nama)
    await db.settings.update_one({'id': 'app'}, {'$set': {'kasKategoriList': lst}}, upsert=True)
    return {'ok': True, 'list': lst}


@api.put('/kas-kategori/rename')
async def rename_kas_kategori(data: KasKategoriRenameIn, user=Depends(require_roles('admin', 'super_admin'))):
    lama = data.lama.strip()
    baru = data.baru.strip()
    if not baru:
        raise HTTPException(400, 'Nama baru wajib diisi')
    if lama in PROTECTED_KAS_KATEGORI:
        raise HTTPException(400, f'Kategori "{lama}" dipakai sistem (sync iuran) dan tidak bisa diubah namanya')
    lst = await _get_kas_kategori()
    if lama not in lst:
        raise HTTPException(404, 'Kategori tidak ditemukan')
    if baru.lower() in [k.lower() for k in lst if k != lama]:
        raise HTTPException(400, 'Nama baru sudah dipakai kategori lain')
    lst = [baru if k == lama else k for k in lst]
    await db.settings.update_one({'id': 'app'}, {'$set': {'kasKategoriList': lst}}, upsert=True)
    # Cascade: semua transaksi lama ikut berganti kategori agar laporan tetap akurat
    r = await db.kas_tx.update_many({'kategori': lama}, {'$set': {'kategori': baru}})
    return {'ok': True, 'list': lst, 'transaksi_terupdate': r.modified_count}


@api.delete('/kas-kategori/{nama}')
async def delete_kas_kategori(nama: str, user=Depends(require_roles('admin', 'super_admin'))):
    from urllib.parse import unquote
    nama = unquote(nama).strip()
    if nama in PROTECTED_KAS_KATEGORI:
        raise HTTPException(400, f'Kategori "{nama}" dipakai sistem (sync iuran) dan tidak bisa dihapus')
    lst = await _get_kas_kategori()
    if nama not in lst:
        raise HTTPException(404, 'Kategori tidak ditemukan')
    dipakai = await db.kas_tx.count_documents({'kategori': nama})
    lst = [k for k in lst if k != nama]
    await db.settings.update_one({'id': 'app'}, {'$set': {'kasKategoriList': lst}}, upsert=True)
    return {'ok': True, 'list': lst, 'transaksi_terpengaruh': dipakai}


# ---------- KAS ----------
@api.get('/kas')
async def get_kas(bulan: Optional[str] = None, user=Depends(get_current_user)):
    """bulan format YYYY-MM. If provided, filter tx to that month.
    saldoAwal = opening ledger balance (settings.saldoAwalKas) + all tx BEFORE the month.
    saldoAkhir = saldoAwal + net of THIS month's filtered tx.
    """
    settings_doc = await db.settings.find_one({'id': 'app'}) or {}
    ledger_opening = int(settings_doc.get('saldoAwalKas', 0) or 0)

    q = {}
    if bulan:
        q = {'tanggal': {'$regex': f'^{bulan}'}}
    tx = await db.kas_tx.find(q).sort('tanggal', 1).to_list(5000)
    tx = [_clean(dict(t)) for t in tx]

    pemasukan = sum(t['jumlah'] for t in tx if t['jenis'] == 'masuk')
    pengeluaran = sum(t['jumlah'] for t in tx if t['jenis'] == 'keluar')

    if bulan:
        # Sum net of transactions strictly BEFORE this month
        prev_agg = await db.kas_tx.aggregate([
            {'$match': {'tanggal': {'$lt': f'{bulan}-01'}}},
            {'$group': {'_id': '$jenis', 'total': {'$sum': '$jumlah'}}}
        ]).to_list(10)
        prev_map = {r['_id']: r['total'] for r in prev_agg}
        saldoAwal = ledger_opening + prev_map.get('masuk', 0) - prev_map.get('keluar', 0)
        saldoAkhir = saldoAwal + pemasukan - pengeluaran
    else:
        saldoAwal = ledger_opening
        saldoAkhir = saldoAwal + pemasukan - pengeluaran

    return {'saldoAwal': saldoAwal, 'ledgerOpening': ledger_opening,
            'pemasukan': pemasukan, 'pengeluaran': pengeluaran,
            'saldoAkhir': saldoAkhir, 'transaksi': tx}

BULAN_ID_LIST = ['Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni', 'Juli', 'Agustus', 'September', 'Oktober', 'November', 'Desember']

async def sync_iuran_from_kas(tx: dict):
    """Auto-mark iuran as 'lunas' when kas_tx is category 'Iuran K3' AND jenis 'masuk'.
    Parses blok names and month(s) from keterangan.
    """
    import re as _re
    if tx.get('kategori') != 'Iuran K3':
        return
    # Only real inflows (payments received) mark iuran as lunas.
    # Prevents a mistakenly-entered outflow from crediting a resident.
    if tx.get('jenis') != 'masuk':
        return
    ket = tx.get('keterangan', '')
    tanggal = tx.get('tanggal', '')
    try:
        year_tx = int(tanggal.split('-')[0])
        month_tx_idx = int(tanggal.split('-')[1]) - 1
    except Exception:
        return
    # Extract blok names by matching against master
    all_bloks = [b['blok'] for b in await db.blok.find().to_list(500)]
    # Sort by length desc so longer names (A1a) match before shorter (A1)
    all_bloks_sorted = sorted(all_bloks, key=lambda x: -len(x))
    found_bloks = []
    remaining = ket
    for bk in all_bloks_sorted:
        # Match with word boundary or after "Blok "
        pattern = r'(?:Blok\s+|,\s*|\+\s*|-\s*|\s)' + _re.escape(bk) + r'(?![a-zA-Z0-9])'
        if _re.search(pattern, ket):
            found_bloks.append(bk)
    if not found_bloks:
        return
    # Extract month(s). Default = tanggal month.
    months_found = []
    # Range like "Juli s.d. Desember" or "Juli-Desember"
    range_match = _re.search(r'(' + '|'.join(BULAN_ID_LIST) + r')\s*(?:s\.d\.?|s/d|sampai|-)\s*(' + '|'.join(BULAN_ID_LIST) + r')', ket, _re.IGNORECASE)
    if range_match:
        m1 = BULAN_ID_LIST.index(range_match.group(1).capitalize())
        m2 = BULAN_ID_LIST.index(range_match.group(2).capitalize())
        for m in range(min(m1, m2), max(m1, m2) + 1):
            months_found.append(BULAN_ID_LIST[m])
    else:
        # Multiple month names separated by + or ,
        for m in BULAN_ID_LIST:
            if _re.search(r'\b' + m + r'\b', ket, _re.IGNORECASE):
                months_found.append(m)
        # If any month is prefixed by '+' or 'dan' (e.g. "(+September)"),
        # the transaction's own month is implicitly included too.
        additive_pattern = _re.compile(
            r'(?:\+|&|dan)\s*(?:' + '|'.join(BULAN_ID_LIST) + r')',
            _re.IGNORECASE,
        )
        if months_found and additive_pattern.search(ket):
            tx_month = BULAN_ID_LIST[month_tx_idx]
            if tx_month not in months_found:
                months_found.insert(0, tx_month)
    if not months_found:
        months_found = [BULAN_ID_LIST[month_tx_idx]]
    tanggal_bayar = tanggal
    # Update iuran records
    for bk in found_bloks:
        for mname in months_found:
            await db.iuran.update_one(
                {'blok': bk, 'bulan': f'{mname} {year_tx}'},
                {'$set': {'status': 'lunas', 'tanggal': tanggal_bayar, 'metode': 'Transfer'}},
            )

@api.post('/kas/transaksi')
async def create_kas_tx(data: KasTxIn, user=Depends(require_roles('admin', 'super_admin'))):
    doc = {**data.model_dump(), 'id': str(uuid.uuid4())}
    await db.kas_tx.insert_one(doc)
    await sync_iuran_from_kas(doc)
    return _clean(dict(doc))

@api.put('/kas/transaksi/{tid}')
async def update_kas_tx(tid: str, data: KasTxPatch, user=Depends(require_roles('admin', 'super_admin'))):
    patch = {k: v for k, v in data.model_dump().items() if v is not None}
    if not patch:
        raise HTTPException(400, 'No changes')
    r = await db.kas_tx.update_one({'id': tid}, {'$set': patch})
    if r.matched_count == 0:
        raise HTTPException(404, 'Not found')
    doc = await db.kas_tx.find_one({'id': tid})
    await sync_iuran_from_kas(dict(doc))
    return _clean(dict(doc))

@api.delete('/kas/transaksi/{tid}')
async def delete_kas_tx(tid: str, user=Depends(require_roles('admin', 'super_admin'))):
    r = await db.kas_tx.delete_one({'id': tid})
    if r.deleted_count == 0:
        raise HTTPException(404, 'Not found')
    return {'ok': True}

# ---------- LAPORAN ----------
@api.get('/laporan')
async def list_laporan(user=Depends(get_current_user)):
    rows = await db.laporan.find().sort('tanggal', -1).to_list(1000)
    return [_clean(dict(r)) for r in rows]

@api.post('/laporan')
async def create_laporan(data: LaporanIn, user=Depends(get_current_user)):
    doc = {**data.model_dump(), 'id': str(uuid.uuid4()), 'pelapor': user['name'], 'blok': user.get('blok', '-'), 'status': 'baru', 'tanggal': datetime.utcnow().strftime('%Y-%m-%d')}
    await db.laporan.insert_one(doc)
    return _clean(dict(doc))

@api.put('/laporan/{lid}')
async def update_laporan(lid: str, data: LaporanPatch, user=Depends(require_roles('admin', 'super_admin'))):
    await db.laporan.update_one({'id': lid}, {'$set': {'status': data.status}})
    r = await db.laporan.find_one({'id': lid})
    return _clean(dict(r))

# ---------- KEGIATAN ----------
@api.get('/kegiatan')
async def list_kegiatan():
    rows = await db.kegiatan.find().to_list(1000)
    return [_clean(dict(r)) for r in rows]

@api.post('/kegiatan')
async def create_kegiatan(data: KegiatanIn, user=Depends(require_roles('admin', 'super_admin'))):
    doc = {**data.model_dump(), 'id': str(uuid.uuid4())}
    await db.kegiatan.insert_one(doc)
    return _clean(dict(doc))

@api.put('/kegiatan/{kid}')
async def update_kegiatan(kid: str, data: KegiatanPatch, user=Depends(require_roles('admin', 'super_admin'))):
    patch = {k: v for k, v in data.model_dump().items() if v is not None}
    if not patch:
        raise HTTPException(400, 'No changes')
    r = await db.kegiatan.update_one({'id': kid}, {'$set': patch})
    if r.matched_count == 0:
        raise HTTPException(404, 'Not found')
    doc = await db.kegiatan.find_one({'id': kid})
    return _clean(dict(doc))

@api.delete('/kegiatan/{kid}')
async def delete_kegiatan(kid: str, user=Depends(require_roles('admin', 'super_admin'))):
    await db.kegiatan.delete_one({'id': kid})
    return {'ok': True}

# ---------- SPONSOR ----------
@api.get('/sponsors')
async def list_sponsors():
    rows = await db.sponsors.find().sort('startDate', 1).to_list(500)
    return [_clean(dict(r)) for r in rows]

@api.post('/sponsors')
async def create_sponsor(data: SponsorIn, user=Depends(require_roles('admin', 'super_admin'))):
    doc = {**data.model_dump(), 'id': str(uuid.uuid4())}
    await db.sponsors.insert_one(doc)
    return _clean(dict(doc))

@api.put('/sponsors/{sid}')
async def update_sponsor(sid: str, data: SponsorPatch, user=Depends(require_roles('admin', 'super_admin'))):
    patch = {k: v for k, v in data.model_dump().items() if v is not None}
    if not patch:
        raise HTTPException(400, 'No changes')
    r = await db.sponsors.update_one({'id': sid}, {'$set': patch})
    if r.matched_count == 0:
        raise HTTPException(404, 'Not found')
    return _clean(dict(await db.sponsors.find_one({'id': sid})))

@api.delete('/sponsors/{sid}')
async def delete_sponsor(sid: str, user=Depends(require_roles('admin', 'super_admin'))):
    await db.sponsors.delete_one({'id': sid})
    return {'ok': True}


# ---------- GALERI ----------
@api.get('/galeri')
async def list_galeri():
    rows = await db.galeri.find().sort('date', -1).to_list(1000)
    return [_clean(dict(r)) for r in rows]

@api.post('/galeri')
async def create_galeri(data: GaleriIn, user=Depends(require_roles('admin', 'super_admin'))):
    doc = {**data.model_dump(), 'id': str(uuid.uuid4())}
    await db.galeri.insert_one(doc)
    return _clean(dict(doc))

@api.put('/galeri/{gid}')
async def update_galeri(gid: str, data: GaleriPatch, user=Depends(require_roles('admin', 'super_admin'))):
    patch = {k: v for k, v in data.model_dump().items() if v is not None}
    await db.galeri.update_one({'id': gid}, {'$set': patch})
    r = await db.galeri.find_one({'id': gid})
    return _clean(dict(r))

@api.delete('/galeri/{gid}')
async def delete_galeri(gid: str, user=Depends(require_roles('admin', 'super_admin'))):
    await db.galeri.delete_one({'id': gid})
    return {'ok': True}

# ---------- SURAT ----------
@api.get('/surat')
async def list_surat(user=Depends(get_current_user)):
    rows = await db.surat.find().sort('tanggal', -1).to_list(1000)
    return [_clean(dict(r)) for r in rows]

@api.post('/surat')
async def create_surat(data: SuratIn, user=Depends(get_current_user)):
    doc = {**data.model_dump(), 'id': str(uuid.uuid4()), 'pemohon': user['name'], 'status': 'proses', 'tanggal': datetime.utcnow().strftime('%Y-%m-%d')}
    await db.surat.insert_one(doc)
    return _clean(dict(doc))

@api.put('/surat/{sid}')
async def update_surat(sid: str, data: SuratPatch, user=Depends(require_roles('admin', 'super_admin'))):
    await db.surat.update_one({'id': sid}, {'$set': {'status': data.status}})
    r = await db.surat.find_one({'id': sid})
    return _clean(dict(r))

# ---------- UMKM ----------
@api.get('/umkm')
async def list_umkm():
    rows = await db.umkm.find().to_list(1000)
    return [_clean(dict(r)) for r in rows]

@api.post('/umkm')
async def create_umkm(data: UmkmIn, user=Depends(get_current_user)):
    doc = {**data.model_dump(), 'id': str(uuid.uuid4())}
    await db.umkm.insert_one(doc)
    return _clean(dict(doc))

@api.put('/umkm/{uid}')
async def update_umkm(uid: str, data: UmkmPatch, user=Depends(require_roles('admin', 'super_admin'))):
    patch = {k: v for k, v in data.model_dump().items() if v is not None}
    await db.umkm.update_one({'id': uid}, {'$set': patch})
    r = await db.umkm.find_one({'id': uid})
    return _clean(dict(r))

@api.delete('/umkm/{uid}')
async def delete_umkm(uid: str, user=Depends(require_roles('admin', 'super_admin'))):
    await db.umkm.delete_one({'id': uid})
    return {'ok': True}

# ---------- KONTAK ----------
@api.get('/kontak')
async def list_kontak():
    rows = await db.kontak.find().to_list(1000)
    return [_clean(dict(r)) for r in rows]

@api.post('/kontak')
async def create_kontak(data: KontakIn, user=Depends(require_roles('admin', 'super_admin'))):
    doc = {**data.model_dump(), 'id': str(uuid.uuid4())}
    await db.kontak.insert_one(doc)
    return _clean(dict(doc))

@api.put('/kontak/{kid}')
async def update_kontak(kid: str, data: KontakPatch, user=Depends(require_roles('admin', 'super_admin'))):
    patch = {k: v for k, v in data.model_dump().items() if v is not None}
    await db.kontak.update_one({'id': kid}, {'$set': patch})
    r = await db.kontak.find_one({'id': kid})
    return _clean(dict(r))

@api.delete('/kontak/{kid}')
async def delete_kontak(kid: str, user=Depends(require_roles('admin', 'super_admin'))):
    await db.kontak.delete_one({'id': kid})
    return {'ok': True}

# ---------- JADWAL SATPAM ----------
@api.get('/satpam/groups')
async def get_satpam_groups():
    return SATPAM_GROUPS

# ---------- SATPAM PERSONEL ----------
@api.get('/satpam/personel')
async def list_satpam_personel():
    rows = await db.satpam_personel.find().to_list(100)
    return [_clean(dict(r)) for r in rows]

@api.post('/satpam/personel')
async def create_satpam_personel(data: SatpamPersonelIn, user=Depends(require_roles('admin', 'super_admin'))):
    doc = {**data.model_dump(), 'id': str(uuid.uuid4())}
    await db.satpam_personel.insert_one(doc)
    return _clean(dict(doc))

@api.put('/satpam/personel/{pid}')
async def update_satpam_personel(pid: str, data: SatpamPersonelPatch, user=Depends(require_roles('admin', 'super_admin'))):
    patch = {k: v for k, v in data.model_dump().items() if v is not None}
    await db.satpam_personel.update_one({'id': pid}, {'$set': patch})
    r = await db.satpam_personel.find_one({'id': pid})
    return _clean(dict(r))

@api.delete('/satpam/personel/{pid}')
async def delete_satpam_personel(pid: str, user=Depends(require_roles('super_admin'))):
    await db.satpam_personel.delete_one({'id': pid})
    return {'ok': True}

# ---------- KAS MONTHLY CHART ----------
@api.get('/kas/chart')
async def kas_chart(bulan: Optional[str] = None):
    """Group by kategori for a bulan (YYYY-MM). Public."""
    q = {}
    if bulan:
        q = {'tanggal': {'$regex': f'^{bulan}'}}
    tx = await db.kas_tx.find(q).to_list(5000)
    agg = {}
    for t in tx:
        k = t.get('kategori', 'Lainnya')
        if k not in agg:
            agg[k] = {'kategori': k, 'masuk': 0, 'keluar': 0}
        if t.get('jenis') == 'masuk':
            agg[k]['masuk'] += t.get('jumlah', 0)
        else:
            agg[k]['keluar'] += t.get('jumlah', 0)
    return sorted(agg.values(), key=lambda x: -(x['masuk'] + x['keluar']))

@api.get('/jadwal-satpam')
async def list_jadwal_satpam(bulan: Optional[str] = None):
    """bulan format: YYYY-MM (e.g., 2025-08). If not provided returns all."""
    q = {}
    if bulan:
        q = {'tanggal': {'$regex': f'^{bulan}'}}
    rows = await db.jadwal_satpam.find(q).sort('tanggal', 1).to_list(2000)
    return [_clean(dict(r)) for r in rows]

@api.post('/jadwal-satpam')
async def create_jadwal_satpam(data: JadwalSatpamIn, user=Depends(require_roles('admin', 'super_admin'))):
    doc = {**data.model_dump(), 'id': str(uuid.uuid4())}
    await db.jadwal_satpam.insert_one(doc)
    return _clean(dict(doc))

@api.put('/jadwal-satpam/{sid}')
async def update_jadwal_satpam(sid: str, data: JadwalSatpamPatch, user=Depends(require_roles('admin', 'super_admin'))):
    patch = {k: v for k, v in data.model_dump().items() if v is not None}
    await db.jadwal_satpam.update_one({'id': sid}, {'$set': patch})
    r = await db.jadwal_satpam.find_one({'id': sid})
    return _clean(dict(r))

@api.delete('/jadwal-satpam/{sid}')
async def delete_jadwal_satpam(sid: str, user=Depends(require_roles('super_admin'))):
    await db.jadwal_satpam.delete_one({'id': sid})
    return {'ok': True}

@api.post('/jadwal-satpam/generate')
async def regenerate_jadwal_satpam(user=Depends(require_roles('super_admin'))):
    await db.jadwal_satpam.delete_many({})
    records = build_jadwal_satpam()
    await db.jadwal_satpam.insert_many(records)
    return {'ok': True, 'count': len(records)}

# ---------- APP STARTUP / SHUTDOWN ----------
BULAN_ID_NAMES = ['Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni', 'Juli', 'Agustus', 'September', 'Oktober', 'November', 'Desember']

@app.on_event('startup')
async def on_startup():
    # Initialize object storage (survives re-publish)
    try:
        init_storage()
    except Exception as e:
        logger.error(f'Object storage init failed: {e}')

app.include_router(api)
_cors_kwargs = dict(
    allow_credentials=True,
    allow_methods=['GET', 'POST', 'PUT', 'PATCH', 'DELETE', 'OPTIONS'],
    allow_headers=['Accept', 'Content-Type', 'Authorization'],
    max_age=600,
)
if ALLOWED_ORIGIN_REGEX:
    app.add_middleware(CORSMiddleware, allow_origin_regex=ALLOWED_ORIGIN_REGEX, **_cors_kwargs)
else:
    app.add_middleware(CORSMiddleware, allow_origins=ALLOWED_ORIGINS, **_cors_kwargs)

@app.on_event('shutdown')
async def shutdown():
    client.close()
