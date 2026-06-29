"""
Form WTForms PMB-UBL.
Semua form memakai Flask-WTF dengan validators lengkap.
"""
from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import (StringField, PasswordField, SelectField, TextAreaField,
                     DateField, FloatField, SubmitField, HiddenField)
from wtforms.validators import (DataRequired, Email, Length, EqualTo,
                                NumberRange, Regexp, Optional)


class RegisterForm(FlaskForm):
    """Form registrasi akun calon mahasiswa."""
    email = StringField("Email", validators=[
        DataRequired(message="Email wajib diisi."),
        Email(message="Format email tidak valid.")])
    no_hp = StringField("No. HP", validators=[
        DataRequired(message="No. HP wajib diisi."),
        Length(min=10, max=15, message="No. HP minimal 10 digit."),
        Regexp(r"^\d+$", message="No. HP hanya boleh angka.")])
    password = PasswordField("Password", validators=[
        DataRequired(message="Password wajib diisi."),
        Length(min=6, message="Password minimal 6 karakter.")])
    confirm = PasswordField("Konfirmasi Password", validators=[
        DataRequired(message="Konfirmasi password wajib diisi."),
        EqualTo("password", message="Konfirmasi password tidak cocok.")])
    submit = SubmitField("Daftar")


class LoginForm(FlaskForm):
    """Form login (calon mahasiswa & admin)."""
    email = StringField("Email", validators=[
        DataRequired(message="Email wajib diisi."),
        Email(message="Format email tidak valid.")])
    password = PasswordField("Password", validators=[
        DataRequired(message="Password wajib diisi.")])
    submit = SubmitField("Masuk")


class BiodataForm(FlaskForm):
    """Form biodata lengkap calon mahasiswa."""
    nama_lengkap = StringField("Nama Lengkap", validators=[
        DataRequired(message="Nama lengkap wajib diisi."),
        Length(max=120)])
    nik = StringField("NIK", validators=[
        DataRequired(message="NIK wajib diisi."),
        Regexp(r"^\d{16}$", message="NIK harus 16 digit angka.")])
    tempat_lahir = StringField("Tempat Lahir", validators=[
        DataRequired(message="Tempat lahir wajib diisi.")])
    tanggal_lahir = DateField("Tanggal Lahir", validators=[
        DataRequired(message="Tanggal lahir wajib diisi.")])
    jenis_kelamin = SelectField("Jenis Kelamin", choices=[
        ("", "-- Pilih --"), ("Laki-laki", "Laki-laki"),
        ("Perempuan", "Perempuan")],
        validators=[DataRequired(message="Jenis kelamin wajib dipilih.")])
    agama = SelectField("Agama", choices=[
        ("", "-- Pilih --"), ("Islam", "Islam"), ("Kristen", "Kristen"),
        ("Katolik", "Katolik"), ("Hindu", "Hindu"), ("Buddha", "Buddha"),
        ("Konghucu", "Konghucu")],
        validators=[DataRequired(message="Agama wajib dipilih.")])
    no_hp = StringField("No. HP", validators=[
        DataRequired(), Length(min=10, max=15, message="No. HP minimal 10 digit."),
        Regexp(r"^\d+$", message="No. HP hanya boleh angka.")])

    # Alamat
    alamat = StringField("Alamat (Jalan)", validators=[DataRequired()])
    rt = StringField("RT", validators=[DataRequired()])
    rw = StringField("RW", validators=[DataRequired()])
    kelurahan = StringField("Kelurahan", validators=[DataRequired()])
    kecamatan = StringField("Kecamatan", validators=[DataRequired()])
    kabupaten = StringField("Kabupaten/Kota", validators=[DataRequired()])
    provinsi = StringField("Provinsi", validators=[DataRequired()])
    kode_pos = StringField("Kode Pos", validators=[
        DataRequired(), Regexp(r"^\d{5}$", message="Kode pos harus 5 digit.")])

    # Orang tua
    nama_ayah = StringField("Nama Ayah", validators=[DataRequired()])
    nama_ibu = StringField("Nama Ibu", validators=[DataRequired()])
    pekerjaan_ortu = StringField("Pekerjaan Orang Tua", validators=[DataRequired()])
    penghasilan_ortu = SelectField("Penghasilan Orang Tua", choices=[
        ("", "-- Pilih --"),
        ("< Rp 2 juta", "< Rp 2 juta"),
        ("Rp 2-5 juta", "Rp 2-5 juta"),
        ("Rp 5-10 juta", "Rp 5-10 juta"),
        ("> Rp 10 juta", "> Rp 10 juta")],
        validators=[DataRequired(message="Penghasilan wajib dipilih.")])

    # Sekolah asal
    asal_sekolah = StringField("Asal Sekolah", validators=[DataRequired()])
    tahun_lulus = StringField("Tahun Lulus", validators=[
        DataRequired(), Regexp(r"^\d{4}$", message="Tahun lulus harus 4 digit.")])
    jurusan_sekolah = StringField("Jurusan Sekolah", validators=[DataRequired()])
    nilai_rapor = FloatField("Nilai Rapor Rata-rata", validators=[
        DataRequired(message="Nilai rapor wajib diisi."),
        NumberRange(min=0, max=100, message="Nilai rapor antara 0-100.")])

    # Pilihan prodi & jalur (choices diisi di route)
    prodi_1 = SelectField("Prodi Pilihan 1", coerce=int, validators=[
        DataRequired(message="Prodi pilihan 1 wajib dipilih.")])
    prodi_2 = SelectField("Prodi Pilihan 2", coerce=int, validators=[
        DataRequired(message="Prodi pilihan 2 wajib dipilih.")])
    jalur_masuk = SelectField("Jalur Masuk", choices=[
        ("", "-- Pilih --"), ("Reguler", "Reguler"),
        ("Prestasi", "Prestasi"), ("Beasiswa", "Beasiswa")],
        validators=[DataRequired(message="Jalur masuk wajib dipilih.")])

    simpan_draft = SubmitField("Simpan Sementara")
    submit_final = SubmitField("Submit Final")


