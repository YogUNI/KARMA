# 18 — Milestone, Gerbang Kualitas, Rencana Cadangan, dan Ritme Tim

Dokumen ini melengkapi `docs/14_ROADMAP_TASKS.md`. Roadmap menjawab *apa dan kapan*; dokumen ini menjawab *kapan sebuah tahap dianggap benar-benar selesai*, *apa yang dilakukan kalau rencana gagal*, dan *bagaimana tim menjaga ritme*.

## 1. Milestone dan gerbang kualitas

Sebuah milestone dinyatakan **lolos** hanya jika semua kriteria terpenuhi **dengan bukti** (file, perintah, atau ADR) dan **ketiga anggota setuju**. Agen boleh mengusulkan 'siap lolos', tetapi manusia yang menyatakan. Tahap berikutnya tidak boleh dianggap berjalan penuh sebelum gerbangnya lolos, kecuali dicatat sebagai risiko di `PROGRESS.md`.

### M0 — Fondasi siap (target akhir minggu 2, 12-18 Okt)

**Tugas yang berkontribusi:** T-01, T-02, T-58, T-03, T-04, T-57, T-05, T-06, T-60, T-07, T-85

**Kriteria keluar:**
- [ ] Repo, struktur folder, `.gitignore`, `.env.example`, `AGENTS.md`, rules dan workflows ter-commit; Uji Pemahaman agen (`docs/16 §9`) dijawab benar
- [ ] PostgreSQL sehat (`docker compose ps`), koneksi ke `karma` dan `karma_test` berhasil
- [ ] Minimal satu penyedia LLM teruji dengan satu panggilan tanpa data pribadi; kuota dicatat
- [ ] Taksonomi, rubrik prioritas, tag gaya, dan skema JSON **dikunci** (ADR-002); enum identik di backend/frontend/prompt
- [ ] Jawaban dosen tercatat (luaran, format, izin data, tanggal) dan kalender disesuaikan
- [ ] Google Form terbit dengan teks persetujuan; penyebaran dimulai; proposal terkirim jika diminta

### M1 — Dataset v1 beku dan data uji terkunci (target akhir minggu 5, 2-8 Nov)

**Tugas yang berkontribusi:** T-08, T-61, T-62, T-10, T-09, T-11.1, T-11.2, T-11.3, T-12, T-13, T-63

**Kriteria keluar:**
- [ ] ≥ 300 keluhan nyata terkumpul (target 400-500) dan seluruhnya berlabel; tidak ada baris tanpa label
- [ ] Kappa dihitung dan dilaporkan (prioritas, sensitif, per-kategori); jika kappa prioritas < 0,4, rubrik diperbaiki dan baris berbeda dilabeli ulang
- [ ] Split train/val/test dibuat; **test hanya `source=real`**, dikunci, hash SHA256 tercatat di ADR
- [ ] Audit dataset (T-63) lolos: tidak ada duplikat/kalimat sama lintas split, tag gaya terwakili di test, 50 baris diperiksa tanpa data pribadi
- [ ] Data mentah tidak ada di Git; dataset berlabel tidak memuat data pribadi

### M2 — Walking skeleton (alur ujung ke ujung tipis) (target akhir minggu 6, 9-15 Nov)

**Tugas yang berkontribusi:** T-56, T-14, T-15, T-64, T-17, T-40, T-39, T-38.1, T-41.1, T-41.2, T-22, T-23.1, T-24, T-25.1, T-16, T-74, T-75, T-44.1, T-44.2, T-45, T-46, T-76.1, T-59

