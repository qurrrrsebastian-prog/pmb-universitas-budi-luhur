"""
Route calon mahasiswa PMB-UBL:
dashboard, biodata, upload dokumen, pembayaran, status, pengumuman,
daftar ulang, cetak KTM (preview & download PDF), surat kelulusan PDF.
"""
import os
from datetime import datetime
from flask import (Blueprint, render_template, redirect, url_for, flash,
                   session, request, send_file, current_app, Response)
from app import db
from app.models import User, Pendaftar, Dokumen, Pembayaran, Prodi, Gelombang
from app.forms import BiodataForm, UploadDokumenForm, BuktiBayarForm
from app.utils.helpers import (login_required, save_upload, generate_kode_bayar,
                               generate_virtual_account)
from app.utils.pdf_generator import generate_ktm_pdf, generate_surat_kelulusan

pendaftar_bp = Blueprint("pendaftar", __name__)


def _current_pendaftar():
    """Ambil record Pendaftar milik user yang sedang login."""
    return Pendaftar.query.filter_by(user_id=session.get("user_id")).first()


@pendaftar_bp.route("/dashboard")
@login_required
def dashboard():
    """Dashboard calon mahasiswa dengan progress bar status."""
    p = _current_pendaftar()
    if not p:
        flash("Data pendaftar tidak ditemukan.", "danger")
        return redirect(url_for("auth.logout"))
    return render_template("pendaftar/dashboard.html", p=p)


@pendaftar_bp.route("/biodata", methods=["GET", "POST"])
@login_required
def biodata():
    """Form isi/edit biodata. Bisa simpan draft atau submit final."""
    p = _current_pendaftar()
    form = BiodataForm(obj=p)

    # Isi pilihan prodi dari database
    prodi_choices = [(0, "-- Pilih Prodi --")] + [
        (pr.id, f"{pr.nama} ({pr.fakultas})") for pr in Prodi.query.all()]
    form.prodi_1.choices = prodi_choices
    form.prodi_2.choices = prodi_choices

    # Jika biodata sudah final, kunci (read-only)
    if p.biodata_final and request.method == "GET":
        flash("Biodata sudah disubmit final dan tidak dapat diubah.", "info")

    if request.method == "GET":
        # Pre-isi pilihan prodi existing
        if p.prodi_1_id:
            form.prodi_1.data = p.prodi_1_id
        if p.prodi_2_id:
            form.prodi_2.data = p.prodi_2_id

    if form.validate_on_submit():
        if p.biodata_final:
            flash("Biodata sudah dikunci, tidak bisa diubah.", "warning")
            return redirect(url_for("pendaftar.dashboard"))

        # Validasi prodi 1 != prodi 2
        if form.prodi_1.data == form.prodi_2.data:
            flash("Prodi pilihan 1 dan 2 tidak boleh sama.", "danger")
            return render_template("pendaftar/biodata_form.html", form=form, p=p)

        # Validasi NIK unik (selain milik sendiri)
        nik_exist = Pendaftar.query.filter(
            Pendaftar.nik == form.nik.data,
            Pendaftar.id != p.id).first()
        if nik_exist:
            flash("NIK sudah digunakan pendaftar lain.", "danger")
            return render_template("pendaftar/biodata_form.html", form=form, p=p)

        try:
            # Simpan field biodata (kecuali field prodi/tombol yang ditangani manual,
            # karena 'prodi_1'/'prodi_2' adalah relationship, bukan kolom langsung)
            skip = {"prodi_1", "prodi_2", "tahun_lulus",
                    "simpan_draft", "submit_final", "csrf_token"}
            for field in form:
                if field.name not in skip:
                    setattr(p, field.name, field.data)
            p.prodi_1_id = form.prodi_1.data
            p.prodi_2_id = form.prodi_2.data
            p.tahun_lulus = int(form.tahun_lulus.data)
            # Set gelombang aktif jika belum ada
            if not p.gelombang_id:
                gel = Gelombang.query.filter_by(aktif=True).first()
                if gel:
                    p.gelombang_id = gel.id

            if form.submit_final.data:
                # Submit final -> lanjut ke upload dokumen
                p.biodata_final = True
                if p.status in ("REGISTRASI", "ISI_BIODATA"):
                    p.status = "UPLOAD_DOKUMEN"
                flash("Biodata berhasil disubmit final. Lanjutkan upload dokumen.",
                      "success")
            else:
                # Simpan draft
                if p.status == "REGISTRASI":
                    p.status = "ISI_BIODATA"
                flash("Biodata berhasil disimpan sebagai draft.", "success")

            db.session.commit()
            return redirect(url_for("pendaftar.dashboard"))
        except Exception as e:
            db.session.rollback()
            flash(f"Gagal menyimpan biodata: {e}", "danger")

    return render_template("pendaftar/biodata_form.html", form=form, p=p)


