"""
Route autentikasi PMB-UBL: registrasi, login calon, login admin,
logout, lupa password (simulasi token via flash).
"""
from flask import (Blueprint, render_template, redirect, url_for, flash,
                   session, request)
from app import db
from app.models import User, Pendaftar
from app.forms import RegisterForm, LoginForm
from app.utils.helpers import generate_no_pendaftaran

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/")
def index():
    """Halaman utama: arahkan sesuai status login."""
    if "user_id" in session:
        if session.get("role") in ("admin", "super_admin"):
            return redirect(url_for("admin.dashboard"))
        return redirect(url_for("pendaftar.dashboard"))
    return redirect(url_for("auth.login"))


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    """Registrasi akun calon mahasiswa baru."""
    form = RegisterForm()
    if form.validate_on_submit():
        # Cek email unik
        if User.query.filter_by(email=form.email.data.lower()).first():
            flash("Email sudah terdaftar. Silakan login.", "danger")
            return render_template("auth/register.html", form=form)
        try:
            user = User(email=form.email.data.lower(),
                        no_hp=form.no_hp.data, role="calon")
            user.set_password(form.password.data)
            db.session.add(user)
            db.session.flush()  # dapatkan user.id

            # Buat record Pendaftar dengan nomor pendaftaran & status awal
            pendaftar = Pendaftar(
                user_id=user.id,
                no_pendaftaran=generate_no_pendaftaran(),
                email=user.email,
                no_hp=user.no_hp,
                status="REGISTRASI",
            )
            db.session.add(pendaftar)
            db.session.commit()
            flash("Registrasi berhasil! Silakan login.", "success")
            return redirect(url_for("auth.login"))
        except Exception as e:
            db.session.rollback()
            flash(f"Terjadi kesalahan saat registrasi: {e}", "danger")
    return render_template("auth/register.html", form=form)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    """Login calon mahasiswa."""
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data.lower()).first()
        if user and user.check_password(form.password.data):
            session["user_id"] = user.id
            session["role"] = user.role
            session["email"] = user.email
            flash(f"Selamat datang kembali!", "success")
            if user.is_admin():
                return redirect(url_for("admin.dashboard"))
            return redirect(url_for("pendaftar.dashboard"))
        flash("Email atau password salah.", "danger")
    return render_template("auth/login.html", form=form)


@auth_bp.route("/admin/login", methods=["GET", "POST"])
def login_admin():
    """Login khusus admin / super admin."""
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data.lower()).first()
        if user and user.check_password(form.password.data) and user.is_admin():
            session["user_id"] = user.id
            session["role"] = user.role
            session["email"] = user.email
            flash("Login admin berhasil.", "success")
            return redirect(url_for("admin.dashboard"))
        flash("Kredensial admin salah atau bukan akun admin.", "danger")
    return render_template("admin/login_admin.html", form=form)


@auth_bp.route("/logout")
def logout():
    """Logout: bersihkan session."""
    session.clear()
    flash("Anda telah logout. Sampai jumpa kembali!", "info")
    return redirect(url_for("auth.login"))


@auth_bp.route("/lupa-password", methods=["GET", "POST"])
def lupa_password():
    """Lupa password (simulasi: tampilkan token via flash, tanpa SMTP)."""
    if request.method == "POST":
        email = request.form.get("email", "").lower()
        user = User.query.filter_by(email=email).first()
        if user:
            # Simulasi token reset (tanpa SMTP real)
            import secrets
            token = secrets.token_hex(4)
            flash(f"(Simulasi) Link reset password dikirim ke {email}. "
                  f"Token Anda: {token}", "info")
        else:
            flash("Email tidak ditemukan.", "warning")
        return redirect(url_for("auth.login"))
    return render_template("auth/login.html", form=LoginForm(), lupa=True)
