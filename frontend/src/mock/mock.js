// Mock data untuk aplikasi WARGA RT DM Residence Garut
export const DEFAULT_LOGO = "https://customer-assets-jai6qajn.emergentagent.net/job_f64ec5c6-2d4a-4f59-8e14-d939a65f9467/artifacts/zm4q0ej0_LOGO%20DM%20RESIDENCE%20%231.png";

export const DEFAULT_THEME = {
  primary: "#047857",
  primaryDark: "#065f46",
  accent: "#f59e0b",
  logo: DEFAULT_LOGO,
  favicon: DEFAULT_LOGO,
  appName: "WARGA RT DM RESIDENCE",
  appTagline: "GUYUB - RUKUN - SAUYUNAN",
  headerTitle: "WARGA RT DM RESIDENCE - GARUT",
  welcomeText: "Aplikasi digital terpadu untuk pengelolaan administrasi Warga DM Residence agar lebih transparan, mudah dan nyaman bagi seluruh penghuni.",
};

export const MOCK_USERS = [
  { id: "u1", name: "Super Admin", email: "superadmin@dmr.id", password: "admin123", role: "super_admin", phone: "081234567890", blok: "-", avatar: "", status: "active", joinedAt: "2024-01-01" },
  { id: "u2", name: "H. Ahmad Suryana", email: "ketua@dmr.id", password: "ketua123", role: "admin", phone: "081234567891", blok: "A-01", avatar: "", status: "active", joinedAt: "2024-01-05" },
  { id: "u3", name: "Budi Santoso", email: "budi@dmr.id", password: "warga123", role: "warga", phone: "081234567892", blok: "A-02", avatar: "", status: "active", joinedAt: "2024-02-10" },
  { id: "u4", name: "Siti Rahayu", email: "siti@dmr.id", password: "warga123", role: "warga", phone: "081234567893", blok: "B-05", avatar: "", status: "active", joinedAt: "2024-03-15" },
  { id: "u5", name: "Deden Kurnia", email: "deden@dmr.id", password: "warga123", role: "warga", phone: "081234567894", blok: "C-12", avatar: "", status: "active", joinedAt: "2024-04-20" },
  { id: "u6", name: "Nia Kurniasih", email: "nia@dmr.id", password: "warga123", role: "warga", phone: "081234567895", blok: "C-08", avatar: "", status: "pending", joinedAt: "2025-06-15" },
];

export const MOCK_PENGUMUMAN = [
  { id: "p1", title: "Kerja Bakti Bulanan - Minggu Pagi", category: "Kegiatan", body: "Diberitahukan kepada seluruh warga DM Residence, akan diadakan kerja bakti bulanan pada hari Minggu, 27 Juli 2025 pukul 07.00 WIB. Mari kita bersama menjaga kebersihan lingkungan.", author: "H. Ahmad Suryana", date: "2025-07-20", pinned: true, image: "https://images.unsplash.com/photo-1532629345422-7515f3d16bb6?w=800" },
  { id: "p2", title: "Pembayaran Iuran Bulan Juli 2025", category: "Keuangan", body: "Batas pembayaran iuran bulanan warga bulan Juli adalah tanggal 25 Juli 2025. Silakan transfer ke rekening kas RT atau bayar langsung ke Bendahara.", author: "Bendahara RT", date: "2025-07-18", pinned: true, image: "" },
  { id: "p3", title: "Pemadaman Listrik Terjadwal PLN", category: "Info", body: "PLN akan melakukan pemeliharaan jaringan pada hari Rabu, 30 Juli 2025 pukul 09.00 - 12.00 WIB. Mohon warga bersiap.", author: "Sekretaris RT", date: "2025-07-15", pinned: false, image: "" },
  { id: "p4", title: "Peringatan HUT RI ke-80", category: "Kegiatan", body: "Panitia 17 Agustus mengundang seluruh warga untuk berpartisipasi dalam lomba-lomba menarik. Daftar melalui koordinator blok.", author: "Panitia 17-an", date: "2025-07-10", pinned: false, image: "https://images.unsplash.com/photo-1567817267249-64ca6cd48cf1?w=800" },
  { id: "p5", title: "Rapat Warga Triwulan", category: "Rapat", body: "Rapat warga akan diselenggarakan di Aula RW pada Sabtu, 2 Agustus 2025 pukul 19.30 WIB. Agenda: laporan keuangan dan rencana pembangunan.", author: "Ketua RT", date: "2025-07-08", pinned: false, image: "" },
];

