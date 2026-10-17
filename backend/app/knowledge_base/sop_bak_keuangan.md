# Standar Operasional Prosedur (SOP) Biro Administrasi Keuangan (BAK)
Universitas Mercu Buana Jakarta

## 1. Identitas Unit & Wilayah Kewenangan
Biro Administrasi Keuangan (BAK) bertindak sebagai unit pengelola seluruh transaksi keuangan universitas, penetapan tagihan biaya kuliah, rekonsiliasi pembayaran perbankan, permohonan keringanan cicilan studi, dan administrasi pengembalian dana (*refund*) mahasiswa Universitas Mercu Buana.

### Cakupan Wewenang Resmi:
1. **Penagihan Biaya Kuliah (UKT / SPP)**:
   - Penetapan komponen biaya semester (Biaya Pokok Pendidikan, Biaya SKS Praktikum/Teori, Biaya Lab), penerbitan tagihan resmi di portal keuangan, dan batas akhir pembayaran per semester.
2. **Sinkronisasi Transaksi Perbankan (Virtual Account)**:
   - Pengelolaan nomor Virtual Account (VA) mitra bank resmi UMB: Bank Central Asia (BCA), Bank Mandiri, Bank Negara Indonesia (BNI), dan Bank Rakyat Indonesia (BRI).
   - Penanganan status *pembayaran pending* atau uang sudah didebet dari rekening mahasiswa namun status di portal SIAKAD belum berubah menjadi *Lunas*.
3. **Dispensasi & Kebijakan Cicilan Biaya Kuliah**:
   - Pemrosesan permohonan keringanan cicilan UKT mahasiswa (skema cicilan 2x atau 3x per semester) dengan persetujuan Kepala Biro Administrasi Keuangan.
   - Penundaan pembayaran akibat kendala ekonomi darurat keluarga mahasiswa dengan perjanjian tertulis.
4. **Denda Keterlambatan Pembayaran**:
   - Penghapusan atau peninjauan ulang denda administratif jika keterlambatan terjadi akibat kegagalan integrasi sistem host-to-host bank mitra.
5. **Tagihan Yudisium, Wisuda & Buku Akademik**:
   - Verifikasi lunas kewajiban keuangan sebagai syarat mutlak sidang skripsi, pendaftaran yudisium, dan pengambilan toga wisuda.

### Batasan Kewenangan (*Disambiguation*):
- **Beasiswa KIP-Kuliah & Beasiswa Prestasi Non-Finansial**: Seleksi penerima, verifikasi berkas kemiskinan/prestasi, dan legalitas penerima beasiswa dikelola oleh **Direktorat Kemahasiswaan (DITMAWA)**. BAK hanya bertindak sebagai pencatat realisasi pembebasan tagihan setelah SK DITMAWA terbit.
- **Nilai Mata Kuliah & KRS Bentrok**: Masalah SKS bentrok atau tidak bisa ambil mata kuliah karena IPK dikelola oleh **BAP**, bukan BAK.

---

## 2. Lokasi Fisik, Jam Operasional & Kontak Resmi
- **Lokasi Kantor**: Gedung Rektorat Lantai 1, Kampus Meruya, Jl. Meruya Selatan No. 1, Jakarta Barat.
- **Jam Layanan Loket Keuangan**:
  - Senin – Jumat: 08.00 – 16.00 WIB (Istirahat loket: 12.00 – 13.00 WIB)
  - Sabtu: 08.30 – 14.30 WIB
- **Kanal Kontak Resmi**:
  - Portal Keuangan: `bak.mercubuana.ac.id`
  - Email Resmi: `biro.keuangan@mercubuana.ac.id`
  - Helpdesk Keuangan / osTicket: Melalui portal `support.mercubuana.ac.id` (Topik: Administrasi Keuangan)

---

## 3. Alur Layanan Mahasiswa (Step-by-Step)
### A. Prosedur Pembayaran Sudah Berhasil tapi Status SIAKAD Masih "Belum Lunas"
1. Mahasiswa mengunggah bukti transfer resmi (struk ATM, mutasi m-banking, resi internet banking) ke tiket KARMA.
2. Petugas rekonsiliasi BAK mencocokkan nomor referensi bank dan nomor Virtual Account mahasiswa pada sistem host-to-host perbankan.
3. Jika dana terverifikasi masuk ke rekening penampung UMB, petugas melakukan update manual (*push flag lunas*) ke pangkalan data SIAKAD.
4. Portal SIA mahasiswa otomatis terbuka kembali untuk pengisian KRS dalam waktu maksimal 2 jam kerja.

### B. Prosedur Pengajuan Dispensasi Cicilan Biaya Kuliah
1. Mahasiswa mengajukan permohonan minimal 7 hari kalender (H-7) sebelum batas penutupan pembayaran semester berjalan.
2. Mengunggah Surat Permohonan bermeterai Rp10.000 ditandatangani orang tua/wali mahasiswa dan melampirkan slip gaji/surat keterangan penghasilan.
3. Kepala Bagian Piutang BAK mengevaluasi rekam jejak pembayaran semester sebelumnya.
4. Jika disetujui, jadwal cicilan baru diterbitkan pada sistem pembayaran kampus.

---

## 4. Standar Waktu Layanan (Service Level Agreement - SLA)
| Jenis Urusan Administrasi Keuangan | Target Respons Awal | Maksimal Waktu Penyelesaian |
|---|---|---|
| **Verifikasi Manual Pembayaran VA Nyangkut** | < 1 jam kerja | 2 – 4 Jam Kerja |
| **Persetujuan Pengajuan Cicilan / Dispensasi UKT** | < 1 hari kerja | 2 – 3 Hari Kerja |
| **Koreksi Kesalahan Tagihan Dobel SKS** | < 1 hari kerja | 1 – 2 Hari Kerja |
| **Validasi Bebas Biaya Syarat Yudisium** | < 2 jam kerja | 1 Hari Kerja |

---

## 5. Panduan Penyusunan Balasan Resmi Biro (Rujukan RAG)
Tanggapan resmi petugas BAK wajib:
1. Menyampaikan salam resmi dan mengimbau mahasiswa untuk **TIDAK MENGIRIM DANA KE NOMOR REKENING PRIBADI STAF** (wajib hanya melalui Virtual Account resmi UMB).
2. Meminta bukti mutasi perbankan yang memuat jelas: `Nomor VA`, `Waktu Transaksi`, `Nomor Referensi/RRN`, dan `Jumlah Nominal`.
3. Menjelaskan status rekonsiliasi secara transparan dan memberikan estimasi waktu pembukaan kunci sistem SIAKAD.
