"""
Model SQLAlchemy untuk PMB-UBL.
Berisi: User, Prodi, Gelombang, Pendaftar, Dokumen, Pembayaran.
Relasi antar tabel memakai db.relationship.
"""
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from app import db


# ===================== KONSTANTA STATUS =====================
# State machine status pendaftaran (urut sesuai alur bisnis)
STATUS_FLOW = [
    "REGISTRASI",
    "ISI_BIODATA",
    "UPLOAD_DOKUMEN",
    "MENUNGGU_PEMBAYARAN",
    "VERIFIKASI_BAYAR",
    "MENUNGGU_VERIF",
    "VERIFIKASI_ADM",
    "MENUNGGU_SELEKSI",
    "SELEKSI_NILAI",
    "DAFTAR_ULANG",
    "KONFIRMASI_UKT",
    "GENERATE_NIM",
    "CETAK_KTM",
    "MAHASISWA_AKTIF",
]

# Label Bahasa Indonesia untuk tiap status (ditampilkan di UI)
STATUS_LABEL = {
    "REGISTRASI": "Registrasi Akun",
    "ISI_BIODATA": "Pengisian Biodata",
    "UPLOAD_DOKUMEN": "Upload Dokumen",
    "MENUNGGU_PEMBAYARAN": "Menunggu Pembayaran",
    "VERIFIKASI_BAYAR": "Verifikasi Pembayaran",
    "MENUNGGU_VERIF": "Menunggu Verifikasi Dokumen",
    "VERIFIKASI_ADM": "Verifikasi Administrasi",
    "MENUNGGU_SELEKSI": "Menunggu Seleksi",
    "SELEKSI_NILAI": "Proses Seleksi Nilai",
    "DAFTAR_ULANG": "Daftar Ulang",
    "KONFIRMASI_UKT": "Konfirmasi UKT",
    "GENERATE_NIM": "Generate NIM",
    "CETAK_KTM": "Cetak KTM",
    "MAHASISWA_AKTIF": "Mahasiswa Aktif",
    "PENGUMUMAN_GAGAL": "Tidak Lulus Seleksi",
}


class User(db.Model):
    """Akun login: calon mahasiswa, admin, atau super admin."""
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    no_hp = db.Column(db.String(20), nullable=True)
    # role: 'calon', 'admin', 'super_admin'
    role = db.Column(db.String(20), nullable=False, default="calon")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relasi 1-1 ke Pendaftar (hanya untuk role calon)
    pendaftar = db.relationship("Pendaftar", backref="user", uselist=False,
                                cascade="all, delete-orphan")

    def set_password(self, password):
        """Hash dan simpan password memakai werkzeug."""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """Verifikasi password terhadap hash tersimpan."""
        return check_password_hash(self.password_hash, password)

    def is_admin(self):
        """True jika user adalah admin atau super_admin."""
        return self.role in ("admin", "super_admin")


class Prodi(db.Model):
    """Master Program Studi."""
    __tablename__ = "prodi"

    id = db.Column(db.Integer, primary_key=True)
    kode = db.Column(db.String(2), unique=True, nullable=False)  # cth: '01'
    nama = db.Column(db.String(100), nullable=False)
    fakultas = db.Column(db.String(50), nullable=False)
    jenjang = db.Column(db.String(5), nullable=False)  # S1 / D3
    kuota = db.Column(db.Integer, nullable=False, default=40)
    biaya_kuliah = db.Column(db.Integer, nullable=False, default=0)  # UKT
    lama_studi = db.Column(db.Integer, nullable=False, default=4)  # tahun

    def __repr__(self):
        return f"<Prodi {self.kode} {self.nama}>"


class Gelombang(db.Model):
    """Master Gelombang pendaftaran."""
    __tablename__ = "gelombang"

    id = db.Column(db.Integer, primary_key=True)
    nama = db.Column(db.String(100), nullable=False)
    tgl_buka = db.Column(db.Date, nullable=False)
    tgl_tutup = db.Column(db.Date, nullable=False)
    biaya = db.Column(db.Integer, nullable=False, default=0)  # biaya pendaftaran
    aktif = db.Column(db.Boolean, default=True)
    tahun_ajar = db.Column(db.String(20), nullable=False, default="2025/2026")


