# Seed data for WARGA RT DMR
from uuid import uuid4

DEFAULT_LOGO = "https://customer-assets-jai6qajn.emergentagent.net/job_f64ec5c6-2d4a-4f59-8e14-d939a65f9467/artifacts/zm4q0ej0_LOGO%20DM%20RESIDENCE%20%231.png"

SEED_SETTINGS = {
    'primary': '#047857', 'primaryDark': '#065f46', 'accent': '#f59e0b',
    'logo': DEFAULT_LOGO, 'favicon': DEFAULT_LOGO,
    'heroImage': 'https://customer-assets-lqy194kg.emergentagent.net/job_sapawarga-enhanced/artifacts/5iv2s4na_Beranda%20Aplikasi%20SapaWargaDMR%231.png',
    'appName': 'WARGA RT DM RESIDENCE',
    'appTagline': 'GUYUB - RUKUN - SAUYUNAN',
    'headerTitle': 'WARGA RT DM RESIDENCE - GARUT',
    'welcomeText': 'Aplikasi digital terpadu untuk pengelolaan administrasi Warga DM Residence agar lebih transparan, mudah dan nyaman bagi seluruh penghuni.',
    'footerText': 'COPYRIGHT & DEVELOPMENT by. INDRA ARICA, SE, MM @2026 WARGA RT DM RESIDENCE - GUYUB - RUKUN - SAUYUNAN',
    'posSatpamPhone': '0812-3456-1111',
    'bankName': 'Bank Syariah Indonesia (BSI)',
    'bankAccount': '7090123456',
    'bankHolder': 'Warga RT DMR',
}

SEED_USERS = [
    {'id': 'u1', 'name': 'Super Admin', 'email': 'superadmin@dmr.id', 'password': 'admin123', 'role': 'super_admin', 'phone': '081234567890', 'blok': '-', 'status': 'active', 'joinedAt': '2024-01-01'},
    {'id': 'u2', 'name': 'H. Ahmad Suryana', 'email': 'ketua@dmr.id', 'password': 'ketua123', 'role': 'admin', 'phone': '081234567891', 'blok': 'A-01', 'status': 'active', 'joinedAt': '2024-01-05'},
    {'id': 'u3', 'name': 'Budi Santoso', 'email': 'budi@dmr.id', 'password': 'warga123', 'role': 'warga', 'phone': '081234567892', 'blok': 'A-02', 'status': 'active', 'joinedAt': '2024-02-10'},
    {'id': 'u4', 'name': 'Siti Rahayu', 'email': 'siti@dmr.id', 'password': 'warga123', 'role': 'warga', 'phone': '081234567893', 'blok': 'B-05', 'status': 'active', 'joinedAt': '2024-03-15'},
    {'id': 'u5', 'name': 'Deden Kurnia', 'email': 'deden@dmr.id', 'password': 'warga123', 'role': 'warga', 'phone': '081234567894', 'blok': 'C-12', 'status': 'active', 'joinedAt': '2024-04-20'},
    {'id': 'u6', 'name': 'Nia Kurniasih', 'email': 'nia@dmr.id', 'password': 'warga123', 'role': 'warga', 'phone': '081234567895', 'blok': 'C-08', 'status': 'pending', 'joinedAt': '2025-06-15'},
]

SEED_PENGUMUMAN = [
    {'id': 'p1', 'title': 'Kerja Bakti Bulanan - Minggu Pagi', 'category': 'Kegiatan', 'body': 'Diberitahukan kepada seluruh warga DM Residence, akan diadakan kerja bakti bulanan pada hari Minggu, 27 Juli 2025 pukul 07.00 WIB. Mari kita bersama menjaga kebersihan lingkungan.', 'author': 'H. Ahmad Suryana', 'date': '2025-07-20', 'pinned': True, 'image': 'https://images.unsplash.com/photo-1532629345422-7515f3d16bb6?w=800'},
    {'id': 'p2', 'title': 'Pembayaran Iuran Bulan Juli 2025', 'category': 'Keuangan', 'body': 'Batas pembayaran iuran bulanan warga bulan Juli adalah tanggal 25 Juli 2025. Silakan transfer ke rekening kas RT atau bayar langsung ke Bendahara.', 'author': 'Bendahara RT', 'date': '2025-07-18', 'pinned': True, 'image': ''},
    {'id': 'p3', 'title': 'Pemadaman Listrik Terjadwal PLN', 'category': 'Info', 'body': 'PLN akan melakukan pemeliharaan jaringan pada hari Rabu, 30 Juli 2025 pukul 09.00 - 12.00 WIB. Mohon warga bersiap.', 'author': 'Sekretaris RT', 'date': '2025-07-15', 'pinned': False, 'image': ''},
    {'id': 'p4', 'title': 'Peringatan HUT RI ke-80', 'category': 'Kegiatan', 'body': 'Panitia 17 Agustus mengundang seluruh warga untuk berpartisipasi dalam lomba-lomba menarik. Daftar melalui koordinator blok.', 'author': 'Panitia 17-an', 'date': '2025-07-10', 'pinned': False, 'image': 'https://images.unsplash.com/photo-1567817267249-64ca6cd48cf1?w=800'},
    {'id': 'p5', 'title': 'Rapat Warga Triwulan', 'category': 'Rapat', 'body': 'Rapat warga akan diselenggarakan di Aula RW pada Sabtu, 2 Agustus 2025 pukul 19.30 WIB. Agenda: laporan keuangan dan rencana pembangunan.', 'author': 'Ketua RT', 'date': '2025-07-08', 'pinned': False, 'image': ''},
]

SEED_IURAN = [
    {'id': 'i1', 'warga': 'H. Ahmad Suryana', 'blok': 'A-01', 'bulan': 'Juli 2025', 'jumlah': 150000, 'status': 'lunas', 'tanggal': '2025-07-05', 'metode': 'Transfer'},
    {'id': 'i2', 'warga': 'Budi Santoso', 'blok': 'A-02', 'bulan': 'Juli 2025', 'jumlah': 150000, 'status': 'lunas', 'tanggal': '2025-07-08', 'metode': 'Tunai'},
    {'id': 'i3', 'warga': 'Siti Rahayu', 'blok': 'B-05', 'bulan': 'Juli 2025', 'jumlah': 150000, 'status': 'belum', 'tanggal': '-', 'metode': '-'},
    {'id': 'i4', 'warga': 'Deden Kurnia', 'blok': 'C-12', 'bulan': 'Juli 2025', 'jumlah': 150000, 'status': 'lunas', 'tanggal': '2025-07-10', 'metode': 'QRIS'},
    {'id': 'i5', 'warga': 'Nia Kurniasih', 'blok': 'C-08', 'bulan': 'Juli 2025', 'jumlah': 150000, 'status': 'belum', 'tanggal': '-', 'metode': '-'},
    {'id': 'i6', 'warga': 'H. Ahmad Suryana', 'blok': 'A-01', 'bulan': 'Juni 2025', 'jumlah': 150000, 'status': 'lunas', 'tanggal': '2025-06-04', 'metode': 'Transfer'},
    {'id': 'i7', 'warga': 'Budi Santoso', 'blok': 'A-02', 'bulan': 'Juni 2025', 'jumlah': 150000, 'status': 'lunas', 'tanggal': '2025-06-06', 'metode': 'Tunai'},
]

