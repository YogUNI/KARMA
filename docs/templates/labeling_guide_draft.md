# Draf Panduan Pelabelan KARMA (untuk T-10; disepakati bertiga sebelum dipakai)

> Salin ke `docs/labeling_guide.md` setelah disetujui. Rujukan resmi: `docs/07_DATA_AND_LABELING.md`. Jika ada beda, `docs/07` yang menang, lalu perbarui draf ini.

## 1. Tujuan dan prinsip

Tujuan: label yang **konsisten antar-pelabel** karena label dipakai untuk melatih dan menguji model. Prinsip:
1. **Labeli sendiri dulu, diskusi belakangan.** Jangan melihat label orang lain sebelum selesai.
2. Labeli **apa yang tertulis**, bukan apa yang kamu duga maksudnya. Jika benar-benar ambigu, pilih yang paling masuk akal dan tulis di kolom `notes`.
3. Jangan mencoba mencari tahu siapa penulisnya. Jangan membagikan isi data di luar tim.
4. Jika ada baris yang membuatmu tidak nyaman (cerita berat), berhenti sejenak dan beri tahu tim; tidak ada yang dipaksa melabeli baris tertentu.

## 2. Kolom yang diisi

| Kolom | Isi | Aturan |
|---|---|---|
| `categories` | Satu atau lebih kode, dipisah `\|` (mis. `DSN\|AKD`) | Urutan = isu paling dominan dulu |
| `priority` | Rendah / Sedang / Tinggi | Pakai rubrik §4 |
| `sensitive` | true / false | true bila ada kategori KSJ |
| `emotion` | netral, kecewa, frustrasi, marah, cemas, berharap | Emosi dominan penulis |
| `sarcasm` | true / false | Sindiran yang makna sebenarnya berlawanan |
| `style_tags` | formal, gaul, typo_berat, campur_kode, sarkastik, multi_isu, panjang, implisit | Boleh lebih dari satu, dipisah `\|` |
| `notes` | Alasan untuk kasus sulit | Wajib untuk kasus ambigu |

## 3. Kategori dan aturan batas

| Kode | Isi | Aturan batas |
|---|---|---|
| AKD | Nilai, KRS, jadwal, ujian, kurikulum, transkrip | Gangguan **sistem/portal** → ADM; aturan/proses akademiknya → AKD |
| DSN | Kehadiran, cara mengajar, materi, tugas, penilaian dosen, **nada bicara kasar umum** | Dipermalukan **berulang** atau diarahkan ke individu, atau diskriminasi → **KSJ** |
| FAS | Ruang, AC, wifi, lab, toilet, parkir, perpustakaan | **Bahaya fisik karena fasilitas** (tangga gelap, lantai licin) tetap FAS + prioritas Tinggi, **sensitive=false** |
| KEU | UKT/SPP, tagihan, beasiswa, denda, refund | |
| ADM | Surat, loket, portal/SIAKAD, layanan, wisuda/yudisium | |
| KMH | Organisasi, kegiatan, izin, dana kegiatan, sekretariat | |
| KSJ | Perundungan, pelecehan, ancaman, diskriminasi, rasa tidak aman karena **orang**, tekanan mental berat | Selalu `sensitive=true`, prioritas minimal Tinggi |
| LNN | Saran umum, pertanyaan umum, hal di luar kategori lain | Hanya jika benar-benar tidak masuk kategori lain |

**Multi-label:** tambahkan kategori kedua/ketiga hanya jika teks **jelas** memuat isunya. Urutan = yang paling dominan dulu.

## 4. Rubrik prioritas

| Prioritas | Kriteria (salah satu cukup) |
|---|---|
| **Tinggi** | Berdampak pada hak/kelulusan (nilai hilang/salah, tidak bisa ujian, batas KRS), keselamatan, tenggat ≤ 7 hari, dialami banyak mahasiswa, atau kerugian finansial jelas |
| **Sedang** | Mengganggu belajar/layanan tetapi ada jalan keluar sementara; keterlambatan berulang tanpa tenggat dekat |
| **Rendah** | Saran, ketidaknyamanan ringan, pertanyaan tidak mendesak |

Keluhan multi-isu → ambil prioritas **tertinggi** dari isu-isunya. KSJ → Tinggi.

## 5. Emosi, sarkasme, tag gaya

- **Emosi:** *netral* (datar/informatif), *kecewa*, *frustrasi* (capek/jengkel berulang), *marah* (nada tinggi/menuduh), *cemas* (takut/khawatir akibat), *berharap* (saran/harapan).
- **Sarkasme:** true hanya jika kata-kata literal bermakna positif tetapi maksudnya mengeluh (contoh: "keren banget ya wifinya" saat wifi buruk). Humor ringan ("wkwk") bukan sarkasme.
- **Tag gaya:** `formal` (baku, lengkap) · `gaul` (slang/singkatan/lisan) · `typo_berat` (sulit dibaca karena salah ketik/huruf berulang) · `campur_kode` (campur Inggris) · `multi_isu` (≥ 2 isu) · `panjang` (> 120 kata) · `sarkastik` · `implisit` (masalah tidak disebut langsung, perlu disimpulkan).