export const MOCK_IURAN = [
  { id: "i1", warga: "H. Ahmad Suryana", blok: "A-01", bulan: "Juli 2025", jumlah: 150000, status: "lunas", tanggal: "2025-07-05", metode: "Transfer" },
  { id: "i2", warga: "Budi Santoso", blok: "A-02", bulan: "Juli 2025", jumlah: 150000, status: "lunas", tanggal: "2025-07-08", metode: "Tunai" },
  { id: "i3", warga: "Siti Rahayu", blok: "B-05", bulan: "Juli 2025", jumlah: 150000, status: "belum", tanggal: "-", metode: "-" },
  { id: "i4", warga: "Deden Kurnia", blok: "C-12", bulan: "Juli 2025", jumlah: 150000, status: "lunas", tanggal: "2025-07-10", metode: "QRIS" },
  { id: "i5", warga: "Nia Kurniasih", blok: "C-08", bulan: "Juli 2025", jumlah: 150000, status: "belum", tanggal: "-", metode: "-" },
  { id: "i6", warga: "H. Ahmad Suryana", blok: "A-01", bulan: "Juni 2025", jumlah: 150000, status: "lunas", tanggal: "2025-06-04", metode: "Transfer" },
  { id: "i7", warga: "Budi Santoso", blok: "A-02", bulan: "Juni 2025", jumlah: 150000, status: "lunas", tanggal: "2025-06-06", metode: "Tunai" },
];

export const MOCK_KAS = {
  saldoAwal: 12500000,
  pemasukan: 4500000,
  pengeluaran: 2350000,
  saldoAkhir: 14650000,
  transaksi: [
    { id: "t1", tanggal: "2025-07-20", keterangan: "Iuran Warga Juli", jenis: "masuk", jumlah: 4500000 },
    { id: "t2", tanggal: "2025-07-18", keterangan: "Beli semen & cat pos ronda", jenis: "keluar", jumlah: 850000 },
    { id: "t3", tanggal: "2025-07-15", keterangan: "Honor petugas kebersihan", jenis: "keluar", jumlah: 1200000 },
    { id: "t4", tanggal: "2025-07-10", keterangan: "Konsumsi rapat warga", jenis: "keluar", jumlah: 300000 },
  ],
};

export const MOCK_LAPORAN = [
  { id: "l1", title: "Lampu jalan blok B mati", category: "Infrastruktur", pelapor: "Siti Rahayu", blok: "B-05", status: "proses", tanggal: "2025-07-19", deskripsi: "Lampu jalan depan rumah B-05 sudah mati sejak 3 hari yang lalu." },
  { id: "l2", title: "Suara bising renovasi", category: "Keamanan/Ketertiban", pelapor: "Deden Kurnia", blok: "C-12", status: "selesai", tanggal: "2025-07-15", deskripsi: "Renovasi di C-14 sudah lewat batas jam istirahat malam." },
  { id: "l3", title: "Selokan tersumbat", category: "Kebersihan", pelapor: "Budi Santoso", blok: "A-02", status: "baru", tanggal: "2025-07-21", deskripsi: "Selokan di depan A-02 sampai A-05 tersumbat, air menggenang." },
  { id: "l4", title: "Kucing liar berkeliaran", category: "Lingkungan", pelapor: "Nia Kurniasih", blok: "C-08", status: "proses", tanggal: "2025-07-18", deskripsi: "Kucing liar sering masuk taman komplek dan mengotori." },
];

export const MOCK_KEGIATAN = [
  { id: "k1", nama: "Kerja Bakti Bulanan", tanggal: "2025-07-27", jam: "07:00", lokasi: "Seluruh Komplek", pj: "Ketua RT", image: "https://images.unsplash.com/photo-1532629345422-7515f3d16bb6?w=800" },
  { id: "k2", nama: "Rapat Warga Triwulan", tanggal: "2025-08-02", jam: "19:30", lokasi: "Aula RW", pj: "Sekretaris", image: "https://images.unsplash.com/photo-1517048676732-d65bc937f952?w=800" },
  { id: "k3", nama: "Lomba HUT RI ke-80", tanggal: "2025-08-17", jam: "08:00", lokasi: "Lapangan Komplek", pj: "Panitia 17-an", image: "https://images.unsplash.com/photo-1567817267249-64ca6cd48cf1?w=800" },
  { id: "k4", nama: "Pengajian Rutin Ibu-ibu", tanggal: "2025-07-25", jam: "14:00", lokasi: "Musholla An-Nur", pj: "Ibu Nia", image: "https://images.unsplash.com/photo-1519681393784-d120267933ba?w=800" },
];