SEED_KAS = [
    # Transaksi Kas Warga RT DMR - Agustus 2026 (sesuai laporan PDF)
    # Format: (tanggal, keterangan, jenis, jumlah, kategori)
    # Pemindahan Awal & Operasional
    {'tanggal': '2026-07-30', 'keterangan': 'Pemindahan Buku dari Bendahara Lama ke Rekening BSI a.n. Warga RT DMR', 'jenis': 'masuk', 'jumlah': 10956100, 'kategori': 'Transfer Awal'},
    {'tanggal': '2026-07-31', 'keterangan': 'Pembelian Tali Rapia untuk Umbul-umbul Gerbang Utama', 'jenis': 'keluar', 'jumlah': 20000, 'kategori': 'Operasional'},
    # Titipan Iuran K3 Warga
    {'tanggal': '2026-07-29', 'keterangan': 'Titipan K3 - Blok F8', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-07-31', 'keterangan': 'Titipan K3 - Blok A8', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-07-31', 'keterangan': 'Titipan K3 - Blok A5', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-01', 'keterangan': 'Titipan K3 - Blok I4', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-01', 'keterangan': 'Titipan K3 - Blok C2-C3', 'jenis': 'masuk', 'jumlah': 300000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-01', 'keterangan': 'Titipan K3 - Blok H8', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-01', 'keterangan': 'Titipan K3 - Blok G8 (Agustus + September)', 'jenis': 'masuk', 'jumlah': 300000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-01', 'keterangan': 'Titipan K3 - Blok F2', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-01', 'keterangan': 'Titipan K3 - Blok G7', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-01', 'keterangan': 'Titipan K3 - Blok G5', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-01', 'keterangan': 'Titipan K3 - Blok K3', 'jenis': 'masuk', 'jumlah': 175000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-01', 'keterangan': 'Titipan K3 - Blok H9', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-07-25', 'keterangan': 'Blok G2 (Juli+Agustus) TF ke Bunda (catatan historis)', 'jenis': 'keluar', 'jumlah': 300000, 'kategori': 'Catatan'},
    {'tanggal': '2026-08-01', 'keterangan': 'Titipan K3 - Blok H2', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-01', 'keterangan': 'Titipan K3 - Blok C6', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-02', 'keterangan': 'Titipan K3 - Blok E1', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-02', 'keterangan': 'Titipan K3 - Blok F3 (Agustus + September)', 'jenis': 'masuk', 'jumlah': 300000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-02', 'keterangan': 'Titipan K3 - Blok F10 (Juli + Agustus)', 'jenis': 'masuk', 'jumlah': 300000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-02', 'keterangan': 'Titipan K3 - Blok L4', 'jenis': 'masuk', 'jumlah': 175000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-02', 'keterangan': 'Titipan K3 - Blok L1 (Juli s.d. Desember)', 'jenis': 'masuk', 'jumlah': 1200000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-02', 'keterangan': 'Titipan K3 - Blok C1', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-02', 'keterangan': 'Titipan K3 - Blok E4', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-02', 'keterangan': 'Titipan K3 - Blok B7', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-02', 'keterangan': 'Titipan K3 - Blok B8', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-02', 'keterangan': 'Titipan K3 - Blok E2', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-02', 'keterangan': 'Titipan K3 - Blok F1', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-02', 'keterangan': 'Titipan K3 - Blok E3 + G4', 'jenis': 'masuk', 'jumlah': 600000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-02', 'keterangan': 'Titipan K3 - Blok F5', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-02', 'keterangan': 'Pembelian Bensin dan Oli Samping Mesin Pemotong Rumput', 'jenis': 'keluar', 'jumlah': 100000, 'kategori': 'Operasional'},
    {'tanggal': '2026-08-03', 'keterangan': 'Titipan K3 - Blok A7', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-03', 'keterangan': 'Titipan K3 - Blok H5', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-03', 'keterangan': 'Titipan K3 - Blok B1-B2 (+September)', 'jenis': 'masuk', 'jumlah': 300000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-03', 'keterangan': 'Titipan K3 - Blok D2', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-03', 'keterangan': 'Titipan K3 - Blok H3', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-03', 'keterangan': 'Titipan K3 - Blok A6', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-03', 'keterangan': 'Titipan K3 - Blok G9', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-03', 'keterangan': 'Titipan K3 - Blok C5', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-03', 'keterangan': 'Titipan K3 - Blok K4', 'jenis': 'masuk', 'jumlah': 175000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-03', 'keterangan': 'Titipan K3 - Blok K5', 'jenis': 'masuk', 'jumlah': 175000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-04', 'keterangan': 'Titipan K3 - Blok E5 (+September)', 'jenis': 'masuk', 'jumlah': 300000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-04', 'keterangan': 'Titipan K3 - Blok F6', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-04', 'keterangan': 'Titipan K3 - Blok A4', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-04', 'keterangan': 'Titipan K3 - Blok F7 (Juli+Agustus)', 'jenis': 'masuk', 'jumlah': 300000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-04', 'keterangan': 'Titipan K3 - Blok K1 (Juli+Agustus)', 'jenis': 'masuk', 'jumlah': 400000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-04', 'keterangan': 'Blok L3 (Juli s.d. Desember) TF ke Bunda 02/07/2026 (catatan historis)', 'jenis': 'keluar', 'jumlah': 1050000, 'kategori': 'Catatan'},
    {'tanggal': '2026-08-04', 'keterangan': 'Titipan K3 - Blok C4', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-04', 'keterangan': 'Titipan K3 - Blok I2-I3', 'jenis': 'masuk', 'jumlah': 200000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-04', 'keterangan': 'Titipan K3 - Blok C8', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-05', 'keterangan': 'Titipan K3 - Blok G10', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-05', 'keterangan': 'Titipan K3 - Blok F4 (Juli s.d. September)', 'jenis': 'masuk', 'jumlah': 450000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-05', 'keterangan': 'Titipan K3 - Blok G1', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-05', 'keterangan': 'Titipan K3 - Blok C7', 'jenis': 'masuk', 'jumlah': 300000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-05', 'keterangan': 'Titipan K3 - Blok F9', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Iuran K3'},
    # Gaji Satpam & Tukang Taman
    {'tanggal': '2026-08-05', 'keterangan': 'Gaji Satpam - Mang Roni (30 hari) + Tukang Taman 15 hari', 'jenis': 'keluar', 'jumlah': 1115000, 'kategori': 'Gaji Satpam'},
    {'tanggal': '2026-08-06', 'keterangan': 'Gaji Satpam - Mang Iki (30 hari) + Tukang Taman 15 hari', 'jenis': 'keluar', 'jumlah': 1415000, 'kategori': 'Gaji Satpam'},
    {'tanggal': '2026-08-06', 'keterangan': 'Gaji Satpam - Mang Ende (30 hari) + Tukang Taman 15 hari', 'jenis': 'keluar', 'jumlah': 1100000, 'kategori': 'Gaji Satpam'},
    {'tanggal': '2026-08-06', 'keterangan': 'Gaji Satpam - Mang Ajay (30 hari) + Tukang Taman 15 hari', 'jenis': 'keluar', 'jumlah': 1050000, 'kategori': 'Gaji Satpam'},
    {'tanggal': '2026-08-06', 'keterangan': 'Gaji Satpam - A Sandi (30 hari) + Tukang Taman 15 hari', 'jenis': 'keluar', 'jumlah': 1100000, 'kategori': 'Gaji Satpam'},
    {'tanggal': '2026-08-06', 'keterangan': 'Gaji Satpam - A Fadil (30 hari) + Tukang Taman 15 hari', 'jenis': 'keluar', 'jumlah': 1050000, 'kategori': 'Gaji Satpam'},
    # Operasional lain
    {'tanggal': '2026-08-06', 'keterangan': 'Obat-obatan', 'jenis': 'keluar', 'jumlah': 120000, 'kategori': 'Operasional'},
    {'tanggal': '2026-08-06', 'keterangan': 'Air', 'jenis': 'keluar', 'jumlah': 20000, 'kategori': 'Operasional'},
    {'tanggal': '2026-08-06', 'keterangan': 'Babinsa dan Binmas', 'jenis': 'keluar', 'jumlah': 200000, 'kategori': 'Sosial'},
    {'tanggal': '2026-08-06', 'keterangan': 'Upah Tim K3 DLH', 'jenis': 'keluar', 'jumlah': 1050000, 'kategori': 'Operasional'},
    {'tanggal': '2026-08-06', 'keterangan': 'Admin 2x Transfer @Rp 2.500', 'jenis': 'keluar', 'jumlah': 5000, 'kategori': 'Admin Bank'},
    {'tanggal': '2026-08-06', 'keterangan': 'Titipan K3 - Blok D1', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-06', 'keterangan': 'Titipan K3 - Blok H7', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-06', 'keterangan': 'Titipan K3 - Blok A2 + K2', 'jenis': 'masuk', 'jumlah': 300000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-06', 'keterangan': 'Titipan K3 - Blok I1 (Juli+Agustus)', 'jenis': 'masuk', 'jumlah': 300000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-06', 'keterangan': 'Titipan K3 - Blok B5', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-06', 'keterangan': 'Titipan K3 - Blok L5', 'jenis': 'masuk', 'jumlah': 175000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-06', 'keterangan': 'Titipan K3 - Blok A3 (+September)', 'jenis': 'masuk', 'jumlah': 300000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-06', 'keterangan': 'Titipan K3 - Blok B3', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-06', 'keterangan': 'Titipan K3 - Blok B4', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-06', 'keterangan': 'Titipan K3 - Blok B6', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-07', 'keterangan': 'Titipan K3 - Blok G6', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-07', 'keterangan': 'Titipan K3 - Blok A1b', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-07', 'keterangan': 'Titipan K3 - Blok H1, H2, H6, J1', 'jenis': 'masuk', 'jumlah': 625000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-07', 'keterangan': 'Titipan K3 - Blok A1a (Agustus s.d. Desember)', 'jenis': 'masuk', 'jumlah': 750000, 'kategori': 'Iuran K3'},
    # Belanja 17-an & operasional
    {'tanggal': '2026-08-07', 'keterangan': 'Cetak Backdrop 17an 3m x 12m (TF ke Percetakan a.n. Rusi)', 'jenis': 'keluar', 'jumlah': 1440000, 'kategori': 'HUT RI'},
    {'tanggal': '2026-08-07', 'keterangan': 'Biaya Admin Transfer', 'jenis': 'keluar', 'jumlah': 2500, 'kategori': 'Admin Bank'},
    {'tanggal': '2026-08-07', 'keterangan': 'Kasbon Mang Imam Taman', 'jenis': 'keluar', 'jumlah': 300000, 'kategori': 'Kasbon'},
    {'tanggal': '2026-08-07', 'keterangan': 'Biaya Admin Transfer', 'jenis': 'keluar', 'jumlah': 2500, 'kategori': 'Admin Bank'},
    {'tanggal': '2026-08-08', 'keterangan': 'Pembayaran Perbaikan 3 Titik PJU (TF ke Pakde Usodo)', 'jenis': 'keluar', 'jumlah': 1078000, 'kategori': 'Perbaikan'},
    {'tanggal': '2026-08-09', 'keterangan': 'Kasbon Mang Roni Satpam', 'jenis': 'keluar', 'jumlah': 700000, 'kategori': 'Kasbon'},
    {'tanggal': '2026-08-09', 'keterangan': 'Biaya Admin Transfer', 'jenis': 'keluar', 'jumlah': 2500, 'kategori': 'Admin Bank'},
    {'tanggal': '2026-08-06', 'keterangan': 'Titipan K3 - Blok H4', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-06', 'keterangan': 'Titipan K3 - Blok I5', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-09', 'keterangan': 'Bayar Jasa Pengerukan Selokan 4 orang @Rp 100.000', 'jenis': 'keluar', 'jumlah': 400000, 'kategori': 'Perbaikan'},
    {'tanggal': '2026-08-09', 'keterangan': 'Belanja Makan Minum Pengerukan Selokan via Bunda Hesti', 'jenis': 'keluar', 'jumlah': 105600, 'kategori': 'Konsumsi'},
    {'tanggal': '2026-08-09', 'keterangan': 'Belanja Makan Minum Pengerukan Selokan (Warung Pakde)', 'jenis': 'keluar', 'jumlah': 106000, 'kategori': 'Konsumsi'},
    {'tanggal': '2026-08-09', 'keterangan': 'Belanja Bensin Kendaraan Angkut Sampah Selokan', 'jenis': 'keluar', 'jumlah': 100000, 'kategori': 'Operasional'},
    {'tanggal': '2026-08-09', 'keterangan': 'Belanja Makan Minum Pemasangan Backdrop & Umbul-umbul Lapang', 'jenis': 'keluar', 'jumlah': 36000, 'kategori': 'HUT RI'},
    {'tanggal': '2026-08-09', 'keterangan': 'Upah 3 orang Satpam Pasang Backdrop & Umbul-umbul Lapang Basket', 'jenis': 'keluar', 'jumlah': 150000, 'kategori': 'HUT RI'},
    {'tanggal': '2026-08-09', 'keterangan': 'Biaya Admin Transfer', 'jenis': 'keluar', 'jumlah': 2500, 'kategori': 'Admin Bank'},
    {'tanggal': '2026-08-09', 'keterangan': 'Belanja rumbe merah putih Tribun Lapang Basket', 'jenis': 'keluar', 'jumlah': 180000, 'kategori': 'HUT RI'},
    {'tanggal': '2026-08-09', 'keterangan': 'Biaya Admin Transfer', 'jenis': 'keluar', 'jumlah': 2500, 'kategori': 'Admin Bank'},
    # Titipan 17-an & belanja
    {'tanggal': '2026-08-12', 'keterangan': 'Titipan Kegiatan 17an dari PT. Garut Makmur Perkasa', 'jenis': 'masuk', 'jumlah': 1000000, 'kategori': 'Sumbangan 17an'},
    {'tanggal': '2026-08-13', 'keterangan': 'Titipan K3 - Blok H10', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-13', 'keterangan': 'Titipan Kegiatan 17an dari Blok E3 + G4', 'jenis': 'masuk', 'jumlah': 1000000, 'kategori': 'Sumbangan 17an'},
    {'tanggal': '2026-08-14', 'keterangan': 'Titipan Kegiatan 17an dari BSI', 'jenis': 'masuk', 'jumlah': 500000, 'kategori': 'Sumbangan 17an'},
    {'tanggal': '2026-08-15', 'keterangan': 'Belanja Hiasan 17an Lapang Basket', 'jenis': 'keluar', 'jumlah': 869000, 'kategori': 'HUT RI'},
    {'tanggal': '2026-08-15', 'keterangan': 'Biaya Admin Transfer', 'jenis': 'keluar', 'jumlah': 2500, 'kategori': 'Admin Bank'},
    {'tanggal': '2026-08-15', 'keterangan': 'Belanja Bambu Umbul-umbul Lapang', 'jenis': 'keluar', 'jumlah': 120000, 'kategori': 'HUT RI'},
    {'tanggal': '2026-08-15', 'keterangan': 'Biaya Admin Transfer', 'jenis': 'keluar', 'jumlah': 2500, 'kategori': 'Admin Bank'},
    {'tanggal': '2026-08-15', 'keterangan': 'Belanja Spanduk Selamat Datang DMR', 'jenis': 'keluar', 'jumlah': 360000, 'kategori': 'HUT RI'},
    {'tanggal': '2026-08-15', 'keterangan': 'Biaya Admin Transfer', 'jenis': 'keluar', 'jumlah': 2500, 'kategori': 'Admin Bank'},
    {'tanggal': '2026-08-15', 'keterangan': 'Titipan 17an - Blok B7', 'jenis': 'masuk', 'jumlah': 100000, 'kategori': 'Sumbangan 17an'},
    {'tanggal': '2026-08-15', 'keterangan': 'Titipan 17an - Blok G8', 'jenis': 'masuk', 'jumlah': 100000, 'kategori': 'Sumbangan 17an'},
    {'tanggal': '2026-08-15', 'keterangan': 'Titipan 17an - Blok D2', 'jenis': 'masuk', 'jumlah': 100000, 'kategori': 'Sumbangan 17an'},
    {'tanggal': '2026-08-15', 'keterangan': 'Titipan 17an - Blok H5', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Sumbangan 17an'},
    {'tanggal': '2026-08-15', 'keterangan': 'Titipan 17an - Blok H9', 'jenis': 'masuk', 'jumlah': 100000, 'kategori': 'Sumbangan 17an'},
    {'tanggal': '2026-08-15', 'keterangan': 'Titipan 17an - Blok F1', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Sumbangan 17an'},
    {'tanggal': '2026-08-15', 'keterangan': 'Titipan 17an - Blok A4', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Sumbangan 17an'},
    {'tanggal': '2026-08-15', 'keterangan': 'Titipan 17an - Blok K5', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Sumbangan 17an'},
    {'tanggal': '2026-08-15', 'keterangan': 'Titipan 17an - Blok L3', 'jenis': 'masuk', 'jumlah': 250000, 'kategori': 'Sumbangan 17an'},
    {'tanggal': '2026-08-15', 'keterangan': 'Titipan 17an - Blok G3', 'jenis': 'masuk', 'jumlah': 100000, 'kategori': 'Sumbangan 17an'},
    {'tanggal': '2026-08-15', 'keterangan': 'Titipan 17an - Blok A5', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Sumbangan 17an'},
    {'tanggal': '2026-08-15', 'keterangan': 'Titipan 17an - Blok F2', 'jenis': 'masuk', 'jumlah': 100000, 'kategori': 'Sumbangan 17an'},
    {'tanggal': '2026-08-15', 'keterangan': 'Titipan 17an - Blok A7', 'jenis': 'masuk', 'jumlah': 100000, 'kategori': 'Sumbangan 17an'},
    {'tanggal': '2026-08-15', 'keterangan': 'Kasbon Security - Mang Sandi', 'jenis': 'keluar', 'jumlah': 300000, 'kategori': 'Kasbon'},
    {'tanggal': '2026-08-15', 'keterangan': 'Kasbon Security - Mang Ajay', 'jenis': 'keluar', 'jumlah': 600000, 'kategori': 'Kasbon'},
    {'tanggal': '2026-08-15', 'keterangan': 'Kasbon Security - Mang Ende', 'jenis': 'keluar', 'jumlah': 100000, 'kategori': 'Kasbon'},
    {'tanggal': '2026-08-15', 'keterangan': 'Kasbon Security - Mang Roni', 'jenis': 'keluar', 'jumlah': 200000, 'kategori': 'Kasbon'},
    {'tanggal': '2026-08-15', 'keterangan': 'Kasbon Security - Mang Fadil', 'jenis': 'keluar', 'jumlah': 400000, 'kategori': 'Kasbon'},
    {'tanggal': '2026-08-15', 'keterangan': 'Titipan 17an - Blok F8', 'jenis': 'masuk', 'jumlah': 100000, 'kategori': 'Sumbangan 17an'},
    {'tanggal': '2026-08-15', 'keterangan': 'Titipan 17an - Blok E5', 'jenis': 'masuk', 'jumlah': 100000, 'kategori': 'Sumbangan 17an'},
    {'tanggal': '2026-08-15', 'keterangan': 'Titipan 17an - Blok B8', 'jenis': 'masuk', 'jumlah': 100000, 'kategori': 'Sumbangan 17an'},
    {'tanggal': '2026-08-15', 'keterangan': 'Titipan 17an - Blok F3', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Sumbangan 17an'},
    {'tanggal': '2026-08-15', 'keterangan': 'Bayar Wifi MyRepublik Pos Satpam', 'jenis': 'keluar', 'jumlah': 274350, 'kategori': 'Utilitas'},
    {'tanggal': '2026-08-15', 'keterangan': 'Biaya Admin Transfer', 'jenis': 'keluar', 'jumlah': 4500, 'kategori': 'Admin Bank'},
    {'tanggal': '2026-08-15', 'keterangan': 'Titipan 17an - Blok E2', 'jenis': 'masuk', 'jumlah': 100000, 'kategori': 'Sumbangan 17an'},
    {'tanggal': '2026-08-15', 'keterangan': 'Titipan 17an - Blok C5', 'jenis': 'masuk', 'jumlah': 100000, 'kategori': 'Sumbangan 17an'},
    {'tanggal': '2026-08-15', 'keterangan': 'Titipan 17an - Blok E1', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Sumbangan 17an'},
    {'tanggal': '2026-08-15', 'keterangan': 'Titipan 17an - Blok A6', 'jenis': 'masuk', 'jumlah': 100000, 'kategori': 'Sumbangan 17an'},
    {'tanggal': '2026-08-15', 'keterangan': 'Titipan 17an - Blok B5', 'jenis': 'masuk', 'jumlah': 100000, 'kategori': 'Sumbangan 17an'},
    {'tanggal': '2026-08-15', 'keterangan': 'Titipan 17an - Blok C2', 'jenis': 'masuk', 'jumlah': 100000, 'kategori': 'Sumbangan 17an'},
    {'tanggal': '2026-08-15', 'keterangan': 'Titipan 17an - Blok A2', 'jenis': 'masuk', 'jumlah': 100000, 'kategori': 'Sumbangan 17an'},
    {'tanggal': '2026-08-15', 'keterangan': 'Titipan 17an - Blok C1', 'jenis': 'masuk', 'jumlah': 100000, 'kategori': 'Sumbangan 17an'},
    {'tanggal': '2026-08-15', 'keterangan': 'Titipan 17an - Blok G5', 'jenis': 'masuk', 'jumlah': 100000, 'kategori': 'Sumbangan 17an'},
    {'tanggal': '2026-08-15', 'keterangan': 'Titipan 17an - Blok G6', 'jenis': 'masuk', 'jumlah': 100000, 'kategori': 'Sumbangan 17an'},
    {'tanggal': '2026-08-15', 'keterangan': 'Titipan 17an - Blok I3', 'jenis': 'masuk', 'jumlah': 100000, 'kategori': 'Sumbangan 17an'},
    {'tanggal': '2026-08-15', 'keterangan': 'Titipan 17an - Blok H7', 'jenis': 'masuk', 'jumlah': 100000, 'kategori': 'Sumbangan 17an'},
    {'tanggal': '2026-08-16', 'keterangan': 'Titipan 17an - Blok L5', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Sumbangan 17an'},
    {'tanggal': '2026-08-16', 'keterangan': 'Titipan 17an - Blok A3', 'jenis': 'masuk', 'jumlah': 100000, 'kategori': 'Sumbangan 17an'},
    {'tanggal': '2026-08-16', 'keterangan': 'Titipan 17an - Blok G1', 'jenis': 'masuk', 'jumlah': 100000, 'kategori': 'Sumbangan 17an'},
    {'tanggal': '2026-08-16', 'keterangan': 'Belanja Mamin Rapat Panitia 17an (2 hari)', 'jenis': 'keluar', 'jumlah': 141000, 'kategori': 'HUT RI'},
    {'tanggal': '2026-08-16', 'keterangan': 'Titipan 17an - Blok C8', 'jenis': 'masuk', 'jumlah': 100000, 'kategori': 'Sumbangan 17an'},
    {'tanggal': '2026-08-16', 'keterangan': 'Titipan 17an - Blok C6', 'jenis': 'masuk', 'jumlah': 100000, 'kategori': 'Sumbangan 17an'},
    {'tanggal': '2026-08-16', 'keterangan': 'Belanja Hadiah 17an untuk Anak-anak dan Ibu-ibu', 'jenis': 'keluar', 'jumlah': 1187000, 'kategori': 'HUT RI'},
    {'tanggal': '2026-08-16', 'keterangan': 'Biaya Admin Transfer', 'jenis': 'keluar', 'jumlah': 2500, 'kategori': 'Admin Bank'},
    {'tanggal': '2026-08-16', 'keterangan': 'Titipan 17an - Blok E4', 'jenis': 'masuk', 'jumlah': 100000, 'kategori': 'Sumbangan 17an'},
    {'tanggal': '2026-08-16', 'keterangan': 'Titipan 17an - Blok B4', 'jenis': 'masuk', 'jumlah': 100000, 'kategori': 'Sumbangan 17an'},
    {'tanggal': '2026-08-16', 'keterangan': 'Belanja Mamin Panitia Persiapan Lomba', 'jenis': 'keluar', 'jumlah': 150000, 'kategori': 'HUT RI'},
    {'tanggal': '2026-08-16', 'keterangan': 'Biaya Admin Transfer', 'jenis': 'keluar', 'jumlah': 2500, 'kategori': 'Admin Bank'},
    {'tanggal': '2026-08-16', 'keterangan': 'Belanja Seragam Panitia Remaja', 'jenis': 'keluar', 'jumlah': 268000, 'kategori': 'HUT RI'},
    {'tanggal': '2026-08-16', 'keterangan': 'Biaya Admin Transfer', 'jenis': 'keluar', 'jumlah': 2500, 'kategori': 'Admin Bank'},
    {'tanggal': '2026-08-16', 'keterangan': 'Belanja Staker Listrik 15 meter', 'jenis': 'keluar', 'jumlah': 178000, 'kategori': 'HUT RI'},
    {'tanggal': '2026-08-16', 'keterangan': 'Biaya Admin Transfer', 'jenis': 'keluar', 'jumlah': 2500, 'kategori': 'Admin Bank'},
    {'tanggal': '2026-08-16', 'keterangan': 'Belanja Cetak Sticker Hadiah', 'jenis': 'keluar', 'jumlah': 150000, 'kategori': 'HUT RI'},
    {'tanggal': '2026-08-16', 'keterangan': 'Biaya Admin Transfer', 'jenis': 'keluar', 'jumlah': 2500, 'kategori': 'Admin Bank'},
    {'tanggal': '2026-08-16', 'keterangan': 'Belanja Makan Minum Beres-beres Lapang H-1', 'jenis': 'keluar', 'jumlah': 61000, 'kategori': 'HUT RI'},
    {'tanggal': '2026-08-17', 'keterangan': 'Titipan 17an - Blok H3', 'jenis': 'masuk', 'jumlah': 100000, 'kategori': 'Sumbangan 17an'},
    {'tanggal': '2026-08-17', 'keterangan': 'Belanja Alat-alat Perlombaan 17an', 'jenis': 'keluar', 'jumlah': 152000, 'kategori': 'HUT RI'},
    {'tanggal': '2026-08-16', 'keterangan': 'Belanja GoodyBag Hadiah dan Kertas Photo Piagam', 'jenis': 'keluar', 'jumlah': 268500, 'kategori': 'HUT RI'},
    {'tanggal': '2026-08-16', 'keterangan': 'Biaya Admin Transfer', 'jenis': 'keluar', 'jumlah': 2500, 'kategori': 'Admin Bank'},
    {'tanggal': '2026-08-17', 'keterangan': 'Hadiah Uang Tunai Lomba Tumpeng - JUARA 1', 'jenis': 'keluar', 'jumlah': 300000, 'kategori': 'HUT RI'},
    {'tanggal': '2026-08-17', 'keterangan': 'Hadiah Uang Tunai Lomba Tumpeng - JUARA 2', 'jenis': 'keluar', 'jumlah': 200000, 'kategori': 'HUT RI'},
    {'tanggal': '2026-08-17', 'keterangan': 'Hadiah Uang Tunai Lomba Tumpeng - JUARA 3', 'jenis': 'keluar', 'jumlah': 100000, 'kategori': 'HUT RI'},
    {'tanggal': '2026-08-17', 'keterangan': 'Biaya Admin Transfer', 'jenis': 'keluar', 'jumlah': 2500, 'kategori': 'Admin Bank'},
    {'tanggal': '2026-08-17', 'keterangan': 'Belanja Cetak Piagam Penghargaan', 'jenis': 'keluar', 'jumlah': 350000, 'kategori': 'HUT RI'},
    {'tanggal': '2026-08-17', 'keterangan': 'Biaya Admin Transfer', 'jenis': 'keluar', 'jumlah': 2500, 'kategori': 'Admin Bank'},
    {'tanggal': '2026-08-17', 'keterangan': 'Belanja Mamin Panitia Remaja 4 porsi @Rp 25.000', 'jenis': 'keluar', 'jumlah': 100000, 'kategori': 'HUT RI'},
    {'tanggal': '2026-08-17', 'keterangan': 'Biaya Admin Transfer', 'jenis': 'keluar', 'jumlah': 2500, 'kategori': 'Admin Bank'},
    {'tanggal': '2026-08-17', 'keterangan': 'Belanja Makan Minum Anak-anak 50 orang @Rp 18.000', 'jenis': 'keluar', 'jumlah': 900000, 'kategori': 'HUT RI'},
    {'tanggal': '2026-08-17', 'keterangan': 'Biaya Admin Transfer', 'jenis': 'keluar', 'jumlah': 2500, 'kategori': 'Admin Bank'},
    {'tanggal': '2026-08-17', 'keterangan': 'Upah 5 orang Satpam Panitia 17an @Rp 50.000', 'jenis': 'keluar', 'jumlah': 250000, 'kategori': 'HUT RI'},
    {'tanggal': '2026-08-17', 'keterangan': 'Biaya Admin Transfer', 'jenis': 'keluar', 'jumlah': 2500, 'kategori': 'Admin Bank'},
    {'tanggal': '2026-08-17', 'keterangan': 'Upah 5 orang Anak Remaja Panitia 17an @Rp 50.000', 'jenis': 'keluar', 'jumlah': 250000, 'kategori': 'HUT RI'},
    {'tanggal': '2026-08-17', 'keterangan': 'Biaya Admin Transfer', 'jenis': 'keluar', 'jumlah': 2500, 'kategori': 'Admin Bank'},
    {'tanggal': '2026-08-17', 'keterangan': 'Belanja Mamin + Rokok Panitia Satpam', 'jenis': 'keluar', 'jumlah': 387500, 'kategori': 'HUT RI'},
    {'tanggal': '2026-08-17', 'keterangan': 'Titipan 17an - Blok B1+B2 (H. Arief)', 'jenis': 'masuk', 'jumlah': 500000, 'kategori': 'Sumbangan 17an'},
    {'tanggal': '2026-08-17', 'keterangan': 'Titipan 17an - Blok K5 (dr. Hendi)', 'jenis': 'masuk', 'jumlah': 300000, 'kategori': 'Sumbangan 17an'},
    {'tanggal': '2026-08-17', 'keterangan': 'Pembayaran Retribusi Persampahan', 'jenis': 'keluar', 'jumlah': 300000, 'kategori': 'Retribusi'},
    {'tanggal': '2026-08-17', 'keterangan': 'Biaya Admin Transfer', 'jenis': 'keluar', 'jumlah': 2500, 'kategori': 'Admin Bank'},
    {'tanggal': '2026-08-18', 'keterangan': 'Titipan 17an - PT. Garut Makmur Perkasa (Pakde Indrawan A8)', 'jenis': 'masuk', 'jumlah': 1143000, 'kategori': 'Sumbangan 17an'},
    {'tanggal': '2026-08-22', 'keterangan': 'Titipan K3 - Blok G7', 'jenis': 'masuk', 'jumlah': 600000, 'kategori': 'Iuran K3'},
    {'tanggal': '2026-08-26', 'keterangan': 'Titipan K3 - Blok I4', 'jenis': 'masuk', 'jumlah': 150000, 'kategori': 'Iuran K3'},
]

SEED_LAPORAN = [
    {'id': 'l1', 'title': 'Lampu jalan blok B mati', 'category': 'Infrastruktur', 'pelapor': 'Siti Rahayu', 'blok': 'B-05', 'status': 'proses', 'tanggal': '2025-07-19', 'deskripsi': 'Lampu jalan depan rumah B-05 sudah mati sejak 3 hari yang lalu.'},
    {'id': 'l2', 'title': 'Suara bising renovasi', 'category': 'Keamanan/Ketertiban', 'pelapor': 'Deden Kurnia', 'blok': 'C-12', 'status': 'selesai', 'tanggal': '2025-07-15', 'deskripsi': 'Renovasi di C-14 sudah lewat batas jam istirahat malam.'},
    {'id': 'l3', 'title': 'Selokan tersumbat', 'category': 'Kebersihan', 'pelapor': 'Budi Santoso', 'blok': 'A-02', 'status': 'baru', 'tanggal': '2025-07-21', 'deskripsi': 'Selokan di depan A-02 sampai A-05 tersumbat, air menggenang.'},
    {'id': 'l4', 'title': 'Kucing liar berkeliaran', 'category': 'Lingkungan', 'pelapor': 'Nia Kurniasih', 'blok': 'C-08', 'status': 'proses', 'tanggal': '2025-07-18', 'deskripsi': 'Kucing liar sering masuk taman komplek dan mengotori.'},
]

SEED_KEGIATAN = [
    {'id': 'k1', 'nama': 'Kerja Bakti Bulanan', 'tanggal': '2025-07-27', 'jam': '07:00', 'lokasi': 'Seluruh Komplek', 'pj': 'Ketua RT', 'image': 'https://images.unsplash.com/photo-1532629345422-7515f3d16bb6?w=800'},
    {'id': 'k2', 'nama': 'Rapat Warga Triwulan', 'tanggal': '2025-08-02', 'jam': '19:30', 'lokasi': 'Aula RW', 'pj': 'Sekretaris', 'image': 'https://images.unsplash.com/photo-1517048676732-d65bc937f952?w=800'},
    {'id': 'k3', 'nama': 'Lomba HUT RI ke-80', 'tanggal': '2025-08-17', 'jam': '08:00', 'lokasi': 'Lapangan Komplek', 'pj': 'Panitia 17-an', 'image': 'https://images.unsplash.com/photo-1567817267249-64ca6cd48cf1?w=800'},
    {'id': 'k4', 'nama': 'Pengajian Rutin Ibu-ibu', 'tanggal': '2025-07-25', 'jam': '14:00', 'lokasi': 'Musholla An-Nur', 'pj': 'Ibu Nia', 'image': 'https://images.unsplash.com/photo-1519681393784-d120267933ba?w=800'},
]

SEED_GALERI = [
    {'id': 'g1', 'title': 'Kerja Bakti Juni 2025', 'url': 'https://images.unsplash.com/photo-1532629345422-7515f3d16bb6?w=800', 'date': '2025-06-29'},
    {'id': 'g2', 'title': 'Peringatan Idul Adha', 'url': 'https://images.unsplash.com/photo-1519681393784-d120267933ba?w=800', 'date': '2025-06-17'},
    {'id': 'g3', 'title': 'Buka Puasa Bersama', 'url': 'https://images.unsplash.com/photo-1544025162-d76694265947?w=800', 'date': '2025-03-20'},
    {'id': 'g4', 'title': 'HUT RI ke-79', 'url': 'https://images.unsplash.com/photo-1567817267249-64ca6cd48cf1?w=800', 'date': '2024-08-17'},
    {'id': 'g5', 'title': 'Rapat Warga Q2', 'url': 'https://images.unsplash.com/photo-1517048676732-d65bc937f952?w=800', 'date': '2025-04-10'},
    {'id': 'g6', 'title': 'Tahun Baru 2025', 'url': 'https://images.unsplash.com/photo-1514525253161-7a46d19cd819?w=800', 'date': '2025-01-01'},
]

SEED_KONTAK = [
    {'id': 'kd1', 'nama': 'Ketua RT', 'nomor': '0812-3456-7891', 'kategori': 'Pengurus', 'icon': 'UserCog'},
    {'id': 'kd2', 'nama': 'Satpam Komplek', 'nomor': '0812-3456-1111', 'kategori': 'Keamanan', 'icon': 'Shield'},
    {'id': 'kd3', 'nama': 'Pos Polisi Terdekat', 'nomor': '110', 'kategori': 'Polisi', 'icon': 'Siren'},
    {'id': 'kd4', 'nama': 'Pemadam Kebakaran', 'nomor': '113', 'kategori': 'Darurat', 'icon': 'Flame'},
    {'id': 'kd5', 'nama': 'Ambulans / RS Terdekat', 'nomor': '118', 'kategori': 'Medis', 'icon': 'Ambulance'},
    {'id': 'kd6', 'nama': 'PLN Gangguan', 'nomor': '123', 'kategori': 'Utilitas', 'icon': 'Zap'},
    {'id': 'kd7', 'nama': 'PDAM Garut', 'nomor': '(0262) 233456', 'kategori': 'Utilitas', 'icon': 'Droplet'},
]

SEED_SURAT = [
    {'id': 's1', 'jenis': 'Surat Pengantar Domisili', 'pemohon': 'Budi Santoso', 'tanggal': '2025-07-18', 'status': 'disetujui', 'keperluan': 'Pembuatan KTP'},
    {'id': 's2', 'jenis': 'Surat Keterangan Usaha', 'pemohon': 'Siti Rahayu', 'tanggal': '2025-07-20', 'status': 'proses', 'keperluan': 'Pengajuan pinjaman UMKM'},
    {'id': 's3', 'jenis': 'Surat Pengantar Nikah', 'pemohon': 'Deden Kurnia', 'tanggal': '2025-07-15', 'status': 'disetujui', 'keperluan': 'Persyaratan nikah di KUA'},
]

# Master data blok dengan nominal K3/IPL bulanan
BLOK_MASTER = [
    {'blok': 'A1a', 'nominal': 175000}, {'blok': 'A1b', 'nominal': 150000},
    {'blok': 'A2', 'nominal': 150000}, {'blok': 'A3', 'nominal': 150000}, {'blok': 'A4', 'nominal': 150000},
    {'blok': 'A5', 'nominal': 150000}, {'blok': 'A6', 'nominal': 150000}, {'blok': 'A7', 'nominal': 150000}, {'blok': 'A8', 'nominal': 150000},
    {'blok': 'B1', 'nominal': 75000}, {'blok': 'B2', 'nominal': 75000},
    {'blok': 'B3', 'nominal': 150000}, {'blok': 'B4', 'nominal': 150000}, {'blok': 'B5', 'nominal': 150000},
    {'blok': 'B6', 'nominal': 150000}, {'blok': 'B7', 'nominal': 150000}, {'blok': 'B8', 'nominal': 150000},
    {'blok': 'C1', 'nominal': 150000}, {'blok': 'C2', 'nominal': 150000}, {'blok': 'C3', 'nominal': 150000},
    {'blok': 'C4', 'nominal': 150000}, {'blok': 'C5', 'nominal': 150000}, {'blok': 'C6', 'nominal': 150000},
    {'blok': 'C7', 'nominal': 150000}, {'blok': 'C8', 'nominal': 150000},
    {'blok': 'D1', 'nominal': 150000}, {'blok': 'D2', 'nominal': 150000},
    {'blok': 'E1', 'nominal': 150000}, {'blok': 'E2', 'nominal': 150000}, {'blok': 'E3', 'nominal': 150000},
    {'blok': 'E4', 'nominal': 150000}, {'blok': 'E5', 'nominal': 150000},
    {'blok': 'F1', 'nominal': 150000}, {'blok': 'F2', 'nominal': 150000}, {'blok': 'F3', 'nominal': 150000},
    {'blok': 'F4', 'nominal': 150000}, {'blok': 'F5', 'nominal': 150000}, {'blok': 'F6', 'nominal': 150000},
    {'blok': 'F7', 'nominal': 150000}, {'blok': 'F8', 'nominal': 150000}, {'blok': 'F9', 'nominal': 150000}, {'blok': 'F10', 'nominal': 150000},
    {'blok': 'G1', 'nominal': 150000}, {'blok': 'G2', 'nominal': 150000}, {'blok': 'G3', 'nominal': 150000},
    {'blok': 'G4', 'nominal': 150000}, {'blok': 'G5', 'nominal': 150000}, {'blok': 'G6', 'nominal': 150000},
    {'blok': 'G7', 'nominal': 150000}, {'blok': 'G8', 'nominal': 150000}, {'blok': 'G9', 'nominal': 150000}, {'blok': 'G10', 'nominal': 150000},
    {'blok': 'H1', 'nominal': 175000}, {'blok': 'H2', 'nominal': 150000}, {'blok': 'H3', 'nominal': 150000},
    {'blok': 'H4', 'nominal': 150000}, {'blok': 'H5', 'nominal': 150000}, {'blok': 'H6', 'nominal': 150000},
    {'blok': 'H7', 'nominal': 150000}, {'blok': 'H8', 'nominal': 150000}, {'blok': 'H9', 'nominal': 150000}, {'blok': 'H10', 'nominal': 150000},
    {'blok': 'I1', 'nominal': 150000}, {'blok': 'I2', 'nominal': 100000}, {'blok': 'I3', 'nominal': 100000},
    {'blok': 'I4', 'nominal': 150000}, {'blok': 'I5', 'nominal': 150000},
    {'blok': 'J1', 'nominal': 150000},
    {'blok': 'K1', 'nominal': 200000}, {'blok': 'K2', 'nominal': 150000}, {'blok': 'K3', 'nominal': 175000},
    {'blok': 'K4', 'nominal': 175000}, {'blok': 'K5', 'nominal': 200000},
    {'blok': 'L1', 'nominal': 200000}, {'blok': 'L2', 'nominal': 100000},
    {'blok': 'L3', 'nominal': 175000}, {'blok': 'L4', 'nominal': 175000}, {'blok': 'L5', 'nominal': 175000},
]

BULAN_ID = ['Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni', 'Juli', 'Agustus', 'September', 'Oktober', 'November', 'Desember']

def build_iuran_records():
    """Generate iuran records for all blocks x months from Jan 2025 - Dec 2026 (all status='belum')."""
    records = []
    for year in (2025, 2026):
        for mi, mname in enumerate(BULAN_ID, start=1):
            for b in BLOK_MASTER:
                records.append({
                    'id': str(uuid4()),
                    'blok': b['blok'],
                    'warga': f"Warga Blok {b['blok']}",
                    'bulan': f"{mname} {year}",
                    'bulan_num': f"{year}-{mi:02d}",
                    'jumlah': b['nominal'],
                    'status': 'belum',
                    'tanggal': '-',
                    'metode': '-',
                })
    return records

# --- Satpam Groups & Jadwal ---
SATPAM_GROUPS = {
    'G1': {'nama': 'GROUP 1', 'personel': ['Mang Iki', 'Mang Roni']},
    'G2': {'nama': 'GROUP 2', 'personel': ['Mang Sandi', 'Mang Ende']},
    'G3': {'nama': 'GROUP 3', 'personel': ['Mang Ajay', 'Fadil']},
}

SEED_SATPAM_PERSONEL = [
    {'nama': 'Mang Iki', 'kontak': '0812-3456-1101', 'group_key': 'G1', 'foto': '', 'is_komandan': True},
    {'nama': 'Mang Roni', 'kontak': '0812-3456-1102', 'group_key': 'G1', 'foto': ''},
    {'nama': 'Mang Sandi', 'kontak': '0812-3456-1103', 'group_key': 'G2', 'foto': ''},
    {'nama': 'Mang Ende', 'kontak': '0812-3456-1104', 'group_key': 'G2', 'foto': ''},
    {'nama': 'Mang Ajay', 'kontak': '0812-3456-1105', 'group_key': 'G3', 'foto': ''},
    {'nama': 'Fadil', 'kontak': '0812-3456-1106', 'group_key': 'G3', 'foto': ''},
]

def build_jadwal_satpam():
    """Generate satpam schedule Aug 1, 2025 - Dec 31, 2026 with rotation:
    D1-Pagi: G1, D1-Malam: G2, D2-Pagi: G3, D2-Malam: G1, D3-Pagi: G2, D3-Malam: G3, then repeat.
    """
    from datetime import date, timedelta
    records = []
    start = date(2025, 8, 1)
    end = date(2026, 12, 31)
    shift_idx = 0
    current = start
    while current <= end:
        for shift_type in ('pagi', 'malam'):
            key = ['G1', 'G2', 'G3'][shift_idx % 3]
            g = SATPAM_GROUPS[key]
            records.append({
                'id': str(uuid4()),
                'tanggal': current.isoformat(),
                'shift': shift_type,
                'jam': '07:00 - 18:00' if shift_type == 'pagi' else '18:00 - 07:00',
                'group_key': key,
                'group_name': g['nama'],
                'personel': list(g['personel']),
                'catatan': '',
            })
            shift_idx += 1
        current += timedelta(days=1)
    return records

SEED_UMKM = [
    {'id': 'um1', 'nama': 'Warung Bu Nia', 'pemilik': 'Nia Kurniasih', 'kategori': 'Kuliner', 'blok': 'C-08', 'kontak': '0812-3456-7895', 'deskripsi': 'Menjual nasi kuning, gorengan, dan aneka jajanan pasar setiap pagi.', 'image': 'https://images.unsplash.com/photo-1504674900247-0877df9cc836?w=600'},
    {'id': 'um2', 'nama': 'Laundry Kilat DMR', 'pemilik': 'Siti Rahayu', 'kategori': 'Jasa', 'blok': 'B-05', 'kontak': '0812-3456-7893', 'deskripsi': 'Cuci kering & setrika, selesai 1 hari. Antar jemput gratis di dalam komplek.', 'image': 'https://images.unsplash.com/photo-1610557892470-55d9e80c0bce?w=600'},
    {'id': 'um3', 'nama': 'Kue Kering Homemade', 'pemilik': 'Ibu Rina', 'kategori': 'Kuliner', 'blok': 'A-07', 'kontak': '0812-3456-2222', 'deskripsi': 'Nastar, kastengel, putri salju - order minimal H-3.', 'image': 'https://images.unsplash.com/photo-1558961363-fa8fdf82db35?w=600'},
    {'id': 'um4', 'nama': 'Servis AC & Elektronik', 'pemilik': 'Pak Deden', 'kategori': 'Jasa', 'blok': 'C-12', 'kontak': '0812-3456-7894', 'deskripsi': 'Servis, cuci, dan pasang AC. Panggilan segera.', 'image': 'https://images.unsplash.com/photo-1621905251189-08b45d6a269e?w=600'},
]
