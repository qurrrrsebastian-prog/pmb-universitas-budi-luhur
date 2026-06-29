"""
Generator PDF PMB-UBL menggunakan fpdf2:
- generate_surat_kelulusan(): Surat resmi kelulusan dengan kop & logo.
- generate_ktm_pdf(): Kartu Tanda Mahasiswa landscape, 2 KTM per halaman A4.
- generate_qr(): Membuat QR code berisi NIM untuk KTM.

Logo diambil dari app/static/logo-budi-luhur.png.
"""
import os
import io
from datetime import datetime
from fpdf import FPDF
import qrcode
from flask import current_app

# Warna tema kampus
NAVY = (0, 51, 102)
GOLD = (255, 215, 0)
WHITE = (255, 255, 255)


def _logo_path():
    """Path absolut file logo (cross-platform)."""
    return current_app.config["LOGO_PATH"]


def generate_qr(data):
    """Membuat QR code dari data (NIM) dan mengembalikan path file PNG sementara."""
    qr = qrcode.make(data)
    tmp_dir = current_app.config["UPLOAD_FOLDER"]
    path = os.path.join(tmp_dir, f"qr_tmp_{data}.png")
    qr.save(path)
    return path


def generate_surat_kelulusan(pendaftar):
    """
    Membuat Surat Keterangan Lulus Seleksi (PDF A4 portrait).
    Mengembalikan bytes PDF.
    """
    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.add_page()

    # ---- KOP SURAT ----
    logo = _logo_path()
    if os.path.exists(logo):
        pdf.image(logo, x=15, y=12, w=22)

    pdf.set_text_color(*NAVY)
    pdf.set_font("Helvetica", "B", 16)
    pdf.set_xy(40, 12)
    pdf.cell(0, 7, "UNIVERSITAS BUDI LUHUR", ln=1)
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_x(40)
    pdf.cell(0, 6, "Panitia Penerimaan Mahasiswa Baru (PMB)", ln=1)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_x(40)
    pdf.cell(0, 5, "Jl. Ciledug Raya, Petukangan Utara, Jakarta Selatan 12260", ln=1)
    pdf.set_x(40)
    pdf.cell(0, 5, "Telp: (021) 5853753  |  www.budiluhur.ac.id", ln=1)

    # Garis pembatas kop
    pdf.set_draw_color(*NAVY)
    pdf.set_line_width(0.8)
    pdf.line(15, 38, 195, 38)
    pdf.set_line_width(0.3)
    pdf.line(15, 39, 195, 39)

    # ---- JUDUL ----
    pdf.ln(12)
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Helvetica", "BU", 13)
    pdf.cell(0, 8, "SURAT KETERANGAN LULUS SELEKSI", ln=1, align="C")
    no_surat = f"Nomor: {pendaftar.id:04d}/PMB-UBL/{datetime.now().year}"
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 6, no_surat, ln=1, align="C")

    # ---- ISI ----
    pdf.ln(8)
    pdf.set_font("Helvetica", "", 11)
    pdf.multi_cell(0, 7, "Dengan ini Panitia Penerimaan Mahasiswa Baru Universitas "
                   "Budi Luhur menerangkan bahwa:")
    pdf.ln(2)

    prodi = pendaftar.prodi_diterima
    rows = [
        ("Nama Lengkap", pendaftar.nama_lengkap or "-"),
        ("No. Pendaftaran", pendaftar.no_pendaftaran or "-"),
        ("NIM", pendaftar.nim or "(akan diterbitkan saat daftar ulang)"),
        ("Program Studi", prodi.nama if prodi else "-"),
        ("Fakultas", prodi.fakultas if prodi else "-"),
        ("Jenjang", prodi.jenjang if prodi else "-"),
        ("Nilai Total", str(pendaftar.nilai_total or "-")),
    ]
    for label, val in rows:
        pdf.set_font("Helvetica", "", 11)
        pdf.cell(55, 8, f"  {label}")
        pdf.cell(5, 8, ":")
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(0, 8, str(val), ln=1)

    pdf.ln(4)
    pdf.set_font("Helvetica", "", 11)
    pdf.multi_cell(0, 7, "Dinyatakan LULUS seleksi penerimaan mahasiswa baru dan "
                   "berhak melakukan daftar ulang sesuai jadwal yang ditentukan. "
                   "Surat ini dibuat untuk dapat dipergunakan sebagaimana mestinya.")

    # ---- TTD ----
    pdf.ln(12)
    tgl = datetime.now().strftime("%d %B %Y")
    pdf.set_x(120)
    pdf.cell(0, 6, f"Jakarta, {tgl}", ln=1)
    pdf.set_x(120)
    pdf.cell(0, 6, "Ketua Panitia PMB,", ln=1)
    pdf.ln(18)
    pdf.set_x(120)
    pdf.set_font("Helvetica", "BU", 11)
    pdf.cell(0, 6, "Dr. Budi Luhur, M.Kom.", ln=1)

    return bytes(pdf.output())