@pendaftar_bp.route("/dokumen", methods=["GET", "POST"])
@login_required
def upload_dokumen():
    """Upload dokumen wajib & opsional."""
    p = _current_pendaftar()
    if not p.biodata_final:
        flash("Lengkapi & submit biodata final terlebih dahulu.", "warning")
        return redirect(url_for("pendaftar.biodata"))

    form = UploadDokumenForm()
    if form.validate_on_submit():
        try:
            filename, asli = save_upload(form.file.data,
                                         current_app.config["UPLOAD_DOKUMEN"])
            # Hapus dokumen lama dengan jenis sama (ganti)
            lama = Dokumen.query.filter_by(pendaftar_id=p.id,
                                           jenis=form.jenis.data).first()
            if lama:
                old_path = os.path.join(current_app.config["UPLOAD_DOKUMEN"],
                                        lama.filename)
                if os.path.exists(old_path):
                    os.remove(old_path)
                db.session.delete(lama)

            dok = Dokumen(pendaftar_id=p.id, jenis=form.jenis.data,
                          filename=filename, nama_asli=asli,
                          status="Menunggu Verifikasi")
            db.session.add(dok)
            db.session.commit()
            flash(f"Dokumen {form.jenis.data} berhasil diupload.", "success")
        except Exception as e:
            db.session.rollback()
            flash(f"Gagal upload dokumen: {e}", "danger")
        return redirect(url_for("pendaftar.upload_dokumen"))

    dokumen = {d.jenis: d for d in p.dokumen}
    return render_template("pendaftar/upload_dokumen.html",
                           form=form, p=p, dokumen=dokumen)


@pendaftar_bp.route("/dokumen/lanjut")
@login_required
def dokumen_lanjut():
    """Lanjut dari upload dokumen ke pembayaran (gate: 5 dokumen wajib)."""
    p = _current_pendaftar()
    if not p.dokumen_wajib_lengkap():
        flash("Minimal 5 dokumen wajib (KTP, KK, Ijazah, Transkrip, Pas Foto) "
              "harus diupload.", "warning")
        return redirect(url_for("pendaftar.upload_dokumen"))
    if p.status == "UPLOAD_DOKUMEN":
        p.status = "MENUNGGU_PEMBAYARAN"
        db.session.commit()
    flash("Dokumen lengkap. Silakan lakukan pembayaran.", "success")
    return redirect(url_for("pendaftar.pembayaran"))


@pendaftar_bp.route("/pembayaran", methods=["GET", "POST"])
@login_required
def pembayaran():
    """Halaman pembayaran pendaftaran: Manual (upload bukti) atau VA (simulasi)."""
    p = _current_pendaftar()
    form = BuktiBayarForm()

    # Ambil/buat record pembayaran pendaftaran
    bayar = Pembayaran.query.filter_by(
        pendaftar_id=p.id, jenis="PENDAFTARAN").first()
    nominal = p.gelombang.biaya if p.gelombang else 200000

    return render_template("pendaftar/pembayaran.html",
                           p=p, form=form, bayar=bayar, nominal=nominal)


@pendaftar_bp.route("/pembayaran/manual", methods=["POST"])
@login_required
def bayar_manual():
    """Buat tagihan manual & upload bukti transfer."""
    p = _current_pendaftar()
    form = BuktiBayarForm()
    nominal = p.gelombang.biaya if p.gelombang else 200000

    if form.validate_on_submit():
        try:
            filename, _ = save_upload(form.file.data,
                                      current_app.config["UPLOAD_BUKTI"])
            bayar = Pembayaran.query.filter_by(
                pendaftar_id=p.id, jenis="PENDAFTARAN").first()
            if not bayar:
                bayar = Pembayaran(pendaftar_id=p.id, jenis="PENDAFTARAN")
                db.session.add(bayar)
            bayar.metode = "MANUAL"
            bayar.kode_bayar = bayar.kode_bayar or generate_kode_bayar()
            bayar.nominal = nominal
            bayar.bukti_filename = filename
            bayar.status = "Menunggu"
            p.status = "VERIFIKASI_BAYAR"
            db.session.commit()
            flash("Bukti pembayaran berhasil diupload. Menunggu verifikasi admin.",
                  "success")
        except Exception as e:
            db.session.rollback()
            flash(f"Gagal upload bukti: {e}", "danger")
    else:
        flash("Bukti transfer wajib diupload (JPG/PNG/PDF).", "danger")
    return redirect(url_for("pendaftar.pembayaran"))


