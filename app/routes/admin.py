"""
Route admin & super admin PMB-UBL:
dashboard statistik, data pendaftar (search/filter/sort/pagination),
verifikasi dokumen, verifikasi pembayaran, input nilai, seleksi,
pengumuman kelulusan, generate NIM (per orang & batch), laporan & export CSV.
"""
import io
import csv
from datetime import date
from flask import (Blueprint, render_template, redirect, url_for, flash,
                   session, request, Response)
from sqlalchemy import func
from app import db
from app.models import (User, Pendaftar, Dokumen, Pembayaran, Prodi,
                        Gelombang, STATUS_LABEL)
from app.forms import NilaiForm
from app.utils.helpers import (admin_required, super_admin_required,
                               generate_nim, proses_seleksi)

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/dashboard")
@admin_required
def dashboard():
    """Dashboard admin: widget statistik + data untuk Chart.js."""
    total_pendaftar = Pendaftar.query.count()
    hari_ini = Pendaftar.query.filter(
        func.date(Pendaftar.created_at) == date.today()).count()
    total_lunas = Pembayaran.query.filter_by(
        jenis="PENDAFTARAN", status="Lunas").count()
    total_menunggu = Pendaftar.query.filter(
        Pendaftar.status.in_(["VERIFIKASI_BAYAR", "MENUNGGU_VERIF"])).count()
    total_lulus = Pendaftar.query.filter_by(lulus=True).count()

    # Data chart: pendaftar per gelombang (bar)
    gelombang_data = []
    for g in Gelombang.query.all():
        jml = Pendaftar.query.filter_by(gelombang_id=g.id).count()
        gelombang_data.append({"nama": g.nama, "jumlah": jml})

    # Data chart: lulus per prodi (pie)
    prodi_data = []
    for pr in Prodi.query.all():
        jml = Pendaftar.query.filter_by(prodi_diterima_id=pr.id,
                                        lulus=True).count()
        if jml > 0:
            prodi_data.append({"nama": pr.nama, "jumlah": jml})

    return render_template("admin/dashboard.html",
                           total_pendaftar=total_pendaftar, hari_ini=hari_ini,
                           total_lunas=total_lunas, total_menunggu=total_menunggu,
                           total_lulus=total_lulus, gelombang_data=gelombang_data,
                           prodi_data=prodi_data)


@admin_bp.route("/pendaftar")
@admin_required
def data_pendaftar():
    """Tabel pendaftar: search, filter status/prodi, sort, pagination."""
    q = request.args.get("q", "").strip()
    f_status = request.args.get("status", "")
    f_prodi = request.args.get("prodi", "", type=str)
    sort = request.args.get("sort", "created_at")
    page = request.args.get("page", 1, type=int)

    query = Pendaftar.query
    if q:
        query = query.filter(
            db.or_(Pendaftar.nama_lengkap.ilike(f"%{q}%"),
                   Pendaftar.no_pendaftaran.ilike(f"%{q}%")))
    if f_status:
        query = query.filter_by(status=f_status)
    if f_prodi:
        query = query.filter_by(prodi_1_id=int(f_prodi))

    # Sorting
    if sort == "nama":
        query = query.order_by(Pendaftar.nama_lengkap.asc())
    elif sort == "nilai":
        query = query.order_by(Pendaftar.nilai_total.desc())
    else:
        query = query.order_by(Pendaftar.created_at.desc())

    pagination = query.paginate(page=page, per_page=10, error_out=False)
    prodi_list = Prodi.query.all()

    return render_template("admin/data_pendaftar.html",
                           pagination=pagination, prodi_list=prodi_list,
                           status_label=STATUS_LABEL, q=q, f_status=f_status,
                           f_prodi=f_prodi, sort=sort)


@admin_bp.route("/verifikasi-dokumen")
@admin_required
def verifikasi_dokumen():
    """Daftar pendaftar yang dokumennya perlu diverifikasi."""
    pendaftar = Pendaftar.query.filter(
        Pendaftar.status.in_(["MENUNGGU_VERIF", "VERIFIKASI_BAYAR"])).all()
    return render_template("admin/verifikasi_dokumen.html", pendaftar=pendaftar)