class Pendaftar(db.Model):
    """Data lengkap calon mahasiswa (biodata + status pendaftaran)."""
    __tablename__ = "pendaftar"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    no_pendaftaran = db.Column(db.String(30), unique=True, nullable=True)

    # --- Biodata diri ---
    nama_lengkap = db.Column(db.String(120), nullable=True)
    nik = db.Column(db.String(16), unique=True, nullable=True)
    tempat_lahir = db.Column(db.String(60), nullable=True)
    tanggal_lahir = db.Column(db.Date, nullable=True)
    jenis_kelamin = db.Column(db.String(15), nullable=True)
    agama = db.Column(db.String(20), nullable=True)
    no_hp = db.Column(db.String(20), nullable=True)
    email = db.Column(db.String(120), nullable=True)

    # --- Alamat ---
    alamat = db.Column(db.String(255), nullable=True)
    rt = db.Column(db.String(5), nullable=True)
    rw = db.Column(db.String(5), nullable=True)
    kelurahan = db.Column(db.String(60), nullable=True)
    kecamatan = db.Column(db.String(60), nullable=True)
    kabupaten = db.Column(db.String(60), nullable=True)
    provinsi = db.Column(db.String(60), nullable=True)
    kode_pos = db.Column(db.String(10), nullable=True)

    # --- Data orang tua ---
    nama_ayah = db.Column(db.String(120), nullable=True)
    nama_ibu = db.Column(db.String(120), nullable=True)
    pekerjaan_ortu = db.Column(db.String(80), nullable=True)
    penghasilan_ortu = db.Column(db.String(50), nullable=True)

    # --- Data sekolah asal ---
    asal_sekolah = db.Column(db.String(120), nullable=True)
    tahun_lulus = db.Column(db.Integer, nullable=True)
    jurusan_sekolah = db.Column(db.String(80), nullable=True)
    nilai_rapor = db.Column(db.Float, nullable=True)

    # --- Pilihan prodi & jalur ---
    prodi_1_id = db.Column(db.Integer, db.ForeignKey("prodi.id"), nullable=True)
    prodi_2_id = db.Column(db.Integer, db.ForeignKey("prodi.id"), nullable=True)
    jalur_masuk = db.Column(db.String(20), nullable=True)  # Reguler/Prestasi/Beasiswa
    gelombang_id = db.Column(db.Integer, db.ForeignKey("gelombang.id"), nullable=True)

    # --- Status & seleksi ---
    status = db.Column(db.String(30), nullable=False, default="REGISTRASI")
    biodata_final = db.Column(db.Boolean, default=False)  # True jika sudah submit final

    nilai_tes = db.Column(db.Float, nullable=True)
    nilai_wawancara = db.Column(db.Float, nullable=True)
    nilai_total = db.Column(db.Float, nullable=True)

    lulus = db.Column(db.Boolean, nullable=True)  # None=belum, True=lulus, False=gagal
    prodi_diterima_id = db.Column(db.Integer, db.ForeignKey("prodi.id"), nullable=True)
    alasan_gagal = db.Column(db.String(255), nullable=True)

    catatan_admin = db.Column(db.String(255), nullable=True)  # catatan penolakan/verifikasi

    # --- Daftar ulang ---
    konfirmasi_daftar_ulang = db.Column(db.Boolean, default=False)

    # --- NIM & KTM ---
    nim = db.Column(db.String(20), unique=True, nullable=True)
    tahun_masuk = db.Column(db.Integer, nullable=True)
    tahun_keluar = db.Column(db.Integer, nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relasi
    prodi_1 = db.relationship("Prodi", foreign_keys=[prodi_1_id])
    prodi_2 = db.relationship("Prodi", foreign_keys=[prodi_2_id])
    prodi_diterima = db.relationship("Prodi", foreign_keys=[prodi_diterima_id])
    gelombang = db.relationship("Gelombang", foreign_keys=[gelombang_id])
    dokumen = db.relationship("Dokumen", backref="pendaftar",
                              cascade="all, delete-orphan")
    pembayaran = db.relationship("Pembayaran", backref="pendaftar",
                                 cascade="all, delete-orphan")

    def status_label(self):
        """Mengembalikan label Bahasa Indonesia dari status saat ini."""
        return STATUS_LABEL.get(self.status, self.status)

    def status_index(self):
        """Posisi status di STATUS_FLOW untuk progress bar (-1 jika gagal)."""
        if self.status == "PENGUMUMAN_GAGAL":
            return -1
        try:
            return STATUS_FLOW.index(self.status)
        except ValueError:
            return 0

    def progress_persen(self):
        """Persentase progres pendaftaran (0-100)."""
        idx = self.status_index()
        if idx < 0:
            return 100
        return int((idx / (len(STATUS_FLOW) - 1)) * 100)

    def dokumen_wajib_lengkap(self):
        """Cek minimal 5 dokumen wajib sudah diupload."""
        wajib = {"KTP", "KK", "Ijazah", "Transkrip", "Pas Foto"}
        uploaded = {d.jenis for d in self.dokumen}
        return wajib.issubset(uploaded)

    def get_foto(self):
        """Mengembalikan nama file pas foto (untuk KTM), atau None."""
        for d in self.dokumen:
            if d.jenis == "Pas Foto":
                return d.filename
        return None


class Dokumen(db.Model):
    """Dokumen yang diupload calon mahasiswa."""
    __tablename__ = "dokumen"

    id = db.Column(db.Integer, primary_key=True)
    pendaftar_id = db.Column(db.Integer, db.ForeignKey("pendaftar.id"), nullable=False)
    jenis = db.Column(db.String(40), nullable=False)  # KTP, KK, Ijazah, dst
    filename = db.Column(db.String(255), nullable=False)  # nama file uuid
    nama_asli = db.Column(db.String(255), nullable=True)
    # status: 'Menunggu Verifikasi', 'Terverifikasi', 'Ditolak'
    status = db.Column(db.String(30), default="Menunggu Verifikasi")
    catatan = db.Column(db.String(255), nullable=True)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)


class Pembayaran(db.Model):
    """Transaksi pembayaran (pendaftaran atau UKT)."""
    __tablename__ = "pembayaran"

    id = db.Column(db.Integer, primary_key=True)
    pendaftar_id = db.Column(db.Integer, db.ForeignKey("pendaftar.id"), nullable=False)

    jenis = db.Column(db.String(20), default="PENDAFTARAN")  # PENDAFTARAN / UKT
    metode = db.Column(db.String(20), nullable=True)  # MANUAL / VA
    kode_bayar = db.Column(db.String(40), nullable=True)  # BAYAR-... atau VA 8888-...
    nominal = db.Column(db.Integer, nullable=False, default=0)
    bukti_filename = db.Column(db.String(255), nullable=True)  # bukti transfer manual
    # status: 'Menunggu', 'Lunas', 'Ditolak'
    status = db.Column(db.String(20), default="Menunggu")
    catatan = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