## 6. Baris yang tidak dilabeli

| Jenis | Tindakan |
|---|---|
| Spam/uji coba ("tes 123"), kosong, tidak bermakna | **Hapus** dari data, catat jumlah |
| Duplikat persis | Hapus salah satu |
| Mengandung data pribadi yang lolos penyamaran (NIM, nomor, nama jelas) | **Laporkan ke tim**, samarkan manual, catat untuk perbaikan aturan masking |
| Cerita sangat sensitif yang rentan mengidentifikasi seseorang | **Jangan dipakai**; hapus dari data |

## 7. Contoh berlabel (ilustrasi buatan tim; bukan data nyata)

| # | Teks | categories | priority | sens. | emosi | sarkasme | tag | Alasan singkat |
|---|---|---|---|---|---|---|---|---|
| 1 | "nilai uts basis data udah sebulan belum keluar, tiap ditanya dosennya bilang nanti nanti" | AKD | Sedang | false | frustrasi | false | gaul | Akar masalah nilai; DSN tidak ditambah karena hanya jawaban menunda |
| 2 | "Mohon maaf, jadwal kuliah Statistika dan Jaringan Komputer bentrok hari Rabu jam 10. Mohon dicarikan solusi." | AKD | Sedang | false | netral | false | formal | Jadwal bentrok |
| 3 | "wifi gedung B mati total dari senin, kuis online jadi ga bisa ikut, nilai gue gimana dong" | FAS\|AKD | Tinggi | false | cemas | false | gaul | Fasilitas dominan; berdampak ke nilai kuis |
| 4 | "Tangga gedung C gelap banget malem2, kemarin ada yang hampir kepeleset" | FAS | Tinggi | false | cemas | false | gaul | Bahaya fisik akibat fasilitas, bukan KSJ |
| 5 | "Ada kakak tingkat yang ngancem aku kalo ga ikut kegiatan, aku takut cerita" | KSJ | Tinggi | true | cemas | false | gaul | Ancaman oleh orang |
| 6 | "pak X kalo ngajar suka ngomel dan nadanya kasar bgt, jadi pada takut nanya" | DSN | Sedang | false | kecewa | false | gaul | Nada kasar umum, bukan perundungan terarah |
| 7 | "Salah satu dosen hampir tiap pertemuan mempermalukan satu mahasiswa di depan kelas" | KSJ | Tinggi | true | marah | false | formal | Dipermalukan berulang terarah → KSJ |
| 8 | "UKT gue ditagih dua kali padahal udh bayar, takut kena denda" | KEU | Tinggi | false | cemas | false | gaul | Kerugian finansial + denda |
| 9 | "ngurus surat aktif kuliah di BAAK udah 2 minggu bolak balik ga jadi jadi" | ADM | Sedang | false | frustrasi | false | gaul | Administrasi lambat |
| 10 | "Usul dong kantin nambah menu sehat" | LNN | Rendah | false | berharap | false | gaul | Saran umum |
| 11 | "dosen jarang masuk udah 3 minggu, nilai belum keluar, ukt mahal bgt wkwk" | DSN\|AKD\|KEU | Sedang | false | frustrasi | false | gaul\|multi_isu | Tiga isu; "wkwk" bukan sarkasme |
| 12 | "wah keren banget wifi kampus, buka satu halaman bisa sambil makan siang 👏" | FAS | Sedang | false | frustrasi | true | gaul\|sarkastik | Sindiran |
| 13 | "tiap mau kuis online aku harus pindah ke warung depan biar sinyalnya kenceng" | FAS | Sedang | false | frustrasi | false | gaul\|implisit | Masalah wifi disimpulkan |
| 14 | "literally portal error terus pas jam KRS, super annoying, deadline tinggal 2 hari" | ADM\|AKD | Tinggi | false | frustrasi | false | campur_kode | Gangguan portal → ADM dominan; KRS dengan tenggat dekat → Tinggi |
| 15 | "akhir2 ini stres berat sama kuliah, susah tidur, butuh konseling tapi ga tau kemana" | KSJ | Tinggi | true | cemas | false | gaul | Tekanan mental; ditangani manusia |
| 16 | "nilai kuiz ku dosenya blm masukin pdhl udh minggu lalu mintaa tolongg" | AKD | Rendah | false | kecewa | false | typo_berat | Nilai kuis, dampak ringan |
| 17 | "Kak mau tanya info program pertukaran mahasiswa dimana ya?" | LNN | Rendah | false | netral | false | gaul | Pertanyaan umum |

Contoh nomor 3, 6/7, 14 adalah **kasus batas**: bahas bersama dan perbaiki aturan di atas bila pelabel tidak sepakat.

## 8. Proses

1. Kalibrasi (T-11.1): bertiga melabeli 20 keluhan yang sama, bandingkan, perbaiki panduan.
2. Pelabelan batch (T-11.2, T-11.3): bagi rata; 30-40% baris dilabeli dua orang berbeda.
3. Kappa dan adjudikasi (T-12): untuk beda label, diskusikan, isi kolom `final` dan alasan.
4. Jika kappa prioritas atau sensitif < 0,4: perbaiki definisi dan contoh, labeli ulang baris yang berbeda.