@admin_bp.route("/verifikasi-dokumen/<int:pid>", methods=["GET", "POST"])
@admin_required
def detail_verifikasi(pid):
    """Detail verifikasi dokumen satu pendaftar (terima/tolak per dokumen)."""
    p = Pendaftar.query.get_or_404(pid)
    if request.method == "POST":
        aksi = request.form.get("aksi")
        try:
            if aksi == "verif_dokumen":
                # Update status tiap dokumen
                for d in p.dokumen:
                    st = request.form.get(f"dok_{d.id}")
                    if st:
                        d.status = st
                        d.catatan = request.form.get(f"cat_{d.id}", "")
                db.session.commit()
                flash("Status dokumen diperbarui.", "success")
            elif aksi == "approve":
                # Approve administrasi -> menunggu seleksi
                p.status = "MENUNGGU_SELEKSI"
                p.catatan_admin = None
                db.session.commit()
                flash(f"Pendaftar {p.nama_lengkap} diloloskan ke tahap seleksi.",
                      "success")
                return redirect(url_for("admin.verifikasi_dokumen"))
            elif aksi == "reject":
                catatan = request.form.get("catatan_tolak", "").strip()
                if not catatan:
                    flash("Catatan penolakan wajib diisi.", "danger")
                    return redirect(url_for("admin.detail_verifikasi", pid=pid))
                p.catatan_admin = catatan
                p.status = "UPLOAD_DOKUMEN"  # kembalikan agar bisa perbaiki
                db.session.commit()
                flash("Pendaftar ditolak dengan catatan. Diminta perbaikan.",
                      "warning")
                return redirect(url_for("admin.verifikasi_dokumen"))
        except Exception as e:
            db.session.rollback()
            flash(f"Terjadi kesalahan: {e}", "danger")
    return render_template("admin/verifikasi_dokumen.html", detail=p)


@admin_bp.route("/verifikasi-pembayaran")
@admin_required
def verifikasi_pembayaran():
    """Daftar pembayaran yang menunggu verifikasi (keuangan)."""
    bayar_list = Pembayaran.query.filter_by(status="Menunggu").all()
    return render_template("admin/verifikasi_pembayaran.html",
                           bayar_list=bayar_list)


@admin_bp.route("/verifikasi-pembayaran/<int:bid>/<aksi>", methods=["POST"])
@admin_required
def proses_pembayaran(bid, aksi):
    """Terima/tolak satu pembayaran."""
    bayar = Pembayaran.query.get_or_404(bid)
    p = bayar.pendaftar
    try:
        if aksi == "terima":
            bayar.status = "Lunas"
            if bayar.jenis == "PENDAFTARAN" and p.status == "VERIFIKASI_BAYAR":
                p.status = "MENUNGGU_VERIF"
            elif bayar.jenis == "UKT":
                # UKT lunas -> siap generate NIM
                p.status = "GENERATE_NIM"
            db.session.commit()
            flash("Pembayaran diverifikasi LUNAS.", "success")
        elif aksi == "tolak":
            catatan = request.form.get("catatan", "Bukti tidak valid").strip()
            bayar.status = "Ditolak"
            bayar.catatan = catatan
            if bayar.jenis == "PENDAFTARAN":
                p.status = "MENUNGGU_PEMBAYARAN"
            db.session.commit()
            flash("Pembayaran ditolak.", "warning")
    except Exception as e:
        db.session.rollback()
        flash(f"Kesalahan: {e}", "danger")
    return redirect(url_for("admin.verifikasi_pembayaran"))


@admin_bp.route("/input-nilai", methods=["GET"])
@admin_required
def input_nilai():
    """Daftar pendaftar yang menunggu input nilai seleksi."""
    pendaftar = Pendaftar.query.filter(
        Pendaftar.status.in_(["MENUNGGU_SELEKSI", "SELEKSI_NILAI"])).all()
    return render_template("admin/input_nilai.html", pendaftar=pendaftar,
                           form=NilaiForm())


@admin_bp.route("/input-nilai/<int:pid>", methods=["POST"])
@admin_required
def simpan_nilai(pid):
    """Simpan nilai tes & wawancara untuk satu pendaftar."""
    p = Pendaftar.query.get_or_404(pid)
    form = NilaiForm()
    if form.validate_on_submit():
        try:
            p.nilai_tes = form.nilai_tes.data
            p.nilai_wawancara = form.nilai_wawancara.data
            p.nilai_total = round(p.nilai_tes * 0.6 + p.nilai_wawancara * 0.4, 2)
            p.status = "SELEKSI_NILAI"
            db.session.commit()
            flash(f"Nilai {p.nama_lengkap} tersimpan (Total: {p.nilai_total}).",
                  "success")
        except Exception as e:
            db.session.rollback()
            flash(f"Gagal simpan nilai: {e}", "danger")
    else:
        flash("Nilai tidak valid (harus 0-100).", "danger")
    return redirect(url_for("admin.input_nilai"))


