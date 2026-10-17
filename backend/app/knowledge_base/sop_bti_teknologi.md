# Standar Operasional Prosedur (SOP) Biro Operasional Teknologi Informasi (BTI)
Universitas Mercu Buana Jakarta

## 1. Identitas Unit & Wilayah Kewenangan
Biro Operasional Teknologi Informasi (BTI) bertindak sebagai pengelola utama infrastruktur jaringan internet, server pangkalan data, sistem keamanan siber, platform komputasi digital universitas, serta perangkat pendukung teknologi perkuliahan di lingkungan Universitas Mercu Buana.

### Cakupan Wewenang Resmi:
1. **Akun & Identitas Digital Kampus**:
   - Aktivasi, reset kata sandi, dan pembukaan pemblokiran akun Single Sign-On (SSO), portal SIAKAD, dan email resmi mahasiswa (`@student.mercubuana.ac.id`).
2. **Konektivitas Internet & Jaringan Nirkabel (WiFi)**:
   - Pengelolaan stabilitas dan kecepatan *bandwidth* jaringan WiFi resmi `@UMB-Hotspot`, jaringan roaming internasional `Eduroam`, serta jaringan kabel LAN laboratorium.
3. **Infrastruktur Server & Portal Pembelajaran Digital**:
   - Penanganan server SIAKAD down (error 500/502/504 gateway timeout saat periode KRS), portal pembelajaran daring (*E-Learning Moodle / Postiga*), dan integrasi API sistem kampus.
4. **Perangkat Komputasi & LCD Proyektor Ruang Kelas**:
   - **Pemeliharaan, perbaikan darurat, dan instalasi LCD Proyektor kelas**, kabel proyektor (HDMI/VGA), switcher layar, serta komputer Thin Client dan PC laboratorium komputer.
5. **Keamanan Informasi & Hak Akses**:
   - Investigasi peretasan akun, pemulihan data digital terhapus tidak sengaja, dan perlindungan privasi pangkalan data civitas akademika.

### Batasan Kewenangan Kritis (*Disambiguation*):
- **LCD Proyektor vs AC/Lampu Ruang Kelas**:
  - Kerusakan LCD proyektor layar biru/tidak nyala dan PC kelas adalah **wewenang penuh BTI**.
  - Kerusakan AC mati/panas, lift macet, lampu redup, dan kursi rusak adalah **wewenang Biro Sarana Prasarana (BSP)**.
- **SIAKAD Error Teknis vs Kuota/Jadwal KRS**:
  - Masalah server SIA crash atau akun SSO tidak bisa login ditangani oleh **BTI**.
  - Masalah kuota mata kuliah habis atau jadwal kelas bentrok ditangani oleh **Biro Administrasi Pembelajaran (BAP)**.

---

## 2. Lokasi Fisik, Jam Operasional & Kontak Resmi
- **Lokasi Kantor**: Gedung D Lantai 2, Kampus Meruya, Jl. Meruya Selatan No. 1, Jakarta Barat.
- **Jam Layanan Helpdesk IT**:
  - Senin – Jumat: 08.00 – 16.30 WIB
  - Sabtu: 08.00 – 16.00 WIB (Piket Teknisi Sistem & Jaringan)
- **Kanal Bantuan & Kontak Resmi**:
  - Portal Tiket Dukungan IT: `support.mercubuana.ac.id`
  - Hotline Resmi BTI (WhatsApp / Call): `0851-3337-0871`
  - Email Dukungan: `support@mercubuana.ac.id` / `biro.ti@mercubuana.ac.id`

---

## 3. Alur Layanan & Penanganan Masalah IT
### A. Prosedur Reset Password Akun SSO / SIAKAD / Email Student
1. Mahasiswa mengirimkan tiket via KARMA atau WhatsApp Hotline BTI (`0851-3337-0871`) dengan menyertakan foto KTM aktif dan NIM.
2. Petugas Helpdesk BTI memverifikasi kecocokan identitas pangkalan data.
3. Password sementara (*default password*) digenerasi secara aman dan dikirimkan ke nomor terverifikasi dalam waktu < 30 menit.

### B. Prosedur Darurat LCD Proyektor / PC Kelas Mati Saat Kuliah
1. Dosen atau perwakilan mahasiswa kelas menghubungi piket BTI via ekstensi telepon ruang kelas atau hotline `0851-3337-0871`.
2. Teknisi piket lantai Gedung D/Menara/Gedung B meluncur ke ruang kelas target dalam waktu maksimal 10 menit.
3. Penggantian unit cadangan portabel dilakukan jika proyektor kelas mengalami kerusakan hardware berat.

---

## 4. Standar Waktu Layanan (Service Level Agreement - SLA)
| Kategori Masalah Teknologi Informasi | Target Respons Awal | Maksimal Waktu Penyelesaian |
|---|---|---|
| **Panggilan Darurat Proyektor / PC Kelas** | < 5 menit | 10 – 15 Menit |
| **Server SIAKAD / SSO Down** (Periode KRS/Ujian) | < 10 menit | 1 – 2 Jam (Failover Server) |
| **Reset Password SSO / Email Kampus** | < 15 menit | 30 – 60 Menit |
| **Gangguan Titik Sinyal WiFi @UMB-Hotspot** | < 1 jam kerja | 1 Hari Kerja (Restart AP / Re-cabling) |

---

## 5. Panduan Penyusunan Balasan Resmi Biro (Rujukan RAG)
Tanggapan resmi petugas BTI wajib:
1. Menyampaikan salam profesional tim IT dan mengidentifikasi kode kendala (contoh: SSO Authentication, AP Hotspot Lantai 3, Proyektor D-201).
2. Memberikan langkah pemecahan masalah cepat mandiri terlebih dahulu (misal: menghapus cache browser, *forget network* WiFi, atau menekan tombol input HDMI).
3. Memberikan kepastian nomor kontak teknisi piket resmi `0851-3337-0871` untuk tindak lanjut instan di tempat perkuliahan.
