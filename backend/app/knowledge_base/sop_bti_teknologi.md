# Standar Operasional Prosedur (SOP) Biro Teknologi Informasi (BTI)
Universitas Mercu Buana Jakarta

## 1. Identitas Unit, Landasan Pengelolaan & Wilayah Kewenangan
Biro Teknologi Informasi (BTI) — sebelumnya bernama Biro Operasional Teknologi Informasi (BOTI) — merupakan unit kerja pelaksana di lingkungan Universitas Mercu Buana yang bertindak sebagai otoritas utama pengelola infrastruktur jaringan internet, server pangkalan data, sistem keamanan siber, platform perkuliahan daring, serta pemeliharaan perangkat teknologi informasi di seluruh kampus UMB (Kampus Meruya, Menteng, Depok, dan Kranggan).

### Dasar Pengelolaan & Regulasi Acuan:
1. **Rencana Induk Pengembangan Teknologi Informasi (RIPTI) Universitas Mercu Buana**.
2. **Kebijakan Keamanan Sistem Informasi & Perlindungan Data Pribadi (PDP) Civitas Akademika UMB**.
3. **Standar Pelayanan Operasional Infrastruktur Digital & Pembelajaran Daring (FAST Learning)**.

### Cakupan Wewenang Resmi BTI:
1. **Akun & Identitas Digital Kampus (Single Sign-On / SSO)**:
   - Pengelolaan akun sentral **Portal UMB** (`https://portal.mercubuana.ac.id`), akun **Sistem Informasi Akademik** (SIA UMB: `https://sia.mercubuana.ac.id`), serta akun email resmi mahasiswa (`[NIM]@student.mercubuana.ac.id`) berbasis Google Workspace for Education.
   - Layanan reset kata sandi (*password reset*), pembukaan blokir akun terkunci akibat salah input berkali-kali (*account lockout*), dan verifikasi otentikasi dua langkah (2FA).
2. **Platform Perkuliahan Elektronik (FAST Learning / E-Learning UMB)**:
   - Pengelolaan sistem manajemen pembelajaran daring **FAST Learning** berbasis Moodle (`https://fast.mercubuana.ac.id`) dan arsip perkuliahan daring (`https://arsip-fast.mercubuana.ac.id`).
   - Sinkronisasi data kelas perkuliahan, peserta mahasiswa, dan dosen pengampu dari database SIA ke platform FAST Learning.
   - Penanganan kendala akses kuis daring, submit tugas (*file upload limit*), dan integrasi Tatap Muka Virtual (TMV) via Zoom/Google Meet.
3. **Konektivitas Internet & Jaringan Nirkabel Kampus (Wi-Fi)**:
   - Pemeliharaan jaringan nirkabel resmi civitas akademika ber-SSID **`@UMB-Hotspot`** (otentikasi captive portal) dan **`eduroam`** (WPA2-Enterprise terenkripsi untuk roaming riset antar-universitas global).
   - Pengelolaan kestabilan *bandwidth*, *access point* (AP) di setiap lantai gedung kuliah, serta jaringan kabel LAN laboratorium.
   - Penanganan perangkat mahasiswa yang gagal terhubung (*IP conflict*, *session limit*, atau MAC address terblokir).
4. **Perangkat Komputasi & LCD Proyektor Ruang Kelas**:
   - **Pemeliharaan, perbaikan darurat, dan kalibrasi unit LCD Proyektor ruang kuliah** (Epson, Panasonic, BenQ) yang terpasang di plafon seluruh gedung kuliah.
   - Penyediaan dan penggantian kabel konektivitas display meja dosen (HDMI, VGA, audio jack 3.5mm), switcher monitor, dan remote proyektor.
   - Penyediaan unit proyektor portabel cadangan (*mobile backup projector*) jika unit utama ruang kelas mengalami kerusakan hardware berat saat perkuliahan berlangsung.