@pendaftar_bp.route("/pembayaran/va", methods=["POST"])
@login_required
def bayar_va():
    """Simulasikan pembayaran Virtual Account (langsung Lunas)."""
    p = _current_pendaftar()
    nominal = p.gelombang.biaya if p.gelombang else 200000
    try:
        bayar = Pembayaran.query.filter_by(
            pendaftar_id=p.id, jenis="PENDAFTARAN").first()
        if not bayar:
            bayar = Pembayaran(pendaftar_id=p.id, jenis="PENDAFTARAN")
            db.session.add(bayar)
        bayar.metode = "VA"
        bayar.kode_bayar = bayar.kode_bayar or generate_virtual_account()
        bayar.nominal = nominal
        bayar.status = "Lunas"
        # VA auto lunas -> langsung menunggu verifikasi dokumen administrasi
        p.status = "MENUNGGU_VERIF"
        db.session.commit()
        flash("Pembayaran via Virtual Account berhasil (Lunas). "
              "Menunggu verifikasi dokumen.", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Gagal simulasi VA: {e}", "danger")
    return redirect(url_for("pendaftar.status"))


@pendaftar_bp.route("/status")
@login_required
def status():
    """Timeline status pendaftaran real-time."""
    p = _current_pendaftar()
    from app.models import STATUS_FLOW, STATUS_LABEL
    return render_template("pendaftar/status_pendaftaran.html",
                           p=p, flow=STATUS_FLOW, labels=STATUS_LABEL)


@pendaftar_bp.route("/pengumuman")
@login_required
def pengumuman():
    """Pengumuman kelulusan (lulus/gagal) + download surat."""
    p = _current_pendaftar()
    return render_template("pendaftar/pengumuman.html", p=p)


@pendaftar_bp.route("/surat-kelulusan")
@login_required
def surat_kelulusan():
    """Download Surat Kelulusan PDF (hanya jika lulus)."""
    p = _current_pendaftar()
    if not p.lulus:
        flash("Surat kelulusan hanya tersedia bagi yang dinyatakan lulus.",
              "warning")
        return redirect(url_for("pendaftar.pengumuman"))
    pdf_bytes = generate_surat_kelulusan(p)
    return Response(pdf_bytes, mimetype="application/pdf",
                    headers={"Content-Disposition":
                             f"inline; filename=surat_kelulusan_{p.id}.pdf"})


@pendaftar_bp.route("/daftar-ulang", methods=["GET", "POST"])
@login_required
def daftar_ulang():
    """Konfirmasi daftar ulang + upload bukti bayar UKT."""
    p = _current_pendaftar()
    form = BuktiBayarForm()
    if not p.lulus or p.status not in ("DAFTAR_ULANG", "KONFIRMASI_UKT"):
        flash("Daftar ulang hanya untuk peserta yang lulus seleksi.", "warning")
        return redirect(url_for("pendaftar.dashboard"))

    ukt = Pembayaran.query.filter_by(pendaftar_id=p.id, jenis="UKT").first()
    nominal_ukt = p.prodi_diterima.biaya_kuliah if p.prodi_diterima else 0

    if form.validate_on_submit():
        try:
            filename, _ = save_upload(form.file.data,
                                      current_app.config["UPLOAD_BUKTI"])
            if not ukt:
                ukt = Pembayaran(pendaftar_id=p.id, jenis="UKT")
                db.session.add(ukt)
            ukt.metode = "MANUAL"
            ukt.kode_bayar = ukt.kode_bayar or generate_kode_bayar()
            ukt.nominal = nominal_ukt
            ukt.bukti_filename = filename
            ukt.status = "Menunggu"
            p.konfirmasi_daftar_ulang = True
            p.status = "KONFIRMASI_UKT"
            db.session.commit()
            flash("Konfirmasi daftar ulang & bukti UKT terkirim. "
                  "Menunggu verifikasi admin.", "success")
            return redirect(url_for("pendaftar.dashboard"))
        except Exception as e:
            db.session.rollback()
            flash(f"Gagal memproses daftar ulang: {e}", "danger")

    return render_template("pendaftar/daftar_ulang.html",
                           p=p, form=form, ukt=ukt, nominal_ukt=nominal_ukt)


@pendaftar_bp.route("/ktm")
@login_required
def cetak_ktm():
    """Preview KTM di web (jika NIM sudah ada)."""
    p = _current_pendaftar()
    if not p.nim:
        flash("KTM belum tersedia. NIM belum diterbitkan.", "warning")
        return redirect(url_for("pendaftar.dashboard"))
    return render_template("pendaftar/cetak_ktm.html", p=p)


@pendaftar_bp.route("/ktm/pdf")
@login_required
def ktm_pdf():
    """Download KTM dalam format PDF."""
    p = _current_pendaftar()
    if not p.nim:
        flash("NIM belum diterbitkan.", "warning")
        return redirect(url_for("pendaftar.dashboard"))
    pdf_bytes = generate_ktm_pdf(p)
    return Response(pdf_bytes, mimetype="application/pdf",
                    headers={"Content-Disposition":
                             f"inline; filename=KTM_{p.nim}.pdf"})
