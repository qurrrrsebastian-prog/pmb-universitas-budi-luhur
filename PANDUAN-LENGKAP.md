# 📘 PANDUAN LENGKAP
# Sistem Pendaftaran Online Universitas Budi Luhur (PMB-UBL)

> Proyek UAS Pemrograman Web Python (Flask).
> Dokumen ini menjelaskan **cara menjalankan**, **akun demo**, **isi setiap halaman**,
> dan **alur kerja sistem** dari awal sampai mahasiswa mendapat KTM.

---

## 📑 DAFTAR ISI
1. [Cara Menjalankan Aplikasi](#1-cara-menjalankan-aplikasi)
2. [Akun Demo (Email & Password)](#2-akun-demo-email--password)
3. [Penjelasan Isi Website per Halaman](#3-penjelasan-isi-website-per-halaman)
4. [Alur Lengkap Pendaftaran (Step-by-Step)](#4-alur-lengkap-pendaftaran-step-by-step)
5. [Penjelasan Fitur Penting](#5-penjelasan-fitur-penting)
6. [Teknologi yang Dipakai](#6-teknologi-yang-dipakai)
7. [Struktur Folder](#7-struktur-folder)
8. [Pertanyaan Umum (Troubleshooting)](#8-pertanyaan-umum-troubleshooting)

---

## 1. CARA MENJALANKAN APLIKASI

Buka **Windows PowerShell**, lalu jalankan perintah berikut **satu per satu**
(jangan pakai `&&`, PowerShell 5.1 tidak mendukungnya):

```powershell
cd "C:\Users\Avatar Putra\Downloads\Pendaftaran UBL"
venv\Scripts\activate
python run.py
```

Jika venv belum dibuat / dependensi belum terpasang (instalasi pertama kali):

```powershell
cd "C:\Users\Avatar Putra\Downloads\Pendaftaran UBL"
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python seed.py        # WAJIB sekali di awal: mengisi data prodi, gelombang, akun
python run.py
```

Setelah muncul tulisan `Running on http://127.0.0.1:5000`, buka **browser** dan ketik:

```
http://127.0.0.1:5000
```

> ⚠️ Tulisan merah `WARNING: This is a development server...` itu **NORMAL**, bukan error.
> Itu pesan bawaan Flask yang artinya server ini untuk belajar/development, bukan produksi.

**Menghentikan server:** klik di jendela PowerShell, tekan `Ctrl + C`.
**Biarkan PowerShell tetap terbuka** selama website dipakai — kalau ditutup, server mati.

---

## 2. AKUN DEMO (EMAIL & PASSWORD)

Semua akun di bawah sudah otomatis dibuat oleh `seed.py`. Password sudah di-hash aman
menggunakan Werkzeug (tidak disimpan sebagai teks biasa).

| No | Peran | Email | Password | Keterangan |
|----|-------|-------|----------|------------|
| 1 | **Super Admin** | `superadmin@ubl.ac.id` | `superadmin123` | Hak penuh + bisa Generate NIM, semua menu admin |
| 2 | **Admin PMB** | `adminpmb@ubl.ac.id` | `adminpmb123` | Verifikasi dokumen, verifikasi pembayaran, input nilai, seleksi |
| 3 | **Calon Mahasiswa (LULUS + KTM)** | `testlulus@email.com` | `test123` | Akun lengkap: sudah lulus, sudah punya NIM `252501150701`, bisa lihat & cetak KTM |
| 4 | **Calon Mahasiswa (BARU)** | `testbaru@email.com` | `test123` | Akun baru registrasi, status awal, untuk simulasi mendaftar dari nol |

> 🔑 **Login Calon Mahasiswa** lewat halaman: `http://127.0.0.1:5000/login`
> 🔑 **Login Admin** lewat halaman: `http://127.0.0.1:5000/admin/login`
> (Atau klik link "Login sebagai Admin" di bawah form login calon.)

### Detail Akun Demo "testlulus" (Budi Santoso)
- Nama: Budi Santoso | NIK: 3175091507050001 | Lahir: 15 Juli 2005
- Prodi diterima: **Sistem Informasi (FTI, S1)**
- NIM: **252501150701** → (25 = thn 2025) (01 = kode SI) (15 = tgl lahir) (07 = bln lahir) (01 = urutan)
- Angkatan 2025 – lulus 2029 (S1 = 4 tahun)

### Detail Akun Demo "testbaru" (Ani Wulandari)
- Nama: Ani Wulandari | NIK: 3175092203040002 | Lahir: 22 Maret 2004
- Status: **REGISTRASI** (baru daftar, biodata belum diisi) → cocok untuk demo alur dari awal.

---

## 3. PENJELASAN ISI WEBSITE PER HALAMAN

### 🔓 Halaman Publik (sebelum login)
| Halaman | URL | Isi |
|---------|-----|-----|
| Login Calon | `/login` | Form login email + password untuk calon mahasiswa |
| Registrasi | `/register` | Form daftar akun baru (email, no HP, password) |
| Login Admin | `/admin/login` | Form login khusus admin/super admin |
| Lupa Password | `/lupa-password` | Simulasi reset password (token tampil via notifikasi, tanpa email asli) |

### 👨‍🎓 Halaman Calon Mahasiswa (setelah login)
| Halaman | URL | Isi & Fungsi |
|---------|-----|--------------|
| **Dashboard** | `/dashboard` | Sapaan, nomor pendaftaran, **progress bar** persentase, kartu aksi tiap tahap, catatan admin (bila ada) |
| **Biodata** | `/biodata` | Form lengkap: data diri, alamat, orang tua, asal sekolah, pilihan prodi 1 & 2, jalur masuk. Bisa **Simpan Draft** atau **Submit Final** (mengunci data) |
| **Upload Dokumen** | `/dokumen` | Upload 5 dokumen wajib (KTP, KK, Ijazah, Transkrip, Pas Foto) + Sertifikat (opsional). Ada **preview gambar** & validasi 2 MB |
| **Pembayaran** | `/pembayaran` | 2 metode: **Transfer Manual** (upload bukti) atau **Virtual Account** (klik "Simulasikan", langsung lunas) |
| **Status Pendaftaran** | `/status` | **Timeline** visual semua tahapan + progress bar real-time |
| **Pengumuman** | `/pengumuman` | Hasil seleksi: LULUS (prodi diterima + tombol download Surat Kelulusan) atau TIDAK LULUS (alasan) |
| **Daftar Ulang** | `/daftar-ulang` | Konfirmasi diterima + rincian biaya UKT + upload bukti bayar UKT |
| **Cetak KTM** | `/ktm` | Preview Kartu Tanda Mahasiswa (foto, NIM, prodi, QR Code) + tombol download PDF |

### 🛠️ Halaman Admin / Super Admin (setelah login admin)
| Halaman | URL | Isi & Fungsi |
|---------|-----|--------------|
| **Dashboard Admin** | `/admin/dashboard` | Widget statistik (total pendaftar, hari ini, lunas, menunggu) + **grafik Chart.js** (bar per gelombang, pie lulus per prodi) |
| **Data Pendaftar** | `/admin/pendaftar` | Tabel semua pendaftar dengan **pencarian, filter status/prodi, sort, pagination** (10/halaman) |
| **Verifikasi Dokumen** | `/admin/verifikasi-dokumen` | Daftar pendaftar → detail: cek tiap dokumen (Terverifikasi/Ditolak), tombol **Approve** atau **Tolak** (wajib isi catatan) |
| **Verifikasi Pembayaran** | `/admin/verifikasi-pembayaran` | Daftar pembayaran menunggu → lihat bukti → Terima (Lunas) / Tolak |
| **Input Nilai** | `/admin/input-nilai` | Input Nilai Tes & Wawancara per pendaftar (sistem otomatis hitung total) |
| **Pengumuman Kelulusan** | `/admin/pengumuman-kelulusan` | Tombol **Proses Seleksi Otomatis** + tabel daftar Lulus & Tidak Lulus |
| **Generate NIM** ⭐ | `/admin/generate-nim` | (Super Admin) Generate NIM **per orang** atau **batch** sekaligus |
| **Laporan** | `/admin/laporan` | Rekap per prodi (kuota, peminat, diterima) + tombol **Export CSV** |

> ⭐ Menu **Generate NIM** hanya muncul untuk **Super Admin**, tidak untuk Admin PMB biasa.

---

## 4. ALUR LENGKAP PENDAFTARAN (STEP-BY-STEP)

State machine status: **REGISTRASI → ISI_BIODATA → UPLOAD_DOKUMEN → MENUNGGU_PEMBAYARAN
→ VERIFIKASI_BAYAR → MENUNGGU_VERIF → VERIFIKASI_ADM → MENUNGGU_SELEKSI → SELEKSI_NILAI
→ DAFTAR_ULANG → KONFIRMASI_UKT → GENERATE_NIM → CETAK_KTM**

### 🎬 Demo Alur dari Nol (pakai akun `testbaru@email.com`)

**Sebagai Calon Mahasiswa:**
1. Login `testbaru@email.com` / `test123`.
2. Buka **Biodata** → isi semua kolom → pilih Prodi 1 & 2 → klik **Submit Final**.
3. Buka **Upload Dokumen** → upload 5 file wajib (boleh gambar/PDF apa saja < 2 MB) → klik **Lanjut ke Pembayaran**.
4. Buka **Pembayaran** → pilih **Simulasikan Pembayaran VA** (langsung lunas) ATAU upload bukti transfer manual.

**Sebagai Admin (login `adminpmb@ubl.ac.id`):**
5. *(Jika manual)* **Verifikasi Pembayaran** → Terima.
6. **Verifikasi Dokumen** → buka detail calon → **Approve ke Seleksi**.
   (Atau **Tolak** + tulis catatan → calon diminta perbaiki.)
7. **Input Nilai** → isi Nilai Tes & Nilai Wawancara → Simpan.
8. **Pengumuman Kelulusan** → klik **Proses Seleksi Otomatis**.

**Kembali sebagai Calon:**
9. Buka **Pengumuman** → jika LULUS, download Surat Kelulusan → klik **Daftar Ulang**.
10. **Daftar Ulang** → upload bukti bayar UKT → Konfirmasi.

**Sebagai Super Admin (login `superadmin@ubl.ac.id`):**
11. **Verifikasi Pembayaran** → terima pembayaran UKT.
12. **Generate NIM** → klik Generate (per orang) atau Generate Batch.

**Kembali sebagai Calon:**
13. Buka **Cetak KTM** → lihat KTM → download PDF. 🎉 Selesai!

> 💡 Mau lihat hasil akhir tanpa proses panjang? Login `testlulus@email.com` —
> akun ini sudah sampai tahap akhir (punya NIM & KTM).

---

## 5. PENJELASAN FITUR PENTING

### 🔢 Logika Generate NIM
Format: `[Tahun2digit][KodeProdi2digit][TglLahir][BlnLahir][Urut2digit]`
Contoh: masuk 2025, Sistem Informasi (01), lahir 15 Juli 2005, urutan 1 → **252501150701**
- Nomor urut otomatis bertambah jika ada yang lahir di tanggal & prodi & angkatan sama.
- Sistem cek duplikat sebelum menyimpan.

### 🎯 Logika Seleksi Otomatis
- **Total Nilai = (Nilai Tes × 0.6) + (Nilai Wawancara × 0.4)**
- **Passing grade = 60.** Di bawah itu otomatis TIDAK LULUS.
- Pelamar diurutkan dari nilai tertinggi (ranking) per prodi.
- Diterima sesuai **kuota prodi**. Jika kuota Prodi 1 penuh tapi nilai cukup & Prodi 2 masih ada kuota → **otomatis dialihkan ke Prodi 2**.

### 💳 Pembayaran Ganda
- **Manual:** dapat kode `BAYAR-2025-XXXXX`, transfer, upload bukti, admin verifikasi.
- **Virtual Account:** dapat nomor `8888-2025-XXXXX`, klik simulasi → langsung Lunas (tanpa payment gateway asli).

### 🖼️ Keamanan File Upload
- Hanya menerima **JPG, PNG, PDF**, maksimal **2 MB**.
- Nama file diacak dengan **UUID** saat disimpan (mencegah bentrok & nama berbahaya).

### 🪪 KTM (Kartu Tanda Mahasiswa)
- Tampilan landscape tema kampus (navy + emas), berisi foto, NIM, prodi, fakultas, angkatan, masa studi, **QR Code** berisi NIM, dan logo UBL.
- Output: preview di web + **PDF siap cetak** (2 KTM per halaman A4).

---

## 6. TEKNOLOGI YANG DIPAKAI
- **Backend:** Python + Flask (application factory + Blueprint)
- **Database:** SQLite via **Flask-SQLAlchemy ORM** (tanpa raw SQL)
- **Form & Validasi:** Flask-WTF + WTForms (+ proteksi CSRF aktif)
- **Keamanan Password:** Werkzeug `generate_password_hash` / `check_password_hash`
- **Frontend:** Bootstrap 5, Bootstrap Icons, Custom CSS, Vanilla JavaScript
- **Library tambahan:** Chart.js (grafik), SweetAlert2 (konfirmasi), fpdf2 (PDF), qrcode + Pillow (QR Code KTM)

---

## 7. STRUKTUR FOLDER
```
Pendaftaran UBL/
├── app/
│   ├── __init__.py          # Application factory + error handler
│   ├── models.py            # Model database (User, Prodi, Gelombang, Pendaftar, Dokumen, Pembayaran)
│   ├── forms.py             # Semua form WTForms
│   ├── config.py            # Konfigurasi (secret key, path upload, dll)
│   ├── routes/              # auth.py, pendaftar.py, admin.py
│   ├── utils/               # helpers.py (NIM, seleksi, dll) + pdf_generator.py
│   ├── static/              # css/, js/, uploads/, logo-budi-luhur.png
│   └── templates/           # base.html, partials/, auth/, pendaftar/, admin/
├── run.py                   # Menjalankan aplikasi
├── seed.py                  # Mengisi data awal (jalankan sekali)
├── requirements.txt         # Daftar dependensi
├── README.md                # Ringkasan singkat
├── PANDUAN-LENGKAP.md        # Dokumen ini
└── pmb_ubl.db               # Database SQLite (dibuat otomatis)
```

---

## 8. PERTANYAAN UMUM (TROUBLESHOOTING)

**Q: Muncul tulisan merah "WARNING: development server". Error?**
A: Bukan. Itu pesan normal Flask. Aplikasi tetap jalan normal.

**Q: Browser tampil "This site can't be reached" / kosong.**
A: Pastikan jendela PowerShell yang menjalankan `python run.py` masih terbuka, dan URL-nya `http://127.0.0.1:5000` (bukan https).

**Q: Login gagal padahal password benar.**
A: Pastikan sudah pernah menjalankan `python seed.py`. Tanpa itu, akun demo belum ada.

**Q: Mau reset data ke kondisi awal?**
A: Jalankan lagi `python seed.py`. (Perhatian: ini menghapus SEMUA data lama dan membuat ulang akun demo.)

**Q: Port 5000 sudah dipakai.**
A: Hentikan server lama dulu (Ctrl+C), atau ubah port di `run.py` (`port=5000` → `port=5001`).

**Q: 'venv' tidak dikenali / tidak bisa activate.**
A: Jika muncul error execution policy, jalankan sekali:
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` lalu coba `venv\Scripts\activate` lagi.

---

*Universitas Budi Luhur — Cerdas Berbudi Luhur* 🎓
