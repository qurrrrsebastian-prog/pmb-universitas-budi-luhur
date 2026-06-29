"""
Fungsi bantu PMB-UBL:
- Decorator login_required & admin_required
- Generate nomor pendaftaran, kode bayar, virtual account
- Generate NIM (logika matang sesuai spesifikasi)
- Validasi & penyimpanan file upload
- Proses seleksi otomatis (ranking + pengalihan prodi)
"""
import os
import uuid
import random
from functools import wraps
from datetime import datetime
from flask import session, redirect, url_for, flash, current_app
from werkzeug.utils import secure_filename

from app import db
from app.models import Pendaftar, Prodi


# ===================== DECORATOR =====================
def login_required(f):
    """Decorator: pastikan user sudah login (ada session user_id)."""
    @wraps(f)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Silakan login terlebih dahulu untuk mengakses halaman tersebut.",
                  "warning")
            return redirect(url_for("auth.login"))
        return f(*args, **kwargs)
    return wrapper


def admin_required(f):
    """Decorator: pastikan user adalah admin atau super_admin."""
    @wraps(f)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Silakan login sebagai admin terlebih dahulu.", "warning")
            return redirect(url_for("auth.login_admin"))
        if session.get("role") not in ("admin", "super_admin"):
            flash("Akses ditolak. Halaman ini khusus admin.", "danger")
            return redirect(url_for("pendaftar.dashboard"))
        return f(*args, **kwargs)
    return wrapper


def super_admin_required(f):
    """Decorator: pastikan user adalah super_admin."""
    @wraps(f)
    def wrapper(*args, **kwargs):
        if session.get("role") != "super_admin":
            flash("Fitur ini hanya untuk Super Admin.", "danger")
            return redirect(url_for("admin.dashboard"))
        return f(*args, **kwargs)
    return wrapper


# ===================== GENERATOR KODE =====================
def generate_no_pendaftaran():
    """Membuat nomor pendaftaran unik: PMB-2025-XXXXX."""
    tahun = datetime.now().year
    angka = random.randint(10000, 99999)
    return f"PMB-{tahun}-{angka}"


def generate_kode_bayar():
    """Membuat kode bayar manual unik: BAYAR-2025-XXXXX."""
    tahun = datetime.now().year
    angka = random.randint(10000, 99999)
    return f"BAYAR-{tahun}-{angka}"


def generate_virtual_account():
    """Membuat nomor Virtual Account: 8888-2025-XXXXX."""
    tahun = datetime.now().year
    angka = random.randint(10000, 99999)
    return f"8888-{tahun}-{angka}"


# ===================== GENERATE NIM =====================
def generate_nim(pendaftar):
    """
    Generate NIM dengan format:
    [TAHUN_MASUK_2DIGIT][KODE_PRODI_2DIGIT][TGL_LAHIR_DD][BLN_LAHIR_MM][NO_URUT_2DIGIT]

    Contoh: 2025, Prodi 01, lahir 15 Juli 2005, urutan 3 -> 252501150703

    - Nomor urut reset per kombinasi (tahun masuk + kode prodi + tgl + bln lahir).
    - Auto-increment jika ada kembaran dalam kombinasi sama.
    - Cek duplikat sebelum mengembalikan.
    Mengembalikan string NIM, atau None jika data tidak lengkap.
    """
    prodi = pendaftar.prodi_diterima
    if not prodi or not pendaftar.tanggal_lahir:
        return None

    tahun_masuk = pendaftar.tahun_masuk or datetime.now().year
    th2 = str(tahun_masuk)[-2:]            # 2 digit tahun
    kode_prodi = prodi.kode.zfill(2)       # 2 digit kode prodi
    dd = f"{pendaftar.tanggal_lahir.day:02d}"
    mm = f"{pendaftar.tanggal_lahir.month:02d}"

    prefix = f"{th2}{kode_prodi}{dd}{mm}"  # bagian sebelum nomor urut

    # Cari nomor urut berikutnya berdasarkan NIM existing dengan prefix sama
    urut = 1
    while True:
        kandidat = f"{prefix}{urut:02d}"
        sudah_ada = Pendaftar.query.filter_by(nim=kandidat).first()
        if not sudah_ada:
            return kandidat
        urut += 1