5. **Infrastruktur Server & Pangkalan Data Akademik**:
   - Pemeliharaan server fisik di Data Center Gedung B dan cloud server UMB.
   - Penanganan darurat jika server SIA mengalami lonjakan akses (traffic spike) yang menyebabkan error 500, 502 Bad Gateway, atau 504 Gateway Timeout pada masa pengisian KRS atau pekan ujian.
6. **Laboratorium Komputer & Lisensi Perangkat Lunak**:
   - Pemeliharaan hardware PC laboratorium komputer di Gedung D dan Gedung Menara Tower (Fakultas Ilmu Komputer, Teknik, Desain & Seni Kreatif, Ekonomi & Bisnis).
   - Pengelolaan lisensi perangkat lunak resmi kampus (Microsoft Windows, Office 365, MATLAB, SPSS, Adobe Creative Cloud, AutoDesk).

### Batasan Kewenangan Kritis (*Disambiguation*):
- **LCD Proyektor & Kabel Display vs Kerusakan AC / Kelistrikan Gedung**:
  - Kerusakan LCD proyektor mati total, layar buram, lampu indikator merah, kabel HDMI putus, atau PC kelas bermasalah adalah **wewenang penuh BTI**.
  - Kerusakan AC tidak dingin/bocor air, lampu penerangan mati, stopkontak meja kelas tidak mengalirkan arus listrik, atau lift macet merupakan **wewenang Biro Sarana dan Prasarana (BSP)**.
- **SIA Error Teknis / Server Down vs Masalah Kuota KRS & Nilai**:
  - Masalah server SIA tidak dapat diakses (502 Bad Gateway), halaman login blank, atau akun SSO terkunci ditangani oleh **BTI**.
  - Masalah kuota kelas penuh, penambahan kelas paralel (*Split Class*), jadwal mata kuliah bentrok, atau nilai KHS salah input ditangani oleh **Biro Administrasi Pembelajaran (BAP)**.
- **Akun Terkunci Akibat Pembayaran vs Lupa Kata Sandi**:
  - Mahasiswa yang tidak bisa membuka menu KRS di SIA karena status *keuangan belum lunas* (tagihan belum terverifikasi) ditangani oleh **Biro Administrasi Keuangan (BAK)**. BTI tidak berwenang membuka blokir tagihan keuangan.

---

## 2. Lokasi Fisik, Jam Operasional & Kanal Layanan Resmi
- **Lokasi Kantor & Pusat Bantuan (Helpdesk BTI)**:
  - Ruang Helpdesk & IT Support: **Gedung B Lantai 1**, Kampus Meruya, Jl. Meruya Selatan No. 1, Kembangan, Jakarta Barat 11650.
  - Ruang Server & Network Operation Center (NOC): Gedung B Lantai 2 Kampus Meruya.
- **Jam Layanan Kantor Helpdesk**:
  - Senin – Jumat: 08.00 – 16.30 WIB (Layanan tatap muka & daring)
  - Sabtu (Jadwal Khusus Kelas Karyawan): 08.00 – 16.00 WIB (Piket Teknisi Sistem, Jaringan & Audio-Visual Ruang Kuliah)
- **Kanal Bantuan & Kontak Resmi BTI**:
  - WhatsApp Helpdesk Resmi BTI: **`+62 812-8884-3551`** (Layanan chat responsif hari kerja)
  - Ekstensi Telepon Kampus: `+62 21 5840816` Ext. **3801, 3802, 3811**
  - Email Dukungan: `bti.umb@mercubuana.ac.id` dan `bti@mercubuana.ac.id`
  - Portal Dukungan Tiket IT: `http://support.mercubuana.ac.id`
  - Situs Resmi BTI: `https://bti.mercubuana.ac.id`

---

## 3. Alur Layanan & Prosedur Operasional Standar (Step-by-Step)

### A. Prosedur Panggilan Darurat Proyektor / Display Kelas Mati Saat Kuliah
1. **Laporan Darurat Ruang Kuliah**:
   - Dosen atau perwakilan kelas menghubungi Teknisi Piket BTI melalui telepon ekstensi ruang kelas (Ext. 3801/3802) atau WhatsApp Hotline BTI (`+62 812-8884-3551`) dengan menyebutkan: `Nomor Ruang Kelas` (contoh: `D-302`, `Menara Lt. 5 M-501`), `Nama Dosen`, dan `Kendala` (misal: proyektor mati total, tidak ada sinyal HDMI).