class UploadDokumenForm(FlaskForm):
    """Form upload satu dokumen."""
    jenis = SelectField("Jenis Dokumen", choices=[
        ("KTP", "KTP"), ("KK", "Kartu Keluarga"), ("Ijazah", "Ijazah/SKL"),
        ("Transkrip", "Transkrip Nilai"), ("Pas Foto", "Pas Foto 3x4"),
        ("Sertifikat", "Sertifikat Prestasi (opsional)")],
        validators=[DataRequired()])
    file = FileField("File Dokumen", validators=[
        DataRequired(message="File wajib dipilih."),
        FileAllowed(["jpg", "jpeg", "png", "pdf"],
                    "Hanya file JPG, PNG, atau PDF yang diperbolehkan.")])
    submit = SubmitField("Upload")


class BuktiBayarForm(FlaskForm):
    """Form upload bukti pembayaran manual / UKT."""
    file = FileField("Bukti Transfer", validators=[
        DataRequired(message="Bukti transfer wajib diupload."),
        FileAllowed(["jpg", "jpeg", "png", "pdf"],
                    "Hanya file JPG, PNG, atau PDF yang diperbolehkan.")])
    submit = SubmitField("Upload Bukti")


class NilaiForm(FlaskForm):
    """Form input nilai seleksi oleh admin."""
    nilai_tes = FloatField("Nilai Tes", validators=[
        DataRequired(message="Nilai tes wajib diisi."),
        NumberRange(min=0, max=100, message="Nilai antara 0-100.")])
    nilai_wawancara = FloatField("Nilai Wawancara", validators=[
        DataRequired(message="Nilai wawancara wajib diisi."),
        NumberRange(min=0, max=100, message="Nilai antara 0-100.")])
    submit = SubmitField("Simpan Nilai")


class CatatanForm(FlaskForm):
    """Form catatan verifikasi (terima/tolak) oleh admin."""
    catatan = TextAreaField("Catatan", validators=[Optional(), Length(max=255)])
    target_id = HiddenField()
    submit = SubmitField("Simpan")
