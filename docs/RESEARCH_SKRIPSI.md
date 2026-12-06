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

Sesuai proposal **Tabel 4.5** (revisi review 2026-12-06):
- TF-IDF **word n-gram (1,1) DAN (1,2)** — disapu sebagai dimensi grid
- **LinearSVC** dengan `C ∈ {0.1, 1, 10}` × `class_weight ∈ {None, balanced}`
- **`CalibratedClassifierCV(method="sigmoid")`** (Platt scaling)
- Total grid: **2 × 3 × 2 = 12 kombinasi**, semuanya dilaporkan

Default data: `data/splits/grouped/{train,val}.csv` dengan kolom `family` sebagai
`groups` → **`StratifiedGroupKFold`**, sehingga satu keluarga template tidak pernah
terbelah antara fold latih dan fold uji.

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

Konfigurasi terpilih (tie-break deterministik: ngram sempit → C kecil → cw None):
`ngram=(1,1)`, `C=0.1`, `cw=None`. Rentang CV macro-F1 seluruh 12 kombinasi:
**0,999968 – 1,000000**. Val: akurasi **0,99985**, macro-F1 **0,999846**,
ECE(15 bin) **0,0034**.

Tersimpan: `experiments/results/research/m1_grouped_gridsearch.json`
(12 kombinasi + provenance + strategi CV + jumlah keluarga template).

### Temuan penting (jujur, wajib masuk naskah)

**Grid hyperparameter tidak bisa membedakan konfigurasi pada korpus template** — kedua
belas kombinasi mencapai ~1,00, **bahkan setelah memakai `StratifiedGroupKFold`
dengan 2.690 keluarga template**. Ini memperkuat temuan audit E-16: kebocoran split
bukan satu-satunya penyebab plafon; korpus template memang terlalu mudah karena
keluarga template yang berbeda tetap berbagi kosakata biro. Konsekuensi metodologis:

1. Pemilihan konfigurasi terbaik pada data template **tidak informatif**; tie-break
   deterministik (C terkecil, `class_weight=None`) dipakai agar hasil reproducible.
2. Angka di atas **hanya sah untuk rezim in-distribution sintetis**. Klaim performa
   dunia nyata wajib menunggu data primer (TAHAP 0) dan diukur lewat S1 vs S2 vs S3.
3. Karena semua konfigurasi setara di template, pemilihan hyperparameter final
   **harus diulang pada data manusia** saat tersedia.

## TAHAP 2 — Runner multi-seed S1/S2/S3 (SELESAI)

### Berkas
```
ml/research/m2_indobert.py    # SpekM2 (Tabel 4.6), latih_indobert(), MockModelM2
ml/research/run_scenarios.py  # S1/S2/S3 x seed -> JSON per seed + summary mean±std
backend/tests/test_research_scenarios.py  # 24 tes
```

### Spesifikasi M2 (Tabel 4.6) — ditegakkan di kode
| Parameter | Nilai | Penegakan |
|---|---|---|
| Model | `indobenchmark/indobert-base-p1` | `MODEL_NAME_DEFAULT` |
| LR | `{2e-5, 3e-5}` | `__post_init__` menolak nilai lain |
| Batch | `{16, 8}` | idem |
| Max length | `{128, 256}` | idem |
| Epoch | 3–5 | idem |
| Early stopping patience | 2 | idem |
| Optimizer | AdamW | idem |
| Precision | FP16 | dicatat di `to_dict()["mixed_precision"]` |
| Grid | 8 kombinasi (2×2×2) x seed | `semua_kombinasi_spek()` |

### Perintah
```bash
python -m ml.research.run_scenarios --scenario S1 --model m1 --seeds 42,123,2024
python -m ml.research.run_scenarios --scenario S1 --model m1 --dry-run
python -m ml.research.run_scenarios --scenario S2 --model m1   # akan MENOLAK (data primer belum ada)
```

### Perilaku yang dikunci tes
- **S1** default `data/splits/grouped/`, meneruskan `family` sebagai `groups`.
- **S2 & S3 menolak** dengan `DatasetTidakTersedia` + pesan yang menyebut
  `prepare_primary_dataset.py` bila data primer manusia belum ada (CLI keluar kode 3).
- **Output**: `{scenario}_{model}_seed{seed}.json` per seed +
  `{scenario}_{model}_summary.json` berisi `mean ± std` untuk Macro-F1, Accuracy,
  ECE 15 bin, NLL, dan **confusion matrix 11×11** (dijumlahkan lintas seed, bukan dirata-rata).
- **M3 (IndoBERTweet)** slot tersedia, melempar `NotImplementedError` yang jelas
  (opsional di proposal).
- Tanpa `torch`/`transformers`, `latih_indobert()` melempar `RuntimeError` yang
  menyebut dependensinya — tidak pernah diam-diam memakai model lain.

## TAHAP berikutnya (belum dikerjakan)

| Tahap | Isi | Status |
|---|---|---|
| 0 | `prepare_primary_dataset.py`, `split_by_respondent.py` + tes dummy | ⏳ skrip boleh dibuat lebih dulu (data Gelombang 2 masih berjalan) |
| 3 | S4: `T*` dari val manusia, Risk–Coverage, `ABSTAIN` + `HUMAN_REVIEW_PPKS` | belum |
| 4 | McNemar + Paired Bootstrap (cluster `respondent_id`) | belum |
| 5 | `ppks_recall`, `ppks_false_negative`, reliability diagram 15 bin | belum |
