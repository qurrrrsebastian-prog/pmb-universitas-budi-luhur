"""
Script seed data master PMB-UBL.
Jalankan sekali: python seed.py

Mengisi: Program Studi (10), Gelombang (3), Admin (2), Calon Mahasiswa dummy (2).
Aman dijalankan ulang: data lama akan dibersihkan terlebih dahulu.
"""
from datetime import date
from app import create_app, db
from app.models import User, Prodi, Gelombang, Pendaftar, Dokumen, Pembayaran

app = create_app()


def seed():
    """Mengisi database dengan data master & akun dummy."""
    with app.app_context():
        # Bersihkan data lama agar idempotent
        db.drop_all()
        db.create_all()

        # ---------- 1. PROGRAM STUDI ----------
        prodi_data = [
            ("01", "Sistem Informasi", "FTI", "S1", 50, 8500000, 4),
            ("02", "Teknik Informatika", "FTI", "S1", 50, 8500000, 4),
            ("03", "Ilmu Komputer", "FTI", "S1", 40, 8000000, 4),
            ("04", "Manajemen", "FEB", "S1", 60, 7500000, 4),
            ("05", "Akuntansi", "FEB", "S1", 60, 7500000, 4),
            ("06", "Ilmu Komunikasi", "FIKOM", "S1", 50, 7000000, 4),
            ("07", "Hubungan Internasional", "FIKOM", "S1", 40, 7000000, 4),
            ("08", "Hukum", "FH", "S1", 50, 7000000, 4),
            ("09", "Kesehatan Masyarakat", "FKES", "S1", 40, 8000000, 4),
            ("10", "Keperawatan", "FKES", "D3", 30, 6500000, 3),
        ]
        prodi_map = {}
        for kode, nama, fak, jenjang, kuota, biaya, lama in prodi_data:
            pr = Prodi(kode=kode, nama=nama, fakultas=fak, jenjang=jenjang,
                       kuota=kuota, biaya_kuliah=biaya, lama_studi=lama)
            db.session.add(pr)
            prodi_map[kode] = pr
        db.session.flush()

        # ---------- 2. GELOMBANG ----------
        gelombang_data = [
            ("Gelombang 1 - Januari", date(2025, 1, 1), date(2025, 3, 31), 150000),
            ("Gelombang 2 - April", date(2025, 4, 1), date(2025, 6, 30), 200000),
            ("Gelombang 3 - Juli", date(2025, 7, 1), date(2025, 9, 30), 250000),
        ]
        gel_list = []
        for nama, buka, tutup, biaya in gelombang_data:
            g = Gelombang(nama=nama, tgl_buka=buka, tgl_tutup=tutup, biaya=biaya,
                          aktif=True, tahun_ajar="2025/2026")
            db.session.add(g)
            gel_list.append(g)
        db.session.flush()

        # ---------- 3. ADMIN ----------
        superadmin = User(username="superadmin", email="superadmin@ubl.ac.id",
                          role="super_admin")
        superadmin.set_password("superadmin123")
        adminpmb = User(username="adminpmb", email="adminpmb@ubl.ac.id",
                        role="admin")
        adminpmb.set_password("adminpmb123")
        db.session.add_all([superadmin, adminpmb])

        # ---------- 4. CALON MAHASISWA DUMMY ----------
        # Akun 1: Budi Santoso - status CETAK_KTM (lengkap + NIM)
        u1 = User(email="testlulus@email.com", no_hp="081234567890", role="calon")
        u1.set_password("test123")
        db.session.add(u1)
        db.session.flush()

        budi = Pendaftar(
            user_id=u1.id, no_pendaftaran="PMB-2025-10001",
            nama_lengkap="Budi Santoso", nik="3175091507050001",
            tempat_lahir="Jakarta", tanggal_lahir=date(2005, 7, 15),
            jenis_kelamin="Laki-laki", agama="Islam", no_hp="081234567890",
            email="testlulus@email.com",
            alamat="Jl. Mawar No. 10", rt="001", rw="002", kelurahan="Petukangan",
            kecamatan="Pesanggrahan", kabupaten="Jakarta Selatan",
            provinsi="DKI Jakarta", kode_pos="12260",
            nama_ayah="Santoso", nama_ibu="Sri Wahyuni",
            pekerjaan_ortu="Wiraswasta", penghasilan_ortu="Rp 5-10 juta",
            asal_sekolah="SMAN 1 Jakarta", tahun_lulus=2023,
            jurusan_sekolah="IPA", nilai_rapor=88.5,
            prodi_1_id=prodi_map["01"].id, prodi_2_id=prodi_map["02"].id,
            jalur_masuk="Reguler", gelombang_id=gel_list[1].id,
            biodata_final=True,
            nilai_tes=90, nilai_wawancara=85, nilai_total=88.0,
            lulus=True, prodi_diterima_id=prodi_map["01"].id,
            konfirmasi_daftar_ulang=True,
            nim="252501150701",  # 25-01-15-07-01
            tahun_masuk=2025, tahun_keluar=2029,
            status="CETAK_KTM",
        )
        db.session.add(budi)
        db.session.flush()

        # Dokumen lengkap untuk Budi (placeholder filename)
        for jenis in ["KTP", "KK", "Ijazah", "Transkrip", "Pas Foto"]:
            db.session.add(Dokumen(pendaftar_id=budi.id, jenis=jenis,
                                   filename="placeholder.png",
                                   nama_asli=f"{jenis}.png",
                                   status="Terverifikasi"))
        # Pembayaran lunas
        db.session.add(Pembayaran(pendaftar_id=budi.id, jenis="PENDAFTARAN",
                                  metode="VA", kode_bayar="8888-2025-10001",
                                  nominal=200000, status="Lunas"))
        db.session.add(Pembayaran(pendaftar_id=budi.id, jenis="UKT",
                                  metode="MANUAL", kode_bayar="BAYAR-2025-10001",
                                  nominal=8500000, status="Lunas"))

        # Akun 2: Ani Wulandari - status REGISTRASI (baru daftar)
        u2 = User(email="testbaru@email.com", no_hp="081298765432", role="calon")
        u2.set_password("test123")
        db.session.add(u2)
        db.session.flush()

        ani = Pendaftar(
            user_id=u2.id, no_pendaftaran="PMB-2025-10002",
            nama_lengkap="Ani Wulandari", nik="3175092203040002",
            tanggal_lahir=date(2004, 3, 22), email="testbaru@email.com",
            no_hp="081298765432", status="REGISTRASI",
        )
        db.session.add(ani)

        db.session.commit()
        print("=" * 55)
        print(" SEED DATA BERHASIL!")
        print("=" * 55)
        print(" Prodi: 10 | Gelombang: 3 | Admin: 2 | Calon: 2")
        print("-" * 55)
        print(" AKUN UNTUK TESTING:")
        print(" Super Admin : superadmin@ubl.ac.id / superadmin123")
        print(" Admin PMB   : adminpmb@ubl.ac.id  / adminpmb123")
        print(" Calon (KTM) : testlulus@email.com / test123")
        print(" Calon (Baru): testbaru@email.com  / test123")
        print("=" * 55)


if __name__ == "__main__":
    seed()