@admin_bp.route("/pengumuman-kelulusan", methods=["GET", "POST"])
@admin_required
def pengumuman_kelulusan():
    """Proses seleksi otomatis (ranking + pengalihan prodi) & lihat hasil."""
    if request.method == "POST":
        try:
            jumlah = proses_seleksi()
            flash(f"Proses seleksi selesai. {jumlah} pendaftar diproses.",
                  "success")
        except Exception as e:
            db.session.rollback()
            flash(f"Gagal proses seleksi: {e}", "danger")
        return redirect(url_for("admin.pengumuman_kelulusan"))

    lulus = Pendaftar.query.filter_by(lulus=True).order_by(
        Pendaftar.nilai_total.desc()).all()
    gagal = Pendaftar.query.filter_by(lulus=False).all()
    menunggu = Pendaftar.query.filter_by(status="SELEKSI_NILAI").count()
    return render_template("admin/pengumuman_kelulusan.html",
                           lulus=lulus, gagal=gagal, menunggu=menunggu)


@admin_bp.route("/generate-nim", methods=["GET", "POST"])
@super_admin_required
def generate_nim_view():
    """Generate NIM per orang atau batch (khusus super admin)."""
    if request.method == "POST":
        mode = request.form.get("mode")
        try:
            if mode == "single":
                pid = int(request.form.get("pid"))
                p = Pendaftar.query.get_or_404(pid)
                _do_generate(p)
                db.session.commit()
                flash(f"NIM untuk {p.nama_lengkap} berhasil dibuat: {p.nim}",
                      "success")
            elif mode == "batch":
                # Semua yang status GENERATE_NIM & belum punya NIM
                kandidat = Pendaftar.query.filter_by(status="GENERATE_NIM").all()
                count = 0
                for p in kandidat:
                    if not p.nim:
                        _do_generate(p)
                        count += 1
                db.session.commit()
                flash(f"Batch generate NIM selesai. {count} NIM dibuat.", "success")
        except Exception as e:
            db.session.rollback()
            flash(f"Gagal generate NIM: {e}", "danger")
        return redirect(url_for("admin.generate_nim_view"))

    # Kandidat: sudah konfirmasi UKT / status GENERATE_NIM
    kandidat = Pendaftar.query.filter(
        Pendaftar.status.in_(["GENERATE_NIM", "KONFIRMASI_UKT"])).all()
    sudah = Pendaftar.query.filter(Pendaftar.nim.isnot(None)).all()
    return render_template("admin/generate_nim.html",
                           kandidat=kandidat, sudah=sudah)


def _do_generate(p):
    """Helper: generate NIM, cek duplikat, set status CETAK_KTM."""
    if p.nim:
        return  # sudah punya
    nim = generate_nim(p)
    if not nim:
        raise ValueError(f"Data {p.nama_lengkap} belum lengkap untuk NIM.")
    # Cek duplikat final
    if Pendaftar.query.filter_by(nim=nim).first():
        raise ValueError(f"NIM {nim} duplikat.")
    p.nim = nim
    if not p.tahun_masuk:
        from datetime import datetime
        p.tahun_masuk = datetime.now().year
    if p.prodi_diterima and not p.tahun_keluar:
        p.tahun_keluar = p.tahun_masuk + p.prodi_diterima.lama_studi
    p.status = "CETAK_KTM"


@admin_bp.route("/laporan")
@admin_required
def laporan():
    """Halaman laporan rekap pendaftaran."""
    total = Pendaftar.query.count()
    per_prodi = []
    for pr in Prodi.query.all():
        pendaftar = Pendaftar.query.filter(
            db.or_(Pendaftar.prodi_1_id == pr.id,
                   Pendaftar.prodi_2_id == pr.id)).count()
        diterima = Pendaftar.query.filter_by(
            prodi_diterima_id=pr.id, lulus=True).count()
        per_prodi.append({"prodi": pr, "pendaftar": pendaftar,
                          "diterima": diterima})
    return render_template("admin/laporan.html", total=total, per_prodi=per_prodi)


@admin_bp.route("/laporan/export")
@admin_required
def export_csv():
    """Export data pendaftar ke CSV."""
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["No Pendaftaran", "Nama", "NIK", "Prodi 1", "Prodi 2",
                     "Status", "Nilai Total", "Lulus", "Prodi Diterima", "NIM"])
    for p in Pendaftar.query.all():
        writer.writerow([
            p.no_pendaftaran, p.nama_lengkap, p.nik,
            p.prodi_1.nama if p.prodi_1 else "",
            p.prodi_2.nama if p.prodi_2 else "",
            STATUS_LABEL.get(p.status, p.status),
            p.nilai_total or "",
            "Lulus" if p.lulus else ("Gagal" if p.lulus is False else ""),
            p.prodi_diterima.nama if p.prodi_diterima else "",
            p.nim or "",
        ])
    output.seek(0)
    return Response(output.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition":
                             "attachment; filename=laporan_pendaftar.csv"})