2. **Pemberangkatan Teknisi Piket Lantai**:
   - Teknisi BTI yang bersiaga di pos lantai terdekat wajib tiba di ruang kelas dalam waktu **maksimal 10 menit**.
3. **Penanganan Cepat di Tempat**:
   - Pemeriksaan konektor kabel HDMI/VGA meja dosen dan saklar proyektor.
   - Jika lampu proyektor putus atau unit rusak permanen, teknisi segera memasang **unit proyektor portabel cadangan** agar perkuliahan tidak terganggu.
4. **Pencatatan Log Tiket**: Teknisi mencatat inventaris nomor seri proyektor untuk perbaikan lab/pergantian lampu di luar jam kuliah.

### B. Prosedur Reset Password Akun SSO / SIA / Email Student
1. **Pengajuan Tiket**:
   - Mahasiswa mengajukan permohonan reset sandi via sistem KARMA, portal `support.mercubuana.ac.id`, atau WhatsApp Hotline BTI (`+62 812-8884-3551`).
2. **Verifikasi Identitas Mahasiswa**:
   - Mahasiswa melampirkan data verifikasi wajib: `NIM`, `Nama Lengkap`, `Program Studi`, serta mengunggah foto fisik Kartu Tanda Mahasiswa (KTM) aktif atau KTP asli.
3. **Reset & Penerbitan Password Sementara**:
   - Helpdesk BTI memverifikasi kesesuaian data pada direktori SSO universitas.
   - Password sementara (*temporary password*) digenerasi dan dikirimkan secara privat ke nomor/email alternatif mahasiswa yang terverifikasi dalam waktu **< 30 menit**.
4. **Kewajiban Penggantian Password**: Mahasiswa diwajibkan langsung mengganti password sementara tersebut pada saat login pertama di `https://portal.mercubuana.ac.id`.

### C. Prosedur Sinkronisasi Mata Kuliah ke FAST Learning (`fast.mercubuana.ac.id`)
1. **Laporan Mata Kuliah Belum Muncul**:
   - Mahasiswa telah menyelesaikan KRS di SIA, namun mata kuliah belum tampil di dashboard FAST Learning.
2. **Pemeriksaan Status KRS**:
   - BTI memeriksa apakah status KRS mahasiswa di database SIA sudah berstatus *Disetujui Dosen PA*.
3. **Eksekusi Sinkronisasi Manual**:
   - Sistem melakukan sinkronisasi otomatis harian pada pukul 00.00 WIB. Namun jika mendesak (ada kuis/tugas hari itu), admin BTI melakukan *manual API sync* untuk memasukkan akun mahasiswa ke course Moodle terkait dalam waktu **< 1 jam kerja**.

### D. Prosedur Pemecahan Masalah Koneksi Wi-Fi `@UMB-Hotspot` & `eduroam`
1. **Laporan Gagal Konek / Captive Portal Tidak Muncul**:
   - Mahasiswa mengalami kendala autentikasi di area gedung tertentu.
2. **Panduan Pemecahan Masalah Mandiri Cepat**:
   - Arahkan mahasiswa melakukan *Forget Network* pada `@UMB-Hotspot`.
   - Buka browser dan ketik alamat IP gateway `10.10.10.1` atau `http://captive.mercubuana.ac.id` untuk memicu layar login.
   - Masukkan *Username* (NIM) dan *Password* (sama dengan password SIA/Portal).
   - Untuk jaringan `eduroam`: Gunakan username berformat lengkap `[NIM]@student.mercubuana.ac.id`.
3. **Pembersihan Sesi Aktif (*Clear Active Session*)**:
   - Jika sistem menolak karena melebihi batas perangkat (*Maximum Device Reached*), admin BTI mereset sesi MAC address perangkat lama melalui sistem *RADIUS Server UMB*.

