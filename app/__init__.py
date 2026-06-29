"""
Application factory PMB-UBL.
Membuat instance Flask, inisialisasi database, registrasi blueprint,
membuat folder upload otomatis, dan mendaftarkan error handler.
"""
import os
from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect

# Inisialisasi ekstensi (tanpa app dulu, agar bisa dipakai di modul lain)
db = SQLAlchemy()
csrf = CSRFProtect()  # proteksi CSRF global + sediakan csrf_token() di template


def create_app(config_class="app.config.Config"):
    """Factory function membuat dan mengkonfigurasi aplikasi Flask."""
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Buat folder upload otomatis jika belum ada
    os.makedirs(app.config["UPLOAD_DOKUMEN"], exist_ok=True)
    os.makedirs(app.config["UPLOAD_BUKTI"], exist_ok=True)

    # Inisialisasi database & CSRF dengan app
    db.init_app(app)
    csrf.init_app(app)

    # Import model agar terdaftar di metadata (dipakai create_all)
    from app import models  # noqa: F401

    # Registrasi blueprint route
    from app.routes.auth import auth_bp
    from app.routes.pendaftar import pendaftar_bp
    from app.routes.admin import admin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(pendaftar_bp)
    app.register_blueprint(admin_bp)

    # Buat tabel database jika belum ada
    with app.app_context():
        db.create_all()

    # Context processor: kirim tahun & data umum ke semua template
    @app.context_processor
    def inject_globals():
        """Menyuntikkan variabel global ke semua template."""
        from datetime import datetime
        return {"current_year": datetime.now().year}

    # ---- Error handler custom ----
    @app.errorhandler(403)
    def forbidden(e):
        """Halaman 403 Forbidden."""
        return render_template("errors.html", code=403,
                               msg="Akses ditolak. Anda tidak punya hak akses."), 403

    @app.errorhandler(404)
    def not_found(e):
        """Halaman 404 Not Found."""
        return render_template("errors.html", code=404,
                               msg="Halaman yang Anda cari tidak ditemukan."), 404

    @app.errorhandler(500)
    def server_error(e):
        """Halaman 500 Internal Server Error."""
        return render_template("errors.html", code=500,
                               msg="Terjadi kesalahan pada server."), 500

    @app.errorhandler(413)
    def too_large(e):
        """File upload melebihi batas ukuran."""
        return render_template("errors.html", code=413,
                               msg="Ukuran file terlalu besar. Maksimal 2 MB."), 413

    return app
