# PRD — Sapa Warga DM Residence Garut

## Original Problem Statement
Rebuild and enhance a neighborhood-management app for DM Residence Garut.
- Multi-page full-stack app (MongoDB + FastAPI + React).
- Super admin: unlimited access to all menus & user management, can change Logo, Icon, Header, Theme.
- Auto-updating clock based on Western Indonesian Time (WIB).
- Modules: Dashboard, Pengumuman, Iuran Warga (78 blocks), Kas RT (chart + PDF-imported data),
  Data Warga, Laporan Kejadian, Kegiatan, Galeri, Surat Menyurat, UMKM, Kontak Darurat,
  User Management, Pengaturan, Jadwal Satpam.

User's preferred language: **Indonesian (ID)** — respond in Indonesian.

## Architecture
- Frontend: React + Tailwind + Shadcn UI + Axios (`/app/frontend`)
- Backend: FastAPI (monolithic `server.py`) + Motor async MongoDB (`/app/backend`)
- Auth: JWT — issued as httpOnly cookie `dmr_access` (primary) + also returned in JSON body for backward compat
- Realtime: `setInterval` polling from client for Dashboard, Iuran, Kas, Landing page

## Implemented (Highlights)
- 2025 → Full CRUD for all modules (Iuran, Kas, UMKM, Galeri, Kontak, Satpam personel, Warga info, etc.)
- 2025 → WIB clock via `Intl.DateTimeFormat`, dynamic OG/Twitter meta tags
- 2025 → Jadwal Satpam auto-generation (Aug 2025 – Dec 2026)
- 2025 → Kas RT rebuild with 189 imported transactions + per-kategori chart
- 2025 → Landing page overhaul: realtime stats, bank account, satpam on duty
- 2025 → Auto-sync Iuran ← Kas RT (kategori "Iuran K3" triggers status update)
- **Feb 2026** → **JWT httpOnly cookie migration** (P1 Security)
  - `POST /api/auth/login` sets `dmr_access` cookie (HttpOnly, Secure, SameSite=Lax, Path=/)
  - `POST /api/auth/logout` clears the cookie
  - `get_current_user` accepts EITHER cookie OR `Authorization: Bearer <token>`
  - CORS tightened: no more `*` + credentials; uses explicit origins or `allow_origin_regex`
  - Frontend axios: `withCredentials: true`; legacy localStorage interceptor kept for gradual migration
  - Verified: 17/17 pytest suite pass (`/app/backend/tests/test_auth_cookie.py`)
- **Feb 2026** → Small code-quality cleanups
  - Removed unused `eslint-disable` directives in `AppContext.jsx` and `KasRT.jsx`
  - Replaced `key={i}` array-index-as-key with `key={p.nama || 'personel-'+i}` in LoginPage.jsx

## Backlog (P0/P1/P2)
### P1 — Security hardening (future)
- Add CSRF token flow (double-submit cookie) once frontend is fully cookie-only and `access_token` is removed from JSON body. Currently deferred because SameSite=Lax + same-origin already blocks most CSRF for XHR.
- Rotate JWT_SECRET & make it required (currently falls back to a hardcoded literal if env missing).
- Add rate limiting to `/auth/login` (brute-force protection).
- Retire the legacy Bearer/localStorage path after all clients confirmed migrated.

### P1 — Reminder Iuran (**DONE — Feb 2026**)
- Fonnte WhatsApp integrated (POST /iuran/reminder/send, /iuran/reminder/bulk, /iuran/reminder/history, /iuran/reminder/device-status).
- APScheduler runs daily 09:00 WIB on day 1–10 of each month (cron id `auto_reminder_iuran`).
- Idempotent per (blok, bulan) via unique index on `reminder_sends`.
- Frontend Iuran page has: per-row "Send" button (only for `belum`), "Reminder ke Semua" bulk button, "Status WA" dialog showing device connectivity/quota/expired.
- **Prerequisite for going live**: (a) admin must fill WA number on each blok in Data Warga; (b) Bendahara must scan QR at https://md.fonnte.com to connect the WhatsApp device.

### P2 — Refactoring (not yet done)
- Split `server.py` (~978 lines) into `routes/` modules (auth, iuran, kas, users, settings, satpam, laporan, kegiatan).
- Break down large React pages: `Iuran.jsx`, `JadwalSatpam.jsx`, `DataWarga.jsx` into sub-components.
- Add structured fields to `KasTxIn` (blok_id[], periode_bulan[]) to make Iuran auto-sync deterministic instead of regex-parsing `keterangan`.
- Tighten Pydantic types: `KasTxPatch.jenis` should be `Optional[Literal['masuk','keluar']]`.

### P3 — Nice-to-haves
- Export PDF report for Kas RT (currently CSV only).
- Push notifications for new Pengumuman.
- Search inside Data Warga.

## Key API Endpoints
- `POST /api/auth/login` → 200 + cookie + `{token, user}`
- `POST /api/auth/logout` → 200 + cleared cookie
- `GET  /api/auth/me` → user (auth via cookie or Bearer)
- `GET  /api/public/summary` → landing-page stats (kas + belum-bayar + satpam on duty)
- `POST /api/kas/transaksi` → creates tx + triggers `sync_iuran_from_kas`
- `POST /api/iuran/sync-from-kas` → bulk resync all "Iuran K3" transactions

