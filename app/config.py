"""
Konfigurasi aplikasi Flask PMB-UBL.
Semua path memakai os.path.join agar cross-platform (Windows/Linux).
"""
import os

# Direktori dasar = folder root project (Pendaftaran UBL/)
BASE_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
# Direktori package app/
APP_DIR = os.path.join(BASE_DIR, "app")


class Config:
    """Konfigurasi utama aplikasi."""

    # Secret key untuk session & CSRF token
    SECRET_KEY = os.environ.get("SECRET_KEY", "ubl-pmb-rahasia-2025-uas-flask")

    # Database SQLite disimpan di root project
    SQLALCHEMY_DATABASE_URI = "sqlite:///" + os.path.join(BASE_DIR, "pmb_ubl.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # CSRF protection aktif (WAJIB)
    WTF_CSRF_ENABLED = True

    # Folder upload
    UPLOAD_FOLDER = os.path.join(APP_DIR, "static", "uploads")
    UPLOAD_DOKUMEN = os.path.join(UPLOAD_FOLDER, "dokumen")
    UPLOAD_BUKTI = os.path.join(UPLOAD_FOLDER, "bukti")

    # Batas ukuran file upload: 2 MB per file
    MAX_CONTENT_LENGTH = 2 * 1024 * 1024

    # Ekstensi file yang diperbolehkan
    ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "pdf"}

    # Path logo (sudah ada di static)
    LOGO_PATH = os.path.join(APP_DIR, "static", "logo-budi-luhur.png")