**Kriteria keluar:**
- [ ] Alur ujung ke ujung berjalan di PostgreSQL: mahasiswa kirim keluhan lewat UI → masking → analisis (MockProvider atau satu penyedia nyata) → tersimpan tersamar → admin login → inbox menampilkan keluhan
- [ ] CI hijau (lint, tes backend dengan PostgreSQL, tes frontend)
- [ ] Masking lolos seluruh `masking_test_cases_v1.csv`; tidak ada panggilan LLM tanpa masking
- [ ] Kegagalan LLM tidak membuat pengiriman keluhan gagal (tes membuktikan)
- [ ] Migrasi Alembic bersih di `karma` dan `karma_test`; `conftest.py` menolak DB non-`_test`

### M3 — Pipeline dan metode terukur pada val (target akhir minggu 7, 16-22 Nov)

**Tugas yang berkontribusi:** T-43.1, T-23.2, T-25.2, T-69, T-27, T-26, T-70, T-21, T-18, T-29, T-19, T-20.1, T-20.2, T-28, T-72, T-30.1, T-30.2, T-31, T-73

**Kriteria keluar:**
- [ ] Analyzer lengkap: JSON tervalidasi, retry, `evidence_ok`, aturan tinjauan manusia; tes injeksi lulus
- [ ] Baseline TF-IDF (A), IndoBERT (B), LLM zero-shot (C) dan few-shot (D) punya hasil **val**, per kelas dan per tag gaya
- [ ] Prompt terbaik dan contoh few-shot dipilih dari train/val saja; ambang keyakinan dipilih dari val (ADR-007)
- [ ] Perbandingan penyedia, biaya, dan latensi tersedia; recall penyamaran pada data nyata terukur dan dicatat
- [ ] Tidak ada skrip yang membuka test tanpa `--final` (tes membuktikan)

### M4 — Fitur lengkap terintegrasi (target akhir minggu 8, 23-29 Nov)

**Tugas yang berkontribusi:** T-41.3, T-42.1, T-42.2, T-67, T-38.2, T-66, T-34.1, T-34.2, T-36.1, T-71, T-36.2, T-35.1, T-35.2, T-47.1, T-47.2, T-47.3, T-48.1, T-48.2, T-76.2

**Kriteria keluar:**
- [ ] Semua kebutuhan Must/Should di `docs/02` terpenuhi (lihat tabel keterlacakan di `docs/14 §7`)
- [ ] Pipeline lengkap (embedding, duplikat, draf balasan, fallback) terintegrasi; kasus sensitif tanpa draf otomatis
- [ ] Frontend lengkap terintegrasi dengan API nyata: kirim, status, login, inbox, detail (koreksi, balasan), dashboard
- [ ] Keputusan sinkron/background tercatat dengan angka latensi (T-66)
- [ ] Fitur Opsional yang tidak sempat dikerjakan **dicatat sebagai keterbatasan**, bukan disembunyikan

### M5 — Evaluasi akhir dan analisis selesai (target akhir minggu 9, 30 Nov-6 Des)

**Tugas yang berkontribusi:** T-32.1, T-32.2, T-32.3, T-33, T-37

**Kriteria keluar:**
- [ ] Konfigurasi dibekukan (ADR ditandatangani bertiga) sebelum evaluasi akhir
- [ ] Evaluasi akhir pada test dijalankan **satu kali per konfigurasi beku** dengan `--final`; hash test tercatat
- [ ] Variasi LLM 3 kali dilaporkan (rata-rata dan sebaran); IndoBERT multi-seed
- [ ] `docs/error_analysis.md` berisi 30-50 kasus dengan pengelompokan penyebab dan contoh
- [ ] Penilaian manusia atas ringkasan dan balasan selesai (jika T-37 tidak dipotong)

### M6 — Release candidate (siap demo) (target akhir minggu 9, 30 Nov-6 Des)

**Tugas yang berkontribusi:** T-43.2, T-68, T-77, T-49, T-79, T-50, T-51, T-81, T-52, T-82, T-83, T-84