export const MOCK_GALERI = [
  { id: "g1", title: "Kerja Bakti Juni 2025", url: "https://images.unsplash.com/photo-1532629345422-7515f3d16bb6?w=800", date: "2025-06-29" },
  { id: "g2", title: "Peringatan Idul Adha", url: "https://images.unsplash.com/photo-1519681393784-d120267933ba?w=800", date: "2025-06-17" },
  { id: "g3", title: "Buka Puasa Bersama", url: "https://images.unsplash.com/photo-1544025162-d76694265947?w=800", date: "2025-03-20" },
  { id: "g4", title: "HUT RI ke-79", url: "https://images.unsplash.com/photo-1567817267249-64ca6cd48cf1?w=800", date: "2024-08-17" },
  { id: "g5", title: "Rapat Warga Q2", url: "https://images.unsplash.com/photo-1517048676732-d65bc937f952?w=800", date: "2025-04-10" },
  { id: "g6", title: "Tahun Baru 2025", url: "https://images.unsplash.com/photo-1514525253161-7a46d19cd819?w=800", date: "2025-01-01" },
];

export const MOCK_KONTAK_DARURAT = [
  { id: "kd1", nama: "Ketua RT", nomor: "0812-3456-7891", kategori: "Pengurus", icon: "UserCog" },
  { id: "kd2", nama: "Satpam Komplek", nomor: "0812-3456-1111", kategori: "Keamanan", icon: "Shield" },
  { id: "kd3", nama: "Pos Polisi Terdekat", nomor: "110", kategori: "Polisi", icon: "Siren" },
  { id: "kd4", nama: "Pemadam Kebakaran", nomor: "113", kategori: "Darurat", icon: "Flame" },
  { id: "kd5", nama: "Ambulans / RS Terdekat", nomor: "118", kategori: "Medis", icon: "Ambulance" },
  { id: "kd6", nama: "PLN Gangguan", nomor: "123", kategori: "Utilitas", icon: "Zap" },
  { id: "kd7", nama: "PDAM Garut", nomor: "(0262) 233456", kategori: "Utilitas", icon: "Droplet" },
];

export const MOCK_SURAT = [
  { id: "s1", jenis: "Surat Pengantar Domisili", pemohon: "Budi Santoso", tanggal: "2025-07-18", status: "disetujui", keperluan: "Pembuatan KTP" },
  { id: "s2", jenis: "Surat Keterangan Usaha", pemohon: "Siti Rahayu", tanggal: "2025-07-20", status: "proses", keperluan: "Pengajuan pinjaman UMKM" },
  { id: "s3", jenis: "Surat Pengantar Nikah", pemohon: "Deden Kurnia", tanggal: "2025-07-15", status: "disetujui", keperluan: "Persyaratan nikah di KUA" },
];

export const MOCK_UMKM = [
  { id: "um1", nama: "Warung Bu Nia", pemilik: "Nia Kurniasih", kategori: "Kuliner", blok: "C-08", kontak: "0812-3456-7895", deskripsi: "Menjual nasi kuning, gorengan, dan aneka jajanan pasar setiap pagi.", image: "https://images.unsplash.com/photo-1504674900247-0877df9cc836?w=600" },
  { id: "um2", nama: "Laundry Kilat DMR", pemilik: "Siti Rahayu", kategori: "Jasa", blok: "B-05", kontak: "0812-3456-7893", deskripsi: "Cuci kering & setrika, selesai 1 hari. Antar jemput gratis di dalam komplek.", image: "https://images.unsplash.com/photo-1610557892470-55d9e80c0bce?w=600" },
  { id: "um3", nama: "Kue Kering Homemade", pemilik: "Ibu Rina", kategori: "Kuliner", blok: "A-07", kontak: "0812-3456-2222", deskripsi: "Nastar, kastengel, putri salju - order minimal H-3.", image: "https://images.unsplash.com/photo-1558961363-fa8fdf82db35?w=600" },
  { id: "um4", nama: "Servis AC & Elektronik", pemilik: "Pak Deden", kategori: "Jasa", blok: "C-12", kontak: "0812-3456-7894", deskripsi: "Servis, cuci, dan pasang AC. Panggilan segera.", image: "https://images.unsplash.com/photo-1621905251189-08b45d6a269e?w=600" },
];

export const MENU_ROLES = {
  super_admin: ["dashboard", "pengumuman", "iuran", "kas", "data-warga", "laporan", "kegiatan", "jadwal-satpam", "galeri", "surat", "umkm", "kontak-darurat", "user-management", "pengaturan"],
  admin: ["dashboard", "pengumuman", "iuran", "kas", "data-warga", "laporan", "kegiatan", "jadwal-satpam", "galeri", "surat", "umkm", "kontak-darurat"],
  warga: ["dashboard", "pengumuman", "iuran", "laporan", "kegiatan", "jadwal-satpam", "galeri", "surat", "umkm", "kontak-darurat"],
};
