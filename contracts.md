# API Contracts — WARGA RT DMR

Base URL: `${REACT_APP_BACKEND_URL}/api`
Auth: JWT Bearer token in `Authorization` header. Token issued at login.

## Auth
- `POST /auth/login` → `{email, password}` → `{token, user}`
- `GET /auth/me` (auth) → `{user}`

## Users (super_admin only for write; admin can read)
- `GET /users` → list
- `POST /users` → create (super_admin)
- `PUT /users/{id}` → update (super_admin)
- `DELETE /users/{id}` → delete (super_admin)

## Settings (theme + branding)
- `GET /settings` → returns theme doc (single, id="app")
- `PUT /settings` → super_admin only

## Pengumuman
- `GET /pengumuman` → list
- `POST /pengumuman` → admin/super_admin
- `PUT /pengumuman/{id}` / `DELETE /pengumuman/{id}` → admin/super_admin

## Iuran
- `GET /iuran` → list
- `POST /iuran` → admin
- `PUT /iuran/{id}` → admin

## Kas
- `GET /kas` → summary + transaksi
- `POST /kas/transaksi` → admin

## Laporan Kejadian
- `GET /laporan` → list
- `POST /laporan` → any warga
- `PUT /laporan/{id}` → admin (change status)

## Kegiatan / Galeri / Surat / UMKM / Kontak Darurat
- Standard CRUD (`GET`/`POST`/`PUT`/`DELETE`).

## Mocked → Real integration
- mock.js still holds seed data for first-time DB init (`/api/seed` idempotent).
- Frontend AppContext will switch: `login`, `updateTheme`, user CRUD, and pengumuman/iuran/laporan will call backend. Others keep mock in this phase.

## Roles
- `super_admin`, `admin`, `warga`
- JWT payload: `{sub: user_id, role}`

## Seed
- On backend startup, if `users` collection empty, insert MOCK_USERS from a Python module. Same for settings doc.
