# Modul Penelitian Skripsi — `ml/research/`

> **Isolasi wajib** (keputusan pemilik repo, 2026-12-06). Seluruh kode eksperimen
> skripsi berada di `ml/research/` dan **seluruh keluarannya** ditulis ke
> `experiments/results/research/`. Modul ini tidak mengimpor `ml/eval/*` maupun
> `ml/calibration/*`, sehingga aplikasi KARMA dan 559 tes existing tidak tersentuh.

Penelitian: *Mitigasi Domain Shift Sintetis-ke-Nyata dan Overconfidence pada
Klasifikasi Keluhan Mahasiswa Berbahasa Informal Menggunakan Fine-Tuned IndoBERT*
(Yoga Gusti Rachmadi, NIM 41524010010).

## Aturan yang ditegakkan di kode

| Aturan | Implementasi |
|---|---|
| Data uji dikunci | `common.assert_bukan_data_terkunci()` — menolak `test_locked/` dan `test_human_locked/` tanpa izin eksplisit (`DataTerkunciError`) |
| Pisahkan sintetis vs nyata | setiap artefak JSON memuat `_provenance.sumber_data.profil_*` + catatan bahwa skor template ≠ dunia nyata |
| Anti-kebocoran fitur | TF-IDF di-fit **hanya** pada data latih (per fold); pemilihan hyperparameter via CV di train; test tidak pernah dipakai memilih |
| Jangan menjalankan training mahal di tes | semua unit test memakai dataset mini di memori / `tmp_path` |

## TAHAP 1 — M1 baseline (SELESAI)

Sesuai proposal §Desain Eksperimen:
- TF-IDF **word n-gram (1,1)–(1,2)**
- **LinearSVC** dengan `C ∈ {0.1, 1, 10}` × `class_weight ∈ {None, balanced}`
- **`CalibratedClassifierCV(method="sigmoid")`** (Platt scaling)

### Berkas
```
ml/research/common.py       # penjaga data terkunci, ECE 15 bin, high-conf error, profil sumber
ml/research/m1_baseline.py  # KonfigM1, sapu_grid (6 kombinasi), ModelM1 terkalibrasi
ml/research/run_m1.py       # CLI: sapu grid -> pilih via CV -> latih final -> lapor
backend/tests/test_research_m1.py  # 22 tes
```

### Perintah
```bash
python -m ml.research.run_m1 --dry-run        # validasi data & grid
python -m ml.research.run_m1                  # penuh (train 31.185 / val 6.682)
python -m ml.research.run_m1 --max-baris 3000 # uji cepat
python -m ml.research.run_m1 --out-dir /tmp/x # folder keluaran lain (dipakai tes)
```

### Hasil terukur (2026-12-06, `experiments/results/research/m1_gridsearch.json`)

Data: `data/splits/train.csv` (31.185) + `val.csv` (6.682), **keduanya `template_generated`**.

| Konfigurasi | CV macro-F1 |
|---|---|
| C=0.1, cw=none | **1,000000** |
| C=0.1, cw=balanced | 1,000000 |
| C=1, cw=none | 0,999968 |
| C=1, cw=balanced | 0,999968 |
| C=10, cw=none | 0,999968 |
| C=10, cw=balanced | 0,999968 |

Val: akurasi **0,99985**, macro-F1 **0,99985**, ECE(15 bin) **0,0026**, high-confidence error (>0,90) **0**.

### Temuan penting (jujur, wajib masuk naskah)

**Grid hyperparameter tidak bisa membedakan konfigurasi pada korpus template** — keenam
kombinasi mencapai ~1,00. Ini bukan keberhasilan model, melainkan bukti bahwa tugas
sintetis terlalu mudah. Konsekuensi metodologis:

1. Pemilihan konfigurasi terbaik pada data template **tidak informatif**; tie-break
   deterministik (C terkecil, `class_weight=None`) dipakai agar hasil reproducible.
2. Angka di atas **hanya sah untuk rezim in-distribution sintetis**. Klaim performa
   dunia nyata wajib menunggu data primer (TAHAP 0) dan diukur lewat S1 vs S2 vs S3.
3. Karena semua konfigurasi setara di template, pemilihan hyperparameter final
   **harus diulang pada data manusia** saat tersedia.

## TAHAP berikutnya (belum dikerjakan)

| Tahap | Isi | Status |
|---|---|---|
| 0 | `prepare_primary_dataset.py`, `split_by_respondent.py` + tes dummy | ⏳ menunggu (skrip boleh dibuat lebih dulu) |
| 2 | Runner multi-seed S1/S2/S3 (3 seed) + agregator `mean ± std` | belum |
| 3 | S4: `T*` dari val manusia, Risk–Coverage, `ABSTAIN` + `HUMAN_REVIEW_PPKS` | belum |
| 4 | McNemar + Paired Bootstrap (cluster `respondent_id`) | belum |
| 5 | `ppks_recall`, `ppks_false_negative`, reliability diagram 15 bin | belum |
