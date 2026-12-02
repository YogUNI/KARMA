# 07 — Data dan Pelabelan

## 1. Prinsip

1. Data uji = hanya tulisan manusia asli (`source=real`), dikunci, dipakai sekali.
2. Data sintetis boleh menambah data latih saja.
3. Tidak ada data pribadi di `data/labeled/` maupun `data/splits/`.
4. Label dibuat berdasarkan panduan tertulis; sebagian data dilabeli dua orang untuk kappa.

## 2. Sumber data

| Sumber | Peran | Catatan |
|---|---|---|
| Google Form anonim ke mahasiswa | Data utama (target 300-500) | Persetujuan + keterangan privasi di formulir |
| Dataset publik Indonesia yang relevan | Pendukung/eksperimen tambahan | Cek lisensi dan ToS; catat di `docs/data_sources.md` |
| Sintetis (LLM) | Augmentasi train | Tandai `source=synthetic`; tidak untuk test |

## 3. Taksonomi kategori (kontrak)

| Kode | Nama | Definisi | Contoh gaya bahasa sehari-hari |
|---|---|---|---|
| AKD | Akademik dan Penilaian | Nilai, KRS, jadwal kuliah/ujian, kurikulum, transkrip | "nilai uts blm keluar padahal udah 1 bulan" |
| DSN | Dosen dan Pembelajaran | Kehadiran dosen, cara mengajar, materi, beban tugas, perlakuan dosen | "dosennya jarang masuk, tiba2 suruh ujian" |
| FAS | Fasilitas dan Sarana | Ruang kelas, AC, wifi, lab, toilet, parkir, perpustakaan | "wifi kampus lemot parah, ga bisa zoom" |
| KEU | Keuangan dan Pembayaran | UKT/SPP, tagihan salah, beasiswa, denda, refund | "tagihan ukt double padahal udh bayar" |
| ADM | Administrasi dan Layanan | Surat, legalisir, loket, portal/SIAKAD, proses lambat | "ngurus surat aktif kuliah 2 minggu ga kelar" |
| KMH | Kemahasiswaan | Organisasi, kegiatan, izin kegiatan, dana kegiatan, ruang organisasi | "izin acara hima ditolak tanpa alasan" |
| KSJ | Keamanan dan Kesejahteraan (SENSITIF) | Perundungan, pelecehan, kekerasan, diskriminasi, keselamatan, kondisi mental berat | (contoh dibuat bersama tim secara hati-hati; jangan menulis kasus asli) |
| LNN | Lainnya | Saran umum / tidak masuk kategori lain | "semoga kantin ditambah menu" |

Aturan:
- **Multi-label:** satu keluhan boleh punya beberapa kategori. Kolom `categories` dipisah `|` (contoh `DSN|AKD`). Urutan = kategori paling dominan dulu.
- Jika ragu antara dua kategori, pilih yang paling menggambarkan **akar masalah**, tambahkan kategori kedua bila teks jelas memuatnya.
- KSJ selalu menandai `sensitive=true`.
- LNN hanya bila benar-benar tidak masuk kategori lain.

## 4. Rubrik prioritas

| Prioritas | Kriteria (salah satu cukup) |
|---|---|
| Tinggi | Berdampak pada hak/kelulusan mahasiswa (nilai hilang, tidak bisa ujian, batas KRS), menyangkut keselamatan, tenggat dalam waktu dekat (≤ 7 hari), atau dialami banyak mahasiswa sekaligus, atau ada kerugian finansial jelas |
| Sedang | Mengganggu proses belajar/layanan tetapi masih ada jalan keluar sementara; keterlambatan berulang tanpa tenggat dekat |
| Rendah | Saran, ketidaknyamanan ringan, pertanyaan tidak mendesak |

Aturan tambahan: kategori KSJ otomatis minimal `Tinggi` untuk keperluan antrean (tetap ditangani manusia).

## 5. Label lain