**Kriteria keluar:**
- [ ] 8 skenario uji ujung ke ujung (`docs/11 §6`) lulus atau keterbatasannya tercatat jujur
- [ ] Pemeriksaan keamanan (`/cek-keamanan`) tanpa temuan Kritis/Penting terbuka; riwayat Git bersih dari kunci
- [ ] Rate limit, batas harian LLM, CORS, header keamanan, validasi input aktif dan teruji
- [ ] Uji responsif 375px dan aksesibilitas dasar lolos
- [ ] README bisa diikuti dari nol oleh orang di luar tim; tag `v1.0-demo`
- [ ] Dokumentasi kontrak sinkron dengan kode (T-82); paket reproduksi eksperimen jalan (T-83)

### M7 — Final: laporan, presentasi, pengumpulan (target akhir minggu 10, 7-13 Des)

**Tugas yang berkontribusi:** T-53.1, T-53.2, T-53.3, T-53.4, T-86, T-54.1, T-54.2, T-54.3, T-54.4, T-54.5, T-54.6, T-54.7, T-55.1, T-55.2

**Kriteria keluar:**
- [ ] Laporan final: semua angka dari `experiments/results/`, sitasi terverifikasi, klaim sesuai `docs/17 §6`
- [ ] Slide/video siap; demo dilatih ≥ 2 kali termasuk skenario internet mati; rekaman cadangan ada
- [ ] Pengumpulan terkonfirmasi; cadangan repo dan dokumen dibuat

## 2. Definition of Ready dan Done

### Siap dikerjakan (Definition of Ready)
- Semua dependensi berstatus `done` (atau tugas diberi tanda risiko).
- Dokumen di bagian **Baca** sudah dibaca; spesifikasinya tidak ambigu.
- Tidak ada pemicu MERAH (`docs/16 §4`) yang belum disetujui.
- Untuk tugas `Campuran`/`Manusia`: prasyarat dari manusia (kunci API, password DB, data) sudah ada.

### Selesai (Definition of Done) menurut tipe
| Tipe | Syarat selesai |
|---|---|
| Agen | Kriteria 'Selesai jika' terpenuhi; tes ditulis dan lulus (LLM di-mock); diff **dibaca manusia**; dokumen kontrak diperbarui; `PROGRESS.md` diperbarui; tidak ada pelanggaran `AGENTS.md` bagian 3 |
| Campuran | Bagian agen selesai seperti di atas **dan** bagian manusia (menjalankan, memutuskan, mengisi kunci, adjudikasi) selesai dan dicatat |
| Manusia | Hasil tertulis (dokumen/ADR/data) tersimpan di repo atau drive tim; `PROGRESS.md` diperbarui |

## 3. Urutan pemotongan lingkup jika waktu atau kapasitas kurang

Potong dari atas ke bawah. **Evaluasi, penguncian data uji, privasi, dan human-in-the-loop tidak pernah dipotong.**

| Urut | Tugas | Dampak pemotongan | Yang harus diubah |
|---|---|---|---|
| 1 | T-49 halaman evaluasi | Hasil evaluasi hanya di laporan/slide | Hapus rute `/admin/evaluasi` dari `docs/09` |
| 2 | T-81, T-79 (audit dependensi, uji performa) | Tanpa audit dan uji beban formal | Catat sebagai keterbatasan |
| 3 | T-71, T-36.2 (FAQ dan RAG balasan) | Draf balasan tanpa konteks FAQ | FR-26 ditandai tidak dikerjakan di `docs/02` |
| 4 | T-42.2, T-48.2 (API dan halaman cluster) | Keluhan mirip tetap ditandai di detail keluhan; tanpa halaman cluster | FR-38 ditandai tidak dikerjakan |
| 5 | T-73, T-84, T-53.3 (normalisasi slang, rilis dataset, deployment) | Demo lokal saja; tanpa eksperimen E8 | Catat di laporan |
| 6 | T-67 (enkripsi kontak) | Kolom kontak **dinonaktifkan** di UI dan API (mahasiswa tidak bisa mengisi kontak) | Ubah FR-02 dan `docs/09`, `docs/05`; ADR |
| 7 | T-35.1/T-35.2 (evaluasi duplikat) | Deteksi duplikat tetap ada tetapi ambang dipilih tanpa evaluasi formal | Laporkan ambang sebagai 'awal'; hapus RQ4 dari klaim |
| 8 | T-34.x, T-36.1 (fitur duplikat dan draf balasan) | Sistem hanya klasifikasi, ringkasan, prioritas (tanpa mirip/balasan) | Perbarui `docs/01`, `docs/02`, `docs/17`; ubah cerita demo |
| 9 | T-37 (penilaian manusia) | Kualitas ringkasan/balasan tidak dinilai formal | Hapus RQ5 dari klaim |

