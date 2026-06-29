# PMB Universitas Budi Luhur (PMB-UBL)

Sistem Pendaftaran Mahasiswa Baru Online berbasis **Flask + SQLAlchemy + Bootstrap 5**.
Proyek UAS Pemrograman Web Python.

## Fitur Utama
- Autentikasi multi-role: Calon Mahasiswa, Admin PMB, Super Admin (password di-hash).
- Alur status pendaftaran (state machine) dengan progress bar & timeline.
- Biodata (draft & submit final), upload dokumen (UUID, validasi 2MB/JPG/PNG/PDF).
- Pembayaran ganda: Transfer Manual (upload bukti) & Virtual Account (simulasi).
- Verifikasi admin 2 tahap (dokumen & pembayaran) + catatan penolakan.
- Seleksi otomatis: total = tes×0.6 + wawancara×0.4, passing grade 60,
  ranking per prodi, pengalihan otomatis ke Prodi 2 jika kuota Prodi 1 penuh.
- Generate NIM (per orang / batch) format `[Thn][Prodi][Tgl][Bln][Urut]`.
- Surat Kelulusan PDF & KTM (preview web + PDF landscape 2/halaman, QR code).
- Dashboard admin (Chart.js), data pendaftar (search/filter/sort/pagination), export CSV.

## Cara Menjalankan (Windows PowerShell)

```powershell
cd "C:\Users\Avatar Putra\Downloads\Pendaftaran UBL"
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python seed.py        # Jalankan SEKALI untuk mengisi data awal
python run.py         # Jalankan aplikasi
```

Buka browser: **http://127.0.0.1:5000**

> Catatan: jangan gunakan `&&` di PowerShell 5.1. Jalankan perintah satu per satu
> atau pisahkan dengan `;`.

## Akun Dummy (dari seed.py)

| Role          | Email                  | Password       | Keterangan                       |
|---------------|------------------------|----------------|----------------------------------|
| Super Admin   | superadmin@ubl.ac.id   | superadmin123  | Semua hak + generate NIM         |
| Admin PMB     | adminpmb@ubl.ac.id     | adminpmb123    | Verifikasi & input nilai         |
| Calon (KTM)   | testlulus@email.com    | test123        | Sudah lulus & punya NIM (KTM)    |
| Calon (Baru)  | testbaru@email.com     | test123        | Baru registrasi, belum biodata   |

## Struktur
- `run.py` — entry point.
- `seed.py` — seed data master & akun dummy.
- `app/` — package aplikasi (models, forms, config, routes, utils, templates, static).
- `pmb_ubl.db` — database SQLite (dibuat otomatis).

## Alur Demo Cepat
1. Login `testbaru@email.com` → isi biodata → submit final → upload 5 dokumen →
   lanjut → bayar (VA simulasi / manual).
2. Login admin `adminpmb` → verifikasi pembayaran → verifikasi dokumen → approve →
   input nilai → (super admin) tidak perlu, lalu **Pengumuman Kelulusan** → proses seleksi.
3. Calon yang lulus → daftar ulang + upload bukti UKT → admin verifikasi UKT →
   Super Admin **Generate NIM** → calon lihat & download KTM.