### E. Prosedur Penanganan Darurat Server SIA Down (Traffic Spike KRS/Ujian)
1. **Deteksi Insiden**: Sistem monitoring NOC BTI mendeteksi latensi server SIA $>5000$ms atau error HTTP 502/504.
2. **Mitigasi Teknis Cepat**:
   - Tim infrastruktur BTI mengalihkan beban kerja ke cluster server cadangan (*Failover Node*).
   - Optimalisasi pooling database dan penerapan antrean tunggu virtual (*Virtual Queue Waiting Room*).
3. **Publikasi Status Transparan**:
   - Mengirimkan siaran status resmi ke BAP dan media sosial kampus mengenai estimasi waktu pemulihan.

---

## 4. Standar Waktu Layanan (Service Level Agreement - SLA)
| Kategori Masalah Teknologi Informasi | Target Respons Awal | Maksimal Waktu Penyelesaian | Keterangan & Persyaratan |
|---|---|---|---|
| **Panggilan Darurat Proyektor / PC Kelas Kuliah** | < 5 Menit | 10 – 15 Menit | Teknisi meluncur langsung ke ruang kelas |
| **Reset Password SSO, SIA, & Email Student** | < 15 Menit | 30 – 60 Menit | Wajib verifikasi foto KTM/KTP |
| **Sinkronisasi Matkul SIA ke FAST Learning** | < 30 Menit | 1 – 2 Jam Kerja | KRS wajib sudah disahkan Dosen PA |
| **Server SIA / Portal UMB Down Total** | < 10 Menit | 1 – 2 Jam | Skema failover node & tim NOC siaga |
| **Gangguan Titik Access Point (AP) Wi-Fi Lantai** | < 1 Jam Kerja | 1 Hari Kerja | Pengecekan hardware AP / kabel PoE LAN |
| **Pembersihan MAC Session Wi-Fi Terkunci** | < 15 Menit | 30 Menit | Reset sesi pada controller wireless |
| **Instalasi Software / Kendala PC Lab Komputer** | < 1 Jam Kerja | 1 Hari Kerja | Dikoordinasikan dengan asisten laboratorium |

---

## 5. Panduan Penyusunan Balasan Resmi Biro (Rujukan Engine RAG)
Setiap draf tanggapan resmi petugas BTI yang disusun oleh sistem AI RAG wajib memenuhi kaidah teknis dan etis berikut:
1. **Salam Profesional & Identifikasi Masalah**: Menyapa mahasiswa dengan santun, menyebutkan unit Biro Teknologi Informasi (BTI), dan mengonfirmasi kendala teknis spesifik yang dialami (misal: otentikasi SSO, sinkronisasi FAST Learning, atau proyektor ruang kuliah).
2. **Solusi Mandiri Cepat (*Self-Troubleshooting*)**:
   - Untuk kendala portal/SIA: Sarankan membersihkan cache/cookies browser (*Ctrl + Shift + Delete*) atau mencoba mode penyamaran (*Incognito Window*).
   - Untuk kendala Wi-Fi: Berikan panduan *Forget Network* dan akses captive portal di browser.
   - Untuk kendala proyektor: Pastikan tombol input display laptop sudah dialihkan ke mode *Duplicate Screen* (*Windows Key + P*).
3. **Tautan Resmi Terverifikasi**: Selalu cantumkan tautan portal resmi yang benar:
   - Portal SSO Mahasiswa: `https://portal.mercubuana.ac.id`
   - E-Learning: `https://fast.mercubuana.ac.id`
   - Sistem Informasi Akademik: `https://sia.mercubuana.ac.id`
4. **Kontak Layanan BTI yang Sah**: Selalu sertakan kontak resmi BTI UMB:
   - WhatsApp Helpdesk BTI: **`+62 812-8884-3551`** (Layanan aktif hari kerja).
   - Ekstensi Telepon Darurat Kelas: `+62 21 5840816` Ext. **3801 / 3802**.
   - Lokasi Fisik: **Gedung B Lantai 1**, Kampus Meruya.