## 4. Rencana cadangan (contingency)

| Risiko | Pemicu (angka) | Tindakan berurutan |
|---|---|---|
| Data nyata terlalu sedikit | < 75 respons akhir minggu 2; < 150 akhir minggu 3; < 300 akhir minggu 4 | (1) Dorong ulang lewat perwakilan kelas/angkatan lain dan dosen pembimbing; (2) minta tiap anggota membawa target pribadi (misal 40 respons); (3) perpanjang pengumpulan sampai awal minggu 5 dan geser pelabelan; (4) gabungkan kategori yang terlalu sedikit (misal KMH+LNN) dan catat ADR; (5) turunkan target menjadi ≥ 200 dan nyatakan keterbatasan di laporan; (6) jangan menambah data sintetis ke test; data publik hanya sebagai pendukung |
| Kesepakatan pelabel rendah | Kappa prioritas atau sensitif < 0,4 | Perbaiki definisi dan contoh di panduan; labeli ulang baris yang berbeda; jika tetap rendah, sederhanakan prioritas atau laporkan sebagai temuan tentang subjektivitas label |
| Kuota atau biaya API habis | Mencapai ≥ 80% batas harian atau anggaran | Aktifkan cache; kurangi jumlah ulangan; pakai penyedia cadangan/lebih murah; batasi evaluasi ke subset val; tunda eksperimen mahal sampai konfigurasi beku; jangan menaikkan batas tanpa persetujuan |
| Model atau API berubah/mati | Nama model dihentikan atau hasil bergeser drastis | Catat versi dan tanggal; pindah ke penyedia cadangan; jalankan ulang eksperimen kunci pada model baru dan catat; bekukan setelah M3 |
| Fine-tuning IndoBERT lokal gagal atau kendala VRAM | Tidak ada hasil val di akhir minggu 6 | Aktifkan `fp16=True`, perkecil `max_length` (128) atau batch size (16/8), gunakan gradient accumulation; simpan log error; jika tetap gagal, laporkan B sebagai tidak selesai dengan alasan dan fokus pada A, C, D |
| LLM tidak lebih baik dari baseline | Macro-F1 LLM ≤ baseline pada val | Tetap laporkan. Lakukan error analysis; perbaiki prompt (hanya via val); jelaskan temuan. Jangan mengubah data uji atau konfigurasi setelah melihat test |
| Hasil terlalu bagus untuk jadi nyata | Macro-F1 > 0,95 tanpa alasan | Curigai kebocoran/duplikat lintas split; periksa T-63; periksa contoh few-shot dan template; ulangi pembagian jika perlu (catat bahwa test lama telah terpakai) |
| Pipeline terlalu lambat | p95 latensi kirim keluhan > 15 detik | Pindah ke `BackgroundTasks` (T-66); kurangi `max_tokens`; cache; kurangi few-shot; ganti model yang lebih cepat |
| Anggota berhalangan | Satu anggota absen ≥ 1 minggu | Pindahkan tugas Opsional dan Penting dulu; sisanya dibagi sesuai Tipe (Agen lebih mudah dipindah, Manusia butuh konteks); perbarui `PROGRESS.md`; potong lingkup menurut §3 |
| Agen merusak sesuatu atau melanggar aturan | Perubahan di luar lingkup, rahasia terlihat, data uji tersentuh | Hentikan sesi; `git diff` dan batalkan di cabang lokal; jika kunci bocor: cabut dan buat baru; jika data uji tersentuh: catat, nilai dampak, putuskan apakah split uji dibuat ulang; jalankan Prompt 1 lagi |
| Data pribadi lolos penyamaran | Ditemukan pada audit atau T-72 | Hapus baris dari dataset/DB; perbaiki aturan masking + tes; periksa ulang sampel; catat di ADR |
| Deadline dosen berubah | Tanggal baru dari T-04 | Hitung ulang kalender (`docs/14 §4`); geser milestone; jika lebih cepat, potong menurut §3 |
| Demo gagal saat presentasi | Internet/API bermasalah | Gunakan rekaman cadangan dan data seed; mode MockProvider dengan keterangan jelas |