| Label | Nilai | Catatan |
|---|---|---|
| `emotion` | netral, kecewa, frustrasi, marah, cemas, berharap | emosi dominan |
| `sarcasm` | true/false | sindiran yang makna sebenarnya berlawanan |
| `sensitive` | true/false | lihat KSJ |
| `style_tags` | formal, gaul, typo_berat, campur_kode, sarkastik, multi_isu, panjang, implisit | dipisah `|`; dipakai untuk evaluasi per gaya |

Definisi tag gaya:
- `formal`: bahasa baku, kalimat lengkap
- `gaul`: slang/singkatan/gue-lo/ekspresi lisan
- `typo_berat`: banyak salah ketik/huruf berulang sehingga sulit dibaca
- `campur_kode`: bercampur kata/kalimat Inggris
- `sarkastik`: sindiran
- `multi_isu`: ≥ 2 isu berbeda
- `panjang`: > 120 kata
- `implisit`: masalah tidak disebut langsung, perlu disimpulkan

## 6. Skema dataset (`data/labeled/complaints_labeled.csv`)

| Kolom | Isi |
|---|---|
| id | unik |
| text | teks tersamar |
| source | `real` / `synthetic` |
| angkatan | opsional, rentang |
| categories | `AKD|DSN` |
| priority | Rendah/Sedang/Tinggi |
| sensitive | true/false |
| emotion | lihat di atas |
| sarcasm | true/false |
| style_tags | `gaul|multi_isu` |
| annotator_1, annotator_2 | label pelabel (JSON ringkas atau kolom terpisah per field) |
| final | label setelah adjudikasi |
| split | `train` / `val` / `test` |
| notes | catatan kasus batas |

## 6b. Kolom kanonik & provenance pada korpus biro (E-13)