## Key Data Models
- `users {id, name, email, password (bcrypt), role, status, blok}`
- `settings {id:'app', primary, logo, heroImage, bankName, bankAccount, posSatpamPhone, ...}`
- `iuran {id, blok, bulan ("Januari 2026"), jumlah, status ('belum'|'lunas'), tanggal, metode}`
- `kas_tx {id, tanggal (ISO), keterangan, jenis ('masuk'|'keluar'), jumlah, kategori}`
- `jadwal_satpam {id, tanggal, shift ('pagi'|'malam'), jam, group_key, group_name, personel[]}`
- `satpam_personel {id, nama, kontak, group_key, foto}`
- `warga_info {id, blok, nama, status_kepemilikan, alamat, phone, ktp, kk, catatan}`

## Test Credentials
See `/app/memory/test_credentials.md`.

## Notes for Next Agent
- Auth is now cookie-first. Do NOT re-introduce `Authorization: Bearer` as the ONLY auth path.
- Any auth change → call `integration_playbook_expert_v2` FIRST.
- Regression suite: `/app/backend/tests/test_auth_cookie.py` (17 tests).

## Recent Changes (Feb 2026)
- **[Iter 13b] Kasbon Satpam Sinkron dengan Kas RT**: Setiap kasbon kini otomatis tercatat sebagai transaksi `keluar` kategori "Kasbon" di Kas RT (`kasbon_satpam.kas_tx_id` menautkan keduanya; tanggal tx = hari ini WIB bila bulan sama, else tanggal 1 bulan tsb). Endpoint baru `PUT /api/kasbon-satpam/{id}` (edit jumlah/keterangan — kasbon lama tanpa tautan otomatis dibuatkan tx). DELETE kasbon ikut menghapus tx di Kas RT agar saldo benar. UI dialog kasbon: tombol edit inline per entri (mode "Simpan Perubahan"/"Batal Edit"), label "tercatat di Kas RT", dan info panel sinkronisasi. Terverifikasi: curl end-to-end (POST→tx, PUT→keduanya update, DELETE→keduanya hilang) + e2e browser + 88/88 pytest.
- **[Iter 13] Fix Saldo Kas RT + Kelola Kategori Kas**: AUDIT SALDO — `/api/public/summary` (dashboard/laporan Beranda) menghitung saldoAkhir = transaksi saja, TANPA `saldoAwalKas` (ledger opening), sementara `/api/kas` memasukkannya → selisih Rp 10.956.100 (pemindahbukuan Juli yang diset sebagai saldo awal). Fix: public summary kini `saldoAkhir = ledgerOpening + masuk − keluar` (preview: Rp 15.320.150, konsisten dengan halaman Kas). KELOLA KATEGORI: daftar kategori kas dipindah dari hardcode frontend ke `settings.kasKategoriList` (lazy-seed 15 default). Endpoint: `GET/POST /api/kas-kategori`, `PUT /api/kas-kategori/rename` (cascade update semua kas_tx agar laporan tetap akurat), `DELETE /api/kas-kategori/{nama}`. Kategori "Iuran K3" DIPROTEKSI (dipakai sync lunas iuran). UI KasRT: tombol "Kelola Kategori" (admin) → dialog tambah/rename inline/hapus; kedua dropdown kategori (form + filter) memakai daftar dinamis via theme.kasKategoriList. Test: 88/88 pytest + curl lengkap (add/dup-400/protected-400/rename cascade/delete) + e2e dialog via browser. **PERLU REDEPLOY untuk produksi.**
- **[Iter 12] Perhitungan Upah & Slip Gaji Satpam**: Endpoint `GET /api/jadwal-satpam/payroll?bulan=` (shift pagi×tarif + malam×tarif + bonus komandan − kasbon = sisa; default tarif 50rb/65rb/bonus 300rb dari settings `upahSatpamPagi`/`upahSatpamMalam`/`bonusKomandanSatpam`, editable admin via UI). Koleksi `kasbon_satpam` (CRUD admin). Field `is_komandan` pada satpam_personel (checkbox di Identitas Satpam; startup migration menandai Mang Iki). UI SatpamPayroll di JadwalSatpam: tabel per personel + baris TOTAL, edit tarif inline, dialog Kasbon, dialog Slip Gaji berlogo (preview + unduh PDF/Word/Excel), export Rincian semua personel 3 format. exportToPDF mendukung `logoDataUrl`, exportToWord mendukung `logoUrl`. Test: iterasi 12 = 100% (10/10 frontend + backend curl), 88/88 pytest.
- **[Iter 12a] Arsip Laporan Kegiatan + Deployment Hardening**: Halaman `/arsip-laporan` (semua role) — riwayat per tanggal + filter kategori, ringkasan, export PDF/Word/Excel, hapus (admin). Hardening: seed iuran & kas_tx idempotent (`count == 0`); `POST /api/iuran/generate` idempotent (hanya insert yang belum ada). Deployment agent: PASS.
- **[Iter 11] Laporan Kegiatan Harian (Satpam/Tukang Taman/Petugas Sampah)**: Koleksi baru `laporan_kegiatan` {id, tanggal, kategori, petugas_nama, jam, deskripsi, foto[], created_by, created_at}. CRUD `/api/laporan-kegiatan` (create/edit/hapus: admin+super_admin; list: auth). Public summary menambah `laporan_kegiatan_today` (hanya tanggal hari ini WIB). Komponen bersama `components/LaporanKegiatanDialog.jsx` (deskripsi wajib + multi foto opsional via /api/upload + list/hapus laporan terkirim). Tombol Laporan (ClipboardList) di: tiap shift JadwalSatpam, tiap baris JadwalTaman, tiap baris Absensi LayananLingkungan. Beranda: section "Aktivitas Petugas Lingkungan" DIGANTI "Laporan Kegiatan Hari Ini" (badge kategori berwarna, foto thumbnail). Test: iterasi 11 = 9/9 frontend e2e pass + 88/88 pytest (file test_iter10 difix strukturnya: digabung 1 class karena xdist --dist loadscope memparalelkan class → race pada shared DB).
- **[Iter 10b] Fix Share Preview WhatsApp (OG Image)**: Akar masalah — produksi mem-prerender halaman untuk crawler (WhatsApp/facebookexternalhit), sehingga meta dinamis dari `AppContext.jsx` menimpa meta statis dengan `og:image` RELATIF (`/api/files/...`) + hero PNG 2MB (melebihi batas ~300KB WhatsApp) → crawler gagal → hanya link polos yang tampil. Fix: (1) `AppContext.jsx` og:image/twitter:image kini SELALU absolute (`window.location.origin + '/og-image.jpg'`) + og:image:secure_url/type/width/height/url ikut di-set; (2) dibuat `/frontend/public/og-image.jpg` — JPEG 1200x630, 166KB, dari foto gerbang Beranda. Terverifikasi di preview: meta absolute, HTTP 200, 169KB. **WAJIB REDEPLOY ke produksi** agar efektif; setelah deploy, cache WhatsApp perlu di-refresh (share link baru/variasi query ?v=2). Catatan: og-image.jpg statis — tidak ikut berubah bila admin ganti hero.
- **[Iter 10] Jadwal Tukang Taman Fleksibel + Export Laporan/Gaji**: Status baru `libur` (Literal diperluas). Endpoint baru: `POST /api/jadwal-taman/{jid}/libur` (tandai libur + geser jadwal berikutnya +1 hari), `POST /api/jadwal-taman/tambah-hari` (sisip hari kerja ekstra, renumber hari_ke), `POST /api/jadwal-taman/lanjutkan` (siklus 17 hari bulan berikutnya, nomor berlanjut, semua NORMAL bukan lembur, rotasi template berulang via modulo). Rekap menambah `hari_libur` dan mengecualikan libur dari hitungan/upah. Public summary menambah `tukang_taman_libur_today`. Beranda: urutan Satpam → Tukang Taman → Sponsor + kartu "Tukang Taman Libur Hari Ini". Export client-side PDF/Word/Excel untuk Jadwal Tukang Taman (dengan rekap gaji) & Jadwal Satpam (per bulan) via exportUtils. Test: iterasi 10 = 100% pass (5 pytest baru di test_iter10_jadwal_taman_libur.py + frontend e2e).
- **[Iter 9] Fonnte DIHAPUS TOTAL**: File `fonnte.py`, APScheduler cron, semua endpoint `/api/iuran/reminder/*`, ReminderSendIn/BulkIn models, field `reminderTemplate`, index `reminder_sends`, env `FONNTE_TOKEN`/`FONNTE_DRY_RUN`, tombol UI di Iuran.jsx (Bell/Send/Status WA), dan tab Template Reminder di Pengaturan.jsx dihapus seluruhnya. Tidak ada auto-reminder yang mengganggu warga lagi.
- **[Iter 9] Jadwal Tukang Taman 15 Hari + Absensi Terintegrasi**: Collection baru `jadwal_taman` + settings `upahHarianTukangTaman` (default 60000, editable inline). Template rotasi: H1-4 Blok A,B,E | H5-8 C,D,F | H9-14 G,H,I,J | H15-17 K,L,Taman Depan (H16+ otomatis LEMBUR). Endpoint: GET/POST(generate)/PUT/DELETE `/api/jadwal-taman`, GET `/api/jadwal-taman/rekap/{petugas_id}`. Absensi bisa di-link ke hari jadwal (jadwal_id) → otomatis mark hari jadi "selesai". Beranda menampilkan `tukang_taman_today` (nama, foto, area, tugas, kontak, lembur/normal, foto bertugas hari ini).
- **[Iter 8] Bagikan Undangan Page + Beranda Realtime Kas + Belum Bayar Diperbesar**
- **[Iter 8] Social Share OG Image** diganti ke hero DM Residence gate
