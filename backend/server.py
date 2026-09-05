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
from fonnte import fonnte_send, normalize_id_phone, build_reminder_message, render_reminder_template, build_reminder_context, DEFAULT_REMINDER_TEMPLATE, now_utc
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
    reminderTemplate: Optional[str] = None
    saldoAwalKas: Optional[int] = None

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

class ReminderSendIn(BaseModel):
    blok: str
    bulan: str  # e.g. "Agustus 2026"

class ReminderBulkIn(BaseModel):
    bulan: str
    force: bool = False  # if False, skip bloks already messaged this bulan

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

class SatpamPersonelPatch(BaseModel):
    nama: Optional[str] = None
    kontak: Optional[str] = None
    group_key: Optional[str] = None
    foto: Optional[str] = None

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
    if await db.iuran.count_documents({}) < 100:
        # Regenerate from blok master (Jan 2025 - Dec 2026)
        await db.iuran.delete_many({})
        await db.iuran.insert_many(build_iuran_records())
        logger.info('Iuran records regenerated from BLOK_MASTER')
    if await db.blok.count_documents({}) == 0:
        await db.blok.insert_many([{**b, 'id': b['blok']} for b in BLOK_MASTER])
    if await db.jadwal_satpam.count_documents({}) == 0:
        await db.jadwal_satpam.insert_many(build_jadwal_satpam())
        logger.info('Jadwal Satpam seeded (Aug 2025 - Dec 2026)')
    if await db.satpam_personel.count_documents({}) == 0:
        await db.satpam_personel.insert_many([{**p, 'id': str(uuid.uuid4())} for p in SEED_SATPAM_PERSONEL])
        logger.info('Satpam personel seeded')
    if await db.kas_tx.count_documents({}) < 20:
        # Reseed with detailed Aug 2026 data
        await db.kas_tx.delete_many({})
        docs = []
        for tx in SEED_KAS:
            d = dict(tx)
            if 'id' not in d:
                d['id'] = str(uuid.uuid4())
            if 'kategori' not in d:
                d['kategori'] = 'Lainnya'
            docs.append(d)
        await db.kas_tx.insert_many(docs)
        logger.info(f'Kas transactions reseeded: {len(docs)}')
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
    # Unique index on reminder_sends: prevent double-sending per (blok, bulan)
    try:
        await db.reminder_sends.create_index([('blok', 1), ('bulan', 1)], unique=True)
    except Exception as e:
        logger.warning(f'reminder_sends index: {e}')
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

    # Kontak Pos Satpam: prefer live from kontak collection, fallback settings
    kontak_satpam = await db.kontak.find_one({'$or': [{'nama': {'$regex': 'Satpam', '$options': 'i'}}, {'kategori': {'$regex': 'Keamanan|Satpam', '$options': 'i'}}]})
    pos_satpam_live = (kontak_satpam or {}).get('nomor')
    # Settings
    s = await db.settings.find_one({'id': 'app'}) or {}
    return {
        'kas': {'pemasukan': masuk, 'pengeluaran': keluar, 'saldoAkhir': masuk - keluar},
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
    await db.iuran.delete_many({})
    records = build_iuran_records()
    await db.iuran.insert_many(records)
    return {'ok': True, 'count': len(records)}

# ---------- REMINDER IURAN (Fonnte WhatsApp) ----------
async def _send_iuran_reminder(blok: str, bulan: str, actor: str = 'system', force: bool = False) -> dict:
    """Send WA reminder for one blok+bulan. Idempotent per (blok, bulan) unless force=True.
    Returns {'ok': bool, 'blok', 'bulan', 'phone'?, 'error'?, 'already_sent'?, 'raw'?}
    """
    # Skip if already lunas
    iuran = await db.iuran.find_one({'blok': blok, 'bulan': bulan})
    if not iuran:
        return {'ok': False, 'blok': blok, 'bulan': bulan, 'error': 'iuran record not found'}
    if iuran.get('status') == 'lunas':
        return {'ok': False, 'blok': blok, 'bulan': bulan, 'error': 'sudah lunas, tidak perlu reminder'}

    # Idempotency: skip if already sent successfully this bulan (unless force)
    if not force:
        existing = await db.reminder_sends.find_one({'blok': blok, 'bulan': bulan, 'status': 'sent'})
        if existing:
            return {'ok': False, 'blok': blok, 'bulan': bulan, 'error': 'reminder sudah pernah dikirim bulan ini', 'already_sent': True}

    # Get phone from warga_info
    winfo = await db.warga_info.find_one({'blok': blok})
    phone_raw = (winfo or {}).get('phone', '').strip()
    if not phone_raw:
        return {'ok': False, 'blok': blok, 'bulan': bulan, 'error': 'nomor WhatsApp warga belum diisi di Data Warga'}
    try:
        phone = normalize_id_phone(phone_raw)
    except ValueError as e:
        return {'ok': False, 'blok': blok, 'bulan': bulan, 'error': str(e)}

    # Compose message using app settings + custom template
    s = await db.settings.find_one({'id': 'app'}) or {}
    app_name = s.get('appName') or 'WARGA RT DM RESIDENCE'
    ctx = build_reminder_context(
        app_name=app_name,
        blok=blok,
        bulan=bulan,
        jumlah=int(iuran.get('jumlah', 0)),
        nama=(winfo or {}).get('nama', ''),
        bank_name=s.get('bankName', ''),
        bank_account=s.get('bankAccount', ''),
        bank_holder=s.get('bankHolder', ''),
    )
    template = s.get('reminderTemplate') or DEFAULT_REMINDER_TEMPLATE
    msg = render_reminder_template(template, ctx)

    # Send via Fonnte (or dry-run)
    result = await fonnte_send(phone, msg)

    # Log to reminder_sends
    record = {
        'id': str(uuid.uuid4()),
        'blok': blok,
        'bulan': bulan,
        'phone': phone,
        'status': 'sent' if result['ok'] else 'failed',
        'error': result.get('error'),
        'raw': result.get('raw'),
        'actor': actor,
        'created_at': now_utc().isoformat(),
    }
    try:
        # If a prior record exists, upsert (force=True path or retry after failure)
        await db.reminder_sends.update_one(
            {'blok': blok, 'bulan': bulan},
            {'$set': record},
            upsert=True,
        )
    except Exception as e:
        logger.warning(f'reminder_sends log write failed: {e}')

    out = {'ok': result['ok'], 'blok': blok, 'bulan': bulan, 'phone': phone}
    if not result['ok']:
        out['error'] = result.get('error')
    return out


@api.post('/iuran/reminder/send')
async def send_reminder(data: ReminderSendIn, user=Depends(require_roles('admin', 'super_admin'))):
    return await _send_iuran_reminder(data.blok, data.bulan, actor=user.get('email', 'admin'), force=True)


@api.post('/iuran/reminder/bulk')
async def send_reminder_bulk(data: ReminderBulkIn, user=Depends(require_roles('admin', 'super_admin'))):
    """Send reminder to ALL blok with status 'belum' for the given bulan."""
    belum = await db.iuran.find({'bulan': data.bulan, 'status': 'belum'}).to_list(500)
    sent, skipped, failed = [], [], []
    for row in belum:
        blok = row.get('blok')
        r = await _send_iuran_reminder(blok, data.bulan, actor=user.get('email', 'admin'), force=data.force)
        if r['ok']:
            sent.append(blok)
        elif r.get('already_sent'):
            skipped.append({'blok': blok, 'reason': 'already sent'})
        else:
            failed.append({'blok': blok, 'reason': r.get('error')})
    return {'ok': True, 'bulan': data.bulan, 'total': len(belum), 'sent': sent, 'skipped': skipped, 'failed': failed}


@api.get('/iuran/reminder/history')
async def reminder_history(bulan: Optional[str] = None, user=Depends(require_roles('admin', 'super_admin'))):
    q = {}
    if bulan:
        q['bulan'] = bulan
    rows = await db.reminder_sends.find(q).sort('created_at', -1).to_list(1000)
    return [_clean(dict(r)) for r in rows]

@api.get('/iuran/reminder/device-status')
async def reminder_device_status(user=Depends(require_roles('admin', 'super_admin'))):
    """Cek status device Fonnte (connected/disconnect, quota, expired)."""
    import httpx as _httpx
    token = os.environ.get('FONNTE_TOKEN', '')
    if not token:
        return {'ok': False, 'error': 'FONNTE_TOKEN belum diset di .env'}
    try:
        async with _httpx.AsyncClient(timeout=_httpx.Timeout(10.0)) as http:
            r = await http.post('https://api.fonnte.com/device', headers={'Authorization': token})
        d = r.json()
        if d.get('status') is not True:
            return {'ok': False, 'error': d.get('reason', 'unknown'), 'raw': d}
        return {
            'ok': True,
            'device': d.get('device'),
            'name': d.get('name'),
            'device_status': d.get('device_status'),
            'connected': d.get('device_status') == 'connect',
            'quota': d.get('quota'),
            'messages': d.get('messages'),
            'package': d.get('package'),
            'expired': d.get('expired'),
            'dry_run': os.environ.get('FONNTE_DRY_RUN', 'false').lower() == 'true',
        }
    except Exception as e:
        return {'ok': False, 'error': str(e)}

class ReminderTemplatePreviewIn(BaseModel):
    template: str
    blok: str = 'A5'
    bulan: str = 'Agustus 2026'
    jumlah: int = 150000
    nama: str = 'Warga'

REMINDER_PLACEHOLDERS = [
    {'key': 'appName', 'label': 'Nama Aplikasi', 'example': 'WARGA RT DM RESIDENCE'},
    {'key': 'blok', 'label': 'Kode Blok', 'example': 'A5'},
    {'key': 'bulan', 'label': 'Periode Bulan', 'example': 'Agustus 2026'},
    {'key': 'jumlah', 'label': 'Nominal (terformat)', 'example': 'Rp 150.000'},
    {'key': 'jumlahAngka', 'label': 'Nominal (angka)', 'example': '150000'},
    {'key': 'nama', 'label': 'Nama Warga', 'example': 'Bpk. Budi'},
    {'key': 'bankName', 'label': 'Nama Bank', 'example': 'Bank Syariah Indonesia (BSI)'},
    {'key': 'bankAccount', 'label': 'No. Rekening', 'example': '7090123456'},
    {'key': 'bankHolder', 'label': 'Atas Nama Rek.', 'example': 'Warga RT DMR'},
]

@api.get('/iuran/reminder/template')
async def get_reminder_template(user=Depends(require_roles('admin', 'super_admin'))):
    s = await db.settings.find_one({'id': 'app'}) or {}
    return {
        'template': s.get('reminderTemplate') or DEFAULT_REMINDER_TEMPLATE,
        'default': DEFAULT_REMINDER_TEMPLATE,
        'placeholders': REMINDER_PLACEHOLDERS,
        'is_custom': bool(s.get('reminderTemplate')),
    }

@api.post('/iuran/reminder/template/preview')
async def preview_reminder_template(data: ReminderTemplatePreviewIn, user=Depends(require_roles('admin', 'super_admin'))):
    s = await db.settings.find_one({'id': 'app'}) or {}
    ctx = build_reminder_context(
        app_name=s.get('appName') or 'WARGA RT DM RESIDENCE',
        blok=data.blok, bulan=data.bulan, jumlah=data.jumlah, nama=data.nama,
        bank_name=s.get('bankName', ''), bank_account=s.get('bankAccount', ''), bank_holder=s.get('bankHolder', ''),
    )
    return {'preview': render_reminder_template(data.template, ctx)}

@api.get('/blok')
async def list_blok():
    rows = await db.blok.find().to_list(500)
    return [_clean(dict(r)) for r in rows]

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

# ---------- SCHEDULER: Auto-send reminder Iuran 1-10 setiap bulan ----------
from apscheduler.schedulers.asyncio import AsyncIOScheduler

BULAN_ID_NAMES = ['Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni', 'Juli', 'Agustus', 'September', 'Oktober', 'November', 'Desember']
_scheduler: Optional[AsyncIOScheduler] = None

async def _cron_send_reminders():
    """Runs daily 09:00 WIB on day-of-month 1-10. Sends reminders to all 'belum' bloks for current month."""
    try:
        import pytz
        wib = pytz.timezone('Asia/Jakarta')
        now = datetime.now(wib)
    except Exception:
        now = datetime.utcnow()
    bulan = f'{BULAN_ID_NAMES[now.month - 1]} {now.year}'
    belum = await db.iuran.find({'bulan': bulan, 'status': 'belum'}).to_list(500)
    logger.info(f'[cron] Auto-reminder run for {bulan}: {len(belum)} blok belum bayar')
    for row in belum:
        r = await _send_iuran_reminder(row.get('blok'), bulan, actor='scheduler', force=False)
        # Small delay to avoid Fonnte burst throttling
        import asyncio as _a
        await _a.sleep(1.5)
        if not r['ok'] and not r.get('already_sent'):
            logger.info(f'[cron] skip {row.get("blok")}: {r.get("error")}')

@app.on_event('startup')
async def start_scheduler():
    global _scheduler
    if _scheduler is not None:
        return
    # Initialize object storage (survives re-publish)
    try:
        init_storage()
    except Exception as e:
        logger.error(f'Object storage init failed: {e}')
    _scheduler = AsyncIOScheduler(timezone='Asia/Jakarta')
    _scheduler.add_job(
        _cron_send_reminders,
        'cron',
        day='1-10',
        hour=9,
        minute=0,
        id='auto_reminder_iuran',
        replace_existing=True,
    )
    _scheduler.start()
    logger.info('APScheduler started: auto-reminder daily 09:00 WIB, day 1-10')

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
    global _scheduler
    if _scheduler is not None:
        try: _scheduler.shutdown(wait=False)
        except Exception: pass
    client.close()