`data/biro/*.csv` dan `data/splits/{train,val}.csv` sekarang memuat tujuh kolom tambahan yang mencatat **asal-usul** setiap baris. `data/splits/test_locked/` sengaja **tidak** diubah (Aturan Wajib #1); checksum-nya diverifikasi sebelum & sesudah migrasi.

| Kolom | Isi | Status |
|---|---|---|
| `source` | `template_generated` pada seluruh baris | terisi jujur — korpus ini dihasilkan generator template, **bukan** keluhan mahasiswa riil |
| `sensitive` | bool | **diturunkan**: `topic_category == KSJ`/`target_biro == PPKS`, atau `ksj_guard.detect_ksj()` menemukan indikasi kekerasan (PPKS 4.050/4.050, train 3.060/31.185 = 9,8%) |
| `sarcasm` | — | **dibiarkan kosong**: butuh anotasi manusia, tidak boleh ditebak |
| `style_tags` | gaya bahasa | disalin dari kolom `linguistic_style` |
| `emotion_detail` | emosi apa adanya | disalin dari kolom `emotion` lama (90 nilai majemuk) |
| `anotator_id` | — | **dibiarkan kosong**: belum ada anotasi manusia |
| `kode_label` | `<BIRO>-<urut>` mis. `BSP-00001` | id stabil untuk rujukan silang |

Skrip: `scripts/add_provenance_columns.py` (`--dry-run` / `--apply`). Tes: `backend/tests/test_dataset_provenance.py` (42 tes) mengunci: kolom wajib ada di semua berkas, `source` tidak boleh mengklaim `real`, kolom tanpa anotasi tetap kosong, semua baris PPKS `sensitive`, `kode_label` unik & berprefix biro, dan **checksum `test_locked` tidak berubah**.

Konsekuensi yang perlu diingat: kolom `sensitive` adalah **turunan aturan**, bukan label emas. Untuk klaim ilmiah tentang prevalensi kasus sensitif, kolom ini harus divalidasi manusia (E-16/E-18).

## 7. Proses pelabelan

1. Tulis `docs/labeling_guide.md` (definisi, rubrik, 15-20 contoh yang sudah disepakati, kasus batas).
2. Putaran kalibrasi: bertiga melabeli 20 keluhan yang sama; diskusikan; perbaiki panduan.
3. Pelabelan utama: bagi rata; tumpang tindih 30-40% dilabeli dua orang berbeda.
4. Hitung Cohen's kappa (prioritas, sensitif, per-kategori biner). Catat pola perbedaan.
5. Adjudikasi: putuskan `final`; catat alasan untuk kasus sulit.
6. Pastikan tiap tag gaya punya contoh di test.

Interpretasi kappa (acuan umum): < 0,4 lemah, 0,4-0,6 sedang, 0,6-0,8 baik, > 0,8 sangat baik. Jika kappa rendah → perbaiki rubrik, bukan sekadar lanjut.

## 8. Split

| Split | Proporsi | Aturan |
|---|---|---|
| test | ±20-25% data **real** | stratifikasi per kategori utama; semua style_tag ada; seed tetap; **dikunci** di `data/splits/test_locked/` |
| val | ±15% | untuk menyetel prompt, ambang, hyperparameter |
| train | sisanya (+ sintetis) | untuk baseline, IndoBERT, contoh few-shot |

Setelah split: hitung SHA256 `test.csv`, catat di `15_DECISIONS_AND_GLOSSARY.md`. Tidak ada kalimat yang sama (atau hampir sama) lintas split → cek duplikat antar-split.

### 8.1 Split alternatif per keluarga template (E-14)

Split lama (`data/splits/{train,val}.csv` + `test_locked/`) membagi **baris** secara acak. Karena korpus dihasilkan generator template, hasilnya bocor: **99,66%** baris val berbagi jendela ≥ 8 kata dengan train, dan 95,5% baris val memuat token yang hanya muncul di biro itu. Skor evaluasi dari split itu tidak sah.

`ml/eval/build_grouped_splits.py` membuat split alternatif yang membagi **keluarga template** (bukan baris):

- Definisi keluarga: `6 kata pertama setelah normalisasi + (panjang dokumen // 4)`. Deterministik, tanpa chaining.
- Setiap keluarga jatuh utuh ke satu split; stratifikasi per biro.
- Hasil: train **31.208** / val **6.669** / test **6.673**; 11.535 keluarga; keluarga terbesar 216 baris (0,5%).
- Kebocoran near-duplicate (≥80% shingle sama dengan train): val **12,7%**, test **8,7%** — turun dari 99,66%.

Catatan penting:

- Split lama **tidak diubah** dan `test_locked/` tetap terkunci (Aturan Wajib #1). Split grouped adalah jalur evaluasi baru untuk retraining di E-16.
- MinHash + LSH sempat dicoba dan **ditolak**: chaining transitif menyatukan 34.204 baris menjadi satu keluarga, sehingga split per keluarga mustahil.
- Sisa kebocoran 8–13% berasal dari frasa yang dipakai lintas template (sapaan, penutup), bukan duplikat baris. Angka ini yang harus dikutip di laporan, bukan 0%.

## 9. Penyamaran pada dataset

Jalankan `masking.py` pada semua teks sebelum masuk `data/labeled/`. Periksa sampel 50 baris manual. Data mentah (`data/raw/`) tidak masuk Git.

## 10. Etika data

- Formulir memuat persetujuan dan penjelasan tujuan.
- Tidak mengumpulkan nama/NIM.
- Hapus/abaikan respons yang memuat identitas orang lain yang jelas atau cerita sensitif yang rentan dikenali.
- Dataset yang dibagikan tidak memuat data pribadi.
- Hasil tidak boleh dipakai untuk menghukum individu.

## 11. Dataset sintetis v1 (pengembangan awal)

Lokasi: `data/synthetic/` (lihat `data/synthetic/README.md`). Dibuat oleh `ml/utils/generate_synthetic.py` (seed tetap).

- 4000 keluhan sintetis berlabel (`source=synthetic`), 450 pasangan duplikat/mirip/beda, 150 kasus uji masking (data pribadi fiktif).
- **Hanya** untuk smoke test, pengembangan awal, seed demo, uji masking/duplikat. **Bukan** val/test, tidak untuk skor di laporan.
- `split=dev_smoke` hanya uji asap. Saat data nyata ada, gabungkan sintetis ke **train** saja (bobot kecil) dan evaluasi di val/test nyata.
- Aturan label yang dipakai generator (keselamatan fasilitas = FAS/Tinggi/tidak sensitif; ancaman oleh orang = KSJ; dosen kasar = DSN) harus disamakan dengan `labeling_guide.md`. Jika berbeda, ubah generator.

## 12. Dataset Ultra-Masif 10 Unit Resmi Kampus UMB + Satgas PPKS (`data/biro/*.csv`)

Sesuai arahan dosen pembimbing NLP dan ratifikasi **ADR-013**, dataset keluhan diperluas ke **10 Unit Resmi UMB + Satgas PPKS (Total 11 Berkas)** dengan skala ultra-masif (target: **minimal 4.000+ baris data per file, total 44.000+ s.d. 45.000+ baris data berkualitas tinggi**) untuk menjamin zero misrouting pada inferensi produksi:

| No | File Dataset (`data/biro/`) | Kode Biro | Kategori | Volume Target | Cakupan Wewenang Utama |
|:---:|---|:---:|:---:|:---:|---|
| 1 | `dataset_bsp_sarpras.csv` | `BSP` | `FAS` | 4.000+ | AC kelas/aula, lift Gd. D & Menara, toilet, lampu, kursi/meja, sound system kelas |
| 2 | `dataset_bap_akademik.csv` | `BAP` | `AKD` | 4.000+ | Pengisian KRS online SIA, bentrok jadwal, kuota kelas, nilai KHS, transkrip, wisuda |
| 3 | `dataset_ult_layanan.csv` | `ULT` | `ADM` | 4.000+ | Loket Fisik Gd. D Lt. Dasar (surat aktif, surat riset/magang, legalisir cap basah, bimbingan/sidang) |
| 4 | `dataset_bti_teknologi.csv` | `BTI` | `ADM` | 4.000+ | Server SIA down, SSO, WiFi @UMB-Hotspot, email student, **LCD proyektor & PC thin client kelas** |
| 5 | `dataset_bak_keuangan.csv` | `BAK` | `KEU` | 4.000+ | Tagihan UKT/SPP, VA BCA/BNI/Mandiri, cicilan, denda keterlambatan membengkak |
| 6 | `dataset_bpm_mutudosen.csv` | `BPM` | `DSN` | 4.000+ | EDOM, dosen telat >45 menit / mangkir, RPS tidak sesuai, transparansi rubrik nilai |
| 7 | `dataset_bima_kemahasiswaan.csv` | `DITMAWA` | `KMH` | 4.000+ | Ormawa BEM/HIMA/UKM, proposal & LPJ, SKP, dispensasi lomba, beasiswa KIP/Prestasi, klinik |
| 8 | `dataset_ppks_satgas.csv` | `PPKS` | `KSJ` | 4.000+ | Pelecehan seksual, kekerasan fisik, bullying, intimidasi nilai, perlindungan saksi (Hotline 24h) |
| 9 | `dataset_humas_customercare.csv` | `HUMAS` | `LNN` | 4.000+ | osTicket Customer Care topik umum non-teknis, informasi universitas, siaran pers, saran umum |
| 10 | `dataset_perpustakaan_riset.csv` | `PERPUS` | `ADM` | 4.000+ | Menara Tower Lt. 3-4, cek plagiasi Turnitin, e-journal ScienceDirect/Scopus, bebas pustaka |
| 11 | `dataset_bkp_evaluasi.csv` | `BKP` | `ALL` | 4.000+ | Evaluasi mutu pimpinan rektorat, komplain keterlambatan lintas biro, survei kepuasan berkala |

### 12.1 Protokol Fokus Tunggal Per Biro (*Single-Biro Deep Focus Protocol*)
Agar dataset yang dihasilkan benar-benar kaya, padat, dan tidak repetitif, tim pengembang wajib mematuhi aturan disiplin:
1. **Fokus 1 Unit Secara Penuh**: Pengembangan dikerjakan secara tuntas satu biro per sesi (misal: Step 14A `BSP` diselesaikan penuh hingga 4.000+ baris data berkualitas tinggi sebelum beralih ke Step 14B `BAP`).
2. **Audit Integritas Data**: Setiap file yang selesai wajib lolos uji validasi otomatis (zero empty values, validitas substring `evidence_span`, ketepatan `core_subject` 1 kalimat padat, dan proporsi 5 gaya bahasa seimbang).
3. **Commit Terisolasi**: Selesai 1 file biro dan diverifikasi 100% hijau, langsung di-commit di branch `main` (`git add data/biro/dataset_<biro>.csv && git commit -m "..."`).

### 12.2 Protokol Wajib Penyerapan Kamus & Leksikon Otentik Lukman (`data/dictionaries/*.csv`)
Dalam membangun dataset 4.000+ data per biro, **script generator WAJIB membaca langsung (programmatically load) file-file kamus leksikon yang disusun oleh Lukman di `data/dictionaries/`**. Dilarang hanya mengandalkan template string buatan sendiri.

| Berkas Referensi Lukman | Volume | Pemetaan Kategori & Peran Injeksi Dataset |
|---|---|---|
| `karma_kamus_singkatan_slang.csv` | 10.372 baris | **Domain Frasa Biro Wajib Diserap**: <br>• `BSP`: `frasa_bsp` (740 entri, 27 klaster kerusakan fisik)<br>• `BAP`: `frasa_bap` (645 entri masalah KRS, KHS, nilai)<br>• `BTI`: `frasa_bti` (931 entri insiden IT, SSO, WiFi, proyektor)<br>• `DITMAWA`: `frasa_kmh` (665 entri ormawa, beasiswa, SKP)<br>• `PERPUS`: `frasa_perpus` (585 entri Turnitin, jurnal, bebas pustaka)<br>• `BAK`: `frasa_bak` (533 entri UKT, tagihan, dispensasi, VA)<br>• `ULT`: `frasa_bop_ult` (452 entri) & `frasa_ult` (138 entri loket fisik D)<br>• `HUMAS`: `frasa_humas` (295 entri osTicket & info umum)<br>• `BPM`: `frasa_lintas` (672 entri) & mutu dosen/RPS<br>• `BKP`: `frasa_kepuasan` (290 entri) & `frasa_umbcan` (265 entri)<br>**Leksikon Gaya Bahasa**: `slang_genz` (119), `singkatan_konsonan` (202), `typo_qwerty` (2.675), `entitas_umb` (34), `fasilitas_teknis` (71) |
| `karma_leksikon_sensitif.csv` | 1.037 baris | **Domain Wajib Satgas PPKS (`KSJ`) & Filter Kasus Sensitif**: <br>• `sensitif_kekerasan_seksual` (186 entri)<br>• `sensitif_kesehatan_mental` (221 entri)<br>• `sensitif_etik` (310 entri)<br>• `sensitif_perundungan` (140 entri)<br>• `sensitif_ancaman` (140 entri) |
| `karma_aturan_pola_normalisasi.csv` | 62 pola | Digunakan sebagai aturan pemodelan deformasi teks regex dan variasi penulisan chat |
| `karma_pola_imbuhan_informal.csv` | 498 pola | Digunakan sebagai acuan variasi afiksasi/imbuhan informal mahasiswa (*-in, nge-, di-...-in*) |

### 12.3 Matriks Distribusi Bahasa Mahasiswa (Per File):
- **25% Slang Jaksel & Bahasa Gaul** (*literally, which is, jujurly, salty, fomo, toxic, spill, drop out, gercep, mager*)
- **25% Singkatan Chat WA/SMS & Typo Fat-Finger** (*dgn, yg, kpn, bgt, kmrn, sdh, blm, tkt, tlg, sm, ac mti neh*)
- **20% Santun Formal & Birokratis** (*Kepada Yth. Kepala Biro..., Sehubungan dengan kendala..., Bersama surat ini*)
- **15% Emosional, Panik & Curhat Panjang** (*Kronologi panjang bangun pagi, macet, antre loket, panik terancam DO*)
- **15% Sarkasme Pedas, Campur Kode & Dialek Daerah** (*"Makasih UMB atas sauna gratis di ruang 402", partikel mah, teh, atuh, dong, rek*)

### 12.4 Standar 11 Kolom Ground Truth:
`id`, `text_raw`, `text_masked`, `biro`, `category_code`, `core_subject`, `entities`, `evidence_span`, `urgency`, `sentiment`, `style_tag`.
Semua file disimpan di `data/biro/` dengan format UTF-8 dan zero missing values.

### 12.5 Kebijakan Distribusi Publik & Sinkronisasi Tiga Platform (Tri-Platform Open Data Sync - ADR-015):
Proyek KARMA memisahkan sistem internal aplikasi (`YogUNI/KARMA`, private) dengan rilis dataset terbuka untuk komunitas sains data internasional di 3 platform global:
1. **Kaggle**: `yogagustirachmadi/indonesian-campus-complaints` (Gold-Standard Usability 10.0)
2. **Hugging Face Hub**: `YogaSWD/indonesian-campus-complaints`
3. **GitHub Open Dataset**: `YogUNI/indonesian-campus-complaints`

- **Aturan Pemisahan Konten**:
  * **Pembaruan Dataset**: Pembaruan korpus keluhan (`data/biro/*.csv`) dan kamus leksikon (`data/dictionaries/*.csv`) **WAJIB melalui Sanitization Gateway (`scripts/sanitize_public_dataset.py`)** sebelum disinkronkan ke KETIGA platform publik via `python scripts/sync_kaggle.py` dan `python scripts/sync_dataset_repo.py`.
  * **Pembaruan Non-Dataset**: Pembaruan kode frontend, backend, skema DB, bugfix, dan service internal **HANYA di-push ke repo utama KARMA**, dan **DILARANG KERAS** masuk ke repo dataset publik.

### 12.6 Arsitektur Data Dua Lapis (Two-Tier Data Architecture & Opsi B Generalisasi Kampus):
Untuk menyeimbangkan antara akurasi operasional sistem live KARMA dan etika privasi/keamanan hukum publik, KARMA menerapkan arsitektur dua lapis:

| Lapis (Tier) | Lingkup Penggunaan | Entitas Institusi | PII & NIM | Akses Publik |
|---|---|---|---|---|
| **Tier 1: Internal UMB Engine** | Web App KARMA, DB PostgreSQL, Model Lokal IndoBERT & Gemini RAG SOP internal | Mengandung nama spesifik gedung, portal SIA, loket fisik, dan biro internal UMB | Penyamaran dinamis saat runtime (`services/masking.py`) | Privat (`YogUNI/KARMA`) |
| **Tier 2: Public Open Data Benchmark** | Kaggle, Hugging Face, GitHub Dataset Repo | **Dinetralkan ke Perguruan Tinggi Indonesia (Opsi B)**: disubstitusi menjadi `universitas`, `kampus`, `portal akademik kampus`, `sistem akademik kampus` | **100% Zero Real/Synthetic PII**: Intro nama orang dan digit NIM dipangkas total; keluhan langsung mengalir natural ke inti masalah | Publik Global (CC-BY-4.0) |

- **Jaminan Keamanan Gateway Publik**:
  1. **Zero Human Names & Zero NIM Digits**: Seluruh format intro buatan (`Nama saya...`, `NIM...`) dan digit angka (7-14 digit) dihilangkan total dari kolom `text_raw` maupun `text_masked`.
  2. **Generalisasi Kampus Nasional**: Menghapus seluruh nama institusi spesifik dan mengubahnya menjadi tolok ukur universal 11 biro perguruan tinggi di Indonesia.
  3. **Sterilisasi Kasus Sensitif PPKS**: Menjamin tidak ada narasi kekerasan/trauma vulgar di korpus publik; difokuskan pada aduan kebijakan dan pelaporan formal.
  4. **Audit Otomatis Terintegrasi**: Skrip sinkronisasi (`sync_kaggle.py` dan `sync_dataset_repo.py`) wajib menjalankan fungsi validasi kepatuhan privasi otomatis (assert 0 NIM digit, assert 0 penyebutan nama institusi spesifik). Jika gagal, proses unggah otomatis digugurkan.