## 5. Ritme tim

| Kapan | Apa | Durasi |
|---|---|---|
| Awal minggu | Sinkronisasi: target minggu ini dari `docs/14 §4`, hambatan, keputusan yang butuh bertiga | 15 menit |
| Pertengahan minggu | Cek hambatan, checkpoint data (minggu 2-4), jam terpakai vs rencana | 15 menit |
| Akhir minggu | Demo kecil hasil ke satu sama lain, merge PR yang siap, perbarui `PROGRESS.md`, tentukan target minggu depan | 30 menit |
| Gerbang milestone | Tinjau kriteria keluar; nyatakan lolos/tidak; catat di `PROGRESS.md` | 30-45 menit |

Aturan:
- **Time-box:** jika sebuah tugas melebihi 2× estimasi jam, berhenti, laporkan, dan pecah atau minta bantuan.
- **PR kecil**; CI hijau wajib; merge sendiri boleh untuk area milik sendiri, perubahan kontrak/area bersama butuh persetujuan bertiga (`docs/19`).
- **Keputusan kontrak** (taksonomi, skema JSON, endpoint, tabel) selalu bertiga dan dicatat sebagai ADR.
- **Catat jam sungguhan** di kolom Catatan `PROGRESS.md` untuk tugas yang selesai, supaya estimasi minggu depan makin akurat.

## 6. Sinyal kesehatan proyek (cek tiap akhir minggu)

| Sinyal | Hijau | Kuning | Merah |
|---|---|---|---|
| Respons data nyata (minggu 2/3/4) | ≥ 75 / 150 / 300 | 60-99% target | < 60% target |
| Tugas Inti minggu ini yang selesai | ≥ 90% | 70-89% | < 70% |
| Jam terpakai vs rencana | ≤ 110% | 110-130% | > 130% |
| CI (sejak T-59) | hijau | sesekali merah | merah > 2 hari |
| Bug kritis terbuka | 0 | 1-2 | ≥ 3 |
| Biaya/kuota API kumulatif | < 60% | 60-80% | > 80% |
| Gerbang milestone | lolos tepat waktu | telat ≤ 3 hari | telat > 3 hari |

Dua indikator Merah atau lebih pada satu minggu = **rapat darurat** dan terapkan `§3` (pemotongan) atau `§4` (cadangan).

## 7. Asumsi dan hal yang belum diketahui

| Hal | Status | Kapan diperbarui |
|---|---|---|
| Tanggal proposal dan deadline akhir | Belum diketahui (asumsi minggu 10) | Setelah T-04 |
| Kapasitas jam per orang | Asumsi 10 jam/minggu | Setelah minggu 1 (ukur jam sungguhan) |
| Kuota dan harga API | Belum diketahui | Setelah T-03 |
| Izin pengumpulan data mahasiswa | Belum diketahui | Setelah T-04 |
| Penyedia dan model LLM utama | Belum ditentukan | Setelah T-03 dan T-31 |
| Deployment publik | Opsional | Keputusan akhir minggu 8 |