def generate_ktm_pdf(pendaftar):
    """
    Membuat Kartu Tanda Mahasiswa (KTM) format landscape, 2 kartu per halaman A4.
    Mengembalikan bytes PDF.
    """
    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.add_page()
    # Gambar 2 KTM (atas & bawah) untuk kemudahan cetak
    _draw_ktm(pdf, x=15, y=20, pendaftar=pendaftar)
    _draw_ktm(pdf, x=15, y=120, pendaftar=pendaftar)
    return bytes(pdf.output())


def _draw_ktm(pdf, x, y, pendaftar):
    """Menggambar satu kartu KTM (85x54mm style) pada posisi (x,y)."""
    W, H = 180, 90  # ukuran kartu (diperbesar agar terbaca)

    # Latar navy
    pdf.set_fill_color(*NAVY)
    pdf.rect(x, y, W, H, style="F")
    # Bar emas atas
    pdf.set_fill_color(*GOLD)
    pdf.rect(x, y, W, 16, style="F")

    # Logo
    logo = _logo_path()
    if os.path.exists(logo):
        pdf.image(logo, x=x + 3, y=y + 2, w=12)

    # Header teks
    pdf.set_xy(x + 18, y + 2)
    pdf.set_text_color(*NAVY)
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 6, "UNIVERSITAS BUDI LUHUR", ln=0)
    pdf.set_xy(x + 18, y + 9)
    pdf.set_font("Helvetica", "B", 8)
    pdf.cell(0, 5, "KARTU TANDA MAHASISWA", ln=0)

    # Foto mahasiswa
    foto = pendaftar.get_foto()
    foto_x, foto_y, foto_w, foto_h = x + 6, y + 22, 28, 36
    pdf.set_fill_color(*WHITE)
    pdf.rect(foto_x, foto_y, foto_w, foto_h, style="F")
    if foto:
        foto_path = os.path.join(current_app.config["UPLOAD_DOKUMEN"], foto)
        if os.path.exists(foto_path) and not foto.lower().endswith(".pdf"):
            try:
                pdf.image(foto_path, x=foto_x, y=foto_y, w=foto_w, h=foto_h)
            except Exception:
                pass  # jika foto rusak, biarkan kotak putih

    # Data teks
    prodi = pendaftar.prodi_diterima
    info = [
        ("NIM", pendaftar.nim or "-"),
        ("Nama", pendaftar.nama_lengkap or "-"),
        ("Program Studi", prodi.nama if prodi else "-"),
        ("Fakultas", prodi.fakultas if prodi else "-"),
        ("Angkatan", str(pendaftar.tahun_masuk or "-")),
        ("Masa Studi", f"{pendaftar.tahun_masuk}-{pendaftar.tahun_keluar}"
                       if pendaftar.tahun_masuk else "-"),
    ]
    tx = x + 40
    ty = y + 22
    pdf.set_text_color(*WHITE)
    for label, val in info:
        pdf.set_xy(tx, ty)
        pdf.set_font("Helvetica", "", 8)
        pdf.cell(26, 5, label)
        pdf.cell(3, 5, ":")
        pdf.set_font("Helvetica", "B", 8)
        pdf.cell(0, 5, str(val)[:32], ln=0)
        ty += 6

    # QR code berisi NIM
    if pendaftar.nim:
        qr_path = generate_qr(pendaftar.nim)
        pdf.image(qr_path, x=x + W - 26, y=y + H - 26, w=22)
        try:
            os.remove(qr_path)  # hapus QR sementara
        except OSError:
            pass