# ===================== FILE UPLOAD =====================
def allowed_file(filename):
    """Cek ekstensi file diperbolehkan (jpg, jpeg, png, pdf)."""
    if "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[1].lower()
    return ext in current_app.config["ALLOWED_EXTENSIONS"]


def save_upload(file_storage, folder):
    """
    Simpan file upload dengan nama UUID. Mengembalikan (filename, nama_asli).
    folder: path absolut tujuan (UPLOAD_DOKUMEN / UPLOAD_BUKTI).
    """
    nama_asli = secure_filename(file_storage.filename)
    ext = nama_asli.rsplit(".", 1)[1].lower()
    filename = f"{uuid.uuid4().hex}.{ext}"
    path = os.path.join(folder, filename)
    file_storage.save(path)
    return filename, nama_asli


# ===================== SELEKSI OTOMATIS =====================
def proses_seleksi():
    """
    Proses seleksi seluruh pendaftar yang sudah ada nilai (status SELEKSI_NILAI).

    Langkah:
    1. Hitung nilai_total = tes*0.6 + wawancara*0.4 untuk yang belum dihitung.
    2. Kumpulkan kandidat (passing grade >= 60) per prodi pilihan 1, ranking desc.
    3. Terima sesuai kuota prodi 1. Yang tidak masuk kuota prodi 1 tapi nilai cukup
       -> coba prodi 2 jika masih ada sisa kuota.
    4. Sisanya -> gagal (alasan: nilai < 60 atau kuota penuh).
    Mengembalikan jumlah pendaftar yang diproses.
    """
    PASSING = 60.0
    kandidat = Pendaftar.query.filter(
        Pendaftar.status == "SELEKSI_NILAI",
        Pendaftar.nilai_tes.isnot(None),
        Pendaftar.nilai_wawancara.isnot(None),
    ).all()

    # Hitung total nilai
    for p in kandidat:
        p.nilai_total = round(p.nilai_tes * 0.6 + p.nilai_wawancara * 0.4, 2)

    # Hitung sisa kuota per prodi (kurangi yang sudah diterima sebelumnya)
    sisa_kuota = {}
    for prodi in Prodi.query.all():
        terpakai = Pendaftar.query.filter_by(
            prodi_diterima_id=prodi.id, lulus=True).count()
        sisa_kuota[prodi.id] = max(prodi.kuota - terpakai, 0)

    # Urutkan kandidat dari nilai tertinggi
    kandidat.sort(key=lambda x: x.nilai_total, reverse=True)

    diproses = 0
    for p in kandidat:
        diproses += 1
        if p.nilai_total < PASSING:
            p.lulus = False
            p.status = "PENGUMUMAN_GAGAL"
            p.alasan_gagal = (f"Nilai total {p.nilai_total} di bawah passing "
                              f"grade ({PASSING}).")
            continue

        # Coba prodi pilihan 1
        if p.prodi_1_id and sisa_kuota.get(p.prodi_1_id, 0) > 0:
            p.prodi_diterima_id = p.prodi_1_id
            sisa_kuota[p.prodi_1_id] -= 1
            _terima(p)
        # Coba prodi pilihan 2
        elif p.prodi_2_id and sisa_kuota.get(p.prodi_2_id, 0) > 0:
            p.prodi_diterima_id = p.prodi_2_id
            sisa_kuota[p.prodi_2_id] -= 1
            _terima(p)
        else:
            p.lulus = False
            p.status = "PENGUMUMAN_GAGAL"
            p.alasan_gagal = ("Nilai memenuhi passing grade namun kuota prodi "
                              "pilihan sudah penuh.")

    db.session.commit()
    return diproses


def _terima(p):
    """Tandai pendaftar lulus & set tahun masuk/keluar berdasarkan prodi diterima."""
    p.lulus = True
    p.status = "DAFTAR_ULANG"
    p.alasan_gagal = None
    p.tahun_masuk = datetime.now().year
    if p.prodi_diterima:
        p.tahun_keluar = p.tahun_masuk + p.prodi_diterima.lama_studi
