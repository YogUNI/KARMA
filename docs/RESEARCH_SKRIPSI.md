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

Sesuai proposal **Tabel 3.8** (`v3.docx`, Bab III) — revisi review 2026-12-06:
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
python -m ml.research.run_m1                  # penuh (train 31.208 / val 6.669 grouped)
python -m ml.research.run_m1 --max-baris 3000 # uji cepat
python -m ml.research.run_m1 --out-dir /tmp/x # folder keluaran lain (dipakai tes)
```

### Hasil terukur (2026-12-06, `experiments/results/research/m1_gridsearch.json`)

Data default riset: `data/splits/grouped/train.csv` (31.208) + `val.csv` (6.669), **keduanya `template_generated`** — sesuai Tabel 3.4 v3 (31.208 / 6.669 / 6.673 = 44.550). Split lama `data/splits/train.csv` (31.185) + `val.csv` (6.682) + `test_locked` (6.683) TIDAK dipakai riset ini; jangan mencampur angkanya.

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
ml/research/m2_indobert.py    # SpekM2 (Tabel 3.9), latih_indobert(), ModelM2, MockModelM2
ml/research/run_scenarios.py  # S1/S2/S3 x seed -> JSON per seed + summary mean±std
backend/tests/test_research_scenarios.py  # 24 tes
```

### Spesifikasi M2 (Tabel 3.9 v3) — ditegakkan di kode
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

## Revisi review user — 3 bug + TAHAP 3 (SELESAI, 2026-12-07)

### Bug 1 — NLL multi-class sejati (`run_scenarios.py`)
`metrik_lengkap()` kini menerima **matriks probabilitas lengkap `proba` (N × 11)**
dan menghitung NLL sejati atas probabilitas kelas target asli:

```
NLL = -mean( log( clip( proba[i, idx(y_true[i])], 1e-12, 1.0 ) ) )
```

- Dulu `-mean(log(conf) * correct)` → prediksi salah dianggap loss 0 (salah matematis).
- `proba_matriks_11(proba_raw, kelas_model)` menyusun matriks N × 11 sesuai urutan
  `TAKSONOMI` (kolom tanpa kelas = 0, TIDAK di-average agar total probabilitas tetap 1).
- `conf_mean` = `proba.max(axis=1).mean()` — konsisten dengan matriks penuh.
- Tes: prediksi salah berkeyakinan tinggi → NLL > 5 (bukan 0).

### Bug 2 — `model=m2` valid di Transformers 5.19.0
- `normalisasi_optimizer("adamw")` → **`"adamw_torch"`** (nilai valid di
  `transformers 5.19.0`; diverifikasi langsung ke `OptimizerNames` di
  `transformers.training_args` — `"adamw"` tidak dikenali).
- `training_arguments_kwargs()` menegakkan kombinasi WAJIB EarlyStoppingCallback:
  `save_strategy="epoch"`, `load_best_model_at_end=True`,
  `metric_for_best_model="macro_f1"`, `greater_is_better=True`,
  `save_total_limit=1`; memakai `eval_strategy` (bukan `evaluation_strategy` yang usang).
- `ModelM2` = wrapper seragam: `.fit()`, `.predict()`, `.predict_proba()`, dan
  **`.predict_logits()`** (logits mentah N × 11 sebelum softmax — dibutuhkan
  Temperature Scaling). `MockModelM2` tetap dipakai untuk unit test tanpa GPU.
- `buat_model("m2", ...)` kini mengembalikan `ModelM2` nyata (bukan
  `RuntimeError` placeholder) → `--model m2` bisa berjalan.

### Bug 3 — `--eval-target` untuk evaluasi domain shift (S1)
- Opsi baru `--eval-target grouped_val|primary_val|both` (default `auto`:
  `grouped_val` bila data primer belum ada, `both` bila sudah).
- Bila `primary_val` diminta tapi belum ada → `DatasetTidakTersedia` (CLI kode 3);
  pada `both`, dilewati dengan catatan.
- Hasil tiap set disimpan di `hasil["evaluasi"][<nama>]["metrik"]`; ini adalah
  ukuran RQ1 (domain shift sintetis → nyata) untuk model S1 latih sintetis.

## TAHAP 3 — S4: Temperature Scaling + Risk–Coverage + ABSTAIN + PPKS Guard (SELESAI)

### Berkas
```
ml/research/s4_selective.py            # T*, Risk–Coverage, τ, pembekuan, predict_with_abstain
backend/tests/test_research_s4.py      # 36 tes (unit, mini fixture, tanpa GPU, tanpa test_locked)
```

### Yang dikunci tes
- **T\*** dioptimasi dari **logits** pada val manusia (`cari_temperature`, grid
  0,2–5,0, meminimalkan NLL sejati). `pastikan_val_manusia()` MENOLAK source
  `template_generated`/`synthetic` (kecuali flag uji khusus). Kalibrasi pada
  template tidak sah untuk overconfidence bahasa manusia.
- **Risk–Coverage**: `kurva_risk_coverage()` (Coverage(τ) = |diterima|/N,
  Risk(τ) = 1 − akurasi diterima); `pilih_tau()` ambang dengan coverage layak &
  risk terendah.
- **Pembekuan** `(model, T*, τ)` → `experiments/results/research/s4_frozen_config.json`
  + `config_hash` SHA-256; `muat_config()` mendeteksi perubahan setelah beku
  (hash mismatch → error, hasil final dianggap batal).
- **`predict_with_abstain()`** — aturan wajib (urutan penting, PPKS dulu):
  - `PPKS` → `predicted_biro="PPKS"` (tetap dilaporkan untuk prioritas Satgas &
    `ppks_recall`) tetapi `action="HUMAN_REVIEW_PPKS"`, `auto_route=False`,
    `needs_human_review=True` berapa pun confidence-nya.
  - non-PPKS & `max(p̂) < τ` → `action="ABSTAIN"`, `auto_route=False`, `needs_human_review=True`.
  - non-PPKS & `max(p̂) ≥ τ` → `action="ROUTE"`, `auto_route=True`, `needs_human_review=False`.
- Semua tes memakai fixture mini; tanpa GPU; tidak menyentuh `test_locked/`.

### Catatan kejujuran
`T*`/`τ` SEMENTARA belum bermakna eksperimen: belum ada data primer manusia
(Gelombang 2 masih berjalan). Setelah data primer siap, jalankan ulang
`cari_temperature` + `pilih_tau` pada `primary_val` lalu bekukan ulang (jangan
pakai angka dari run sintetis).

## Revisi review 2026-12-09 (polish) — Reliability Diagram Guo et al. (2017)

`render_png()` diperbaiki: batang akurasi **dipusatkan di titik tengah bin**
`x = (lo + hi)/2` dengan lebar `1/n_bins` (sebelumnya di rata-rata `conf` dan
lebar `0,9/n_bins`), dan batang gap digambar **hanya sebesar `|conf - acc|`**
(dari `bottom = min(acc, conf)` ke `max(acc, conf)`), bukan sampai 1,0.
Geometri diekstrak ke fungsi murni `geometri_batang()` agar bisa diuji tanpa
matplotlib (`test_geometri_batang_guo_2017`).

## TAHAP 0 — Pipeline Data Primer & Split Anti-Kebocoran (SELESAI)

### Berkas
```
ml/research/pii.py                 # akses masking kanonik backend (satu sumber, via jalur berkas)
ml/research/primary_pipeline.py    # proses_mentah, split_per_responden, tulis_split, kappa
scripts/prepare_primary_dataset.py # CLI persiapan ekspor kuesioner -> data/primary/processed.csv
scripts/split_by_respondent.py     # CLI split -> train/val/test_human_locked + checksum
backend/tests/test_research_primary_pipeline.py  # 16 tes
```

### Yang dikerjakan
- **`proses_mentah()`** menyaring `Q11` non-consent, teks kosong, dan duplikat
  (berdasarkan teks tersamar ternormalisasi); mencatat `n_mentah`,
  `n_non_consent_dibuang`, `n_kosong_dibuang`, `n_duplikat_dibuang`,
  `n_sah_setelah_bersih`.
- **Zero PII**: keluaran hanya `text_masked` (tanpa `text_raw`), identitas
  responden diganti **hash SHA-256 hex-16** `respondent_id` (normalisasi huruf
  kecil — email beda kapitalisasi tetap satu id); kolom identitas mentah tidak
  pernah ditulis. `simpan_teks_mentah=True` hanya untuk alur verifikasi manual
  (berkas harus di-gitignore).
- **Masking kanonik**: `ml/research/pii.py` memuat
  `backend/app/services/masking.py` lewat jalur berkas (tidak menyalin regex,
  tidak mengubah backend) → penyamaran penelitian identik dengan aplikasi.
- **Cohen's Kappa pra-adjudikasi** `label_anotator_1` vs `label_anotator_2`
  (multi-kelas, `kappa = (po-pe)/(1-pe)`) + persentase kesepakatan mentah →
  `experiments/results/research/primary_prepare_summary.json`.
- **`split_per_responden()`**: `GroupShuffleSplit` dua tahap berbasis
  `respondent_id` → train/val/`test_human_locked`; `verifikasi_tanpa_kebocoran()`
  membuktikan ketiga himpunan responden SANGAT terpisah.
- **`tulis_split()`**: menulis `checksum.sha256` (`<sha256>  test.csv`, format
  sama dengan `test_locked`), ringkasan distribusi TANPA teks, dan **menolak
  menimpa** `test_human_locked/test.csv` yang sudah ada kecuali `izinkan_timpa`.
- **Gerbang verifikasi manual**: `manual_pii_checked=False` (kolom hilang di
  treated sebagai belum) → CLI `prepare_primary_dataset.py` keluar kode 4 dan
  split final ditolak, kecuali `--izinkan-belum-verifikasi` (uji/dummy).

### Catatan
- **Pengaman privasi (2026-12-09, revisi akhir):** `data/primary/` dan
  `data/splits/test_human_locked/` masuk `.gitignore` (data respons asli tidak
  pernah ikut ter-commit). `izinkan_belum_verifikasi=True` **hanya mengizinkan
  penulisan** `processed.csv` untuk dicek manusia — kolom `manual_pii_checked`
  tetap `False` dan split final tetap ditolak sampai kolom itu diisi eksplisit.
  `simpan_persiapan()` default menulis ringkasan di samping berkas keluaran;
  CLI produksi meneruskan path `experiments/results/research/`.
- Ekspor XLSX ditolak dengan pesan jelas: `openpyxl` belum terpasang dan tidak
  ditambah tanpa persetujuan (Rule #8). Ekspor CSV dari Google Sheets.
- `data/primary/` dan `data/splits/test_human_locked/` belum ada di repo (dibuat
  saat data Gelombang 2 selesai); CLI menulis ke path default repo (di-gitignore).
- `data/splits/test_locked/` TIDAK PERNAH disentuh.

## Revisi review 2026-12-09 — pengaman + TAHAP 4 & 5 (SELESAI)

### Pengaman hasil review `2e4cbfb`
1. **`ModelM2.fit`**: direktori checkpoint kini `tempfile.mkdtemp(prefix="karma_m2_seed{seed}_")`
   yang unik per seed dan otomatis dihapus setelah `train()` selesai (model terbaik
   sudah ada di memori via `load_best_model_at_end`). Bisa dioverride dengan
   parameter `dir_checkpoint` (mis. untuk menyimpan model).
2. **`run_scenarios.jalankan_seed`**: komentar early stopping diluruskan DAN logika
   diperbaiki — S1 memakai `grouped_val`; S2/S3 memakai `primary_val` (fallback ke
   set evaluasi pertama bila preferensi tidak ada).
3. **`s4_selective.idx_label()`**: label di luar `TAKSONOMI` kini melempar
   `ValueError` (dulu diam-diam fallback ke indeks 0 = BAK — NLL salah hitung).
4. **`s4_selective.putuskan()`**: memvalidasi `proba` = vektor 1D panjang
   `len(TAKSONOMI)` (mencegah indeks kelas tertukar).

## TAHAP 4 — Uji statistik (SELESAI)

### Berkas
```
ml/research/stat_tests.py                # McNemar + paired bootstrap klaster respondent_id
backend/tests/test_research_stat_tests.py  # 14 tes
```

### Yang dikunci tes
- **McNemar** — kontingensi 2×2 (b = A benar & B salah; c = A salah & B benar):
  - chi-square koreksi kontinuitas `(|b−c| − 1)²/(b+c)`, df = 1;
  - exact binomial dua sisi `2·P(X ≤ min(b,c))` dengan `X ~ Binom(b+c, ½)`;
  - otomatis exact bila `b+c ≤ 25`;
  - verifikasi: tabel b=10, c=2 → statistik 49/12 ≈ 4,0833, p_exact ≈ 0,038574
    (cocok hitungan manual); tanpa koreksi → 64/12; tanpa diskordan → p = 1.
- **Paired bootstrap CLUSTER** (`respondent_id`) — sesuai desain 3.7 / Tabel 3.12:
  - seluruh baris satu responden selalu ikut bersamaan (diuji: setiap baris
    klaster g muncul tepat `ganda[g]` kali = frekuensi klaster terpilih);
  - delta Macro-F1, CI 95% persentil, p dua sisi `2·min(P(δ≤0), P(δ≥0))`, α = 0,05;
  - menolak panjang larik tidak cocok; seed identik → hasil identik.
- **`bandingkan()`** = hasil terstruktur `{label_a, label_b, mcnemar, bootstrap}`
  (dipakai untuk S1 vs S3, M1 vs M2, T=1.0 vs T*); `simpan_perbandingan()` ke
  `experiments/results/research/`.

## TAHAP 5 — Metrik PPKS + Reliability Diagram 15 bin (SELESAI)

### Berkas
```
ml/research/reliability.py                    # bin JSON + render PNG hitam-putih
ml/research/run_scenarios.py                  # metrik_ppks di metrik_lengkap + agregasi
backend/tests/test_research_ppks_reliability.py  # 14 tes
```

### Yang dikunci tes
- **Metrik PPKS** (masuk ke laporan tiap set evaluasi):
  `ppks_support`, `ppks_recall` (None bila support=0 — tidak dikarang),
  `ppks_false_negative`, `ppks_fn_rate`,
  `ppks_high_confidence_error_gt_0_90`,
  `ppks_misprediction_directions` (PPKS → biro lain, diurutkan menurun).
  Model yang selalu memprediksi bukan-PPKS → `ppks_recall == 0.0`,
  `ppks_fn_rate == 1.0`. Agregasi multi-seed menambahkan mean ± std
  `ppks_recall`/`ppks_fn_rate` (melewati seed yang tidak punya PPKS) + total
  `ppks_false_negative_total` & `ppks_support_total`.
- **Reliability diagram 15 bin**: data per bin `{bin, lo, hi, count, acc, conf}`
  + `sum_count == N` (dijamin eksplisit), ECE, disimpan ke JSON; `render_png()`
  (matplotlib Agg, hitam-putih: batang akurasi + gap bergaris + garis kalibrasi
  sempurna) menghasilkan PNG sah di `tmp_path`. CLI runner: `--reliability`
  menulis PNG+JSON per seed ke `--out-dir`.

## TAHAP berikutnya (belum dikerjakan)

| Tahap | Isi | Status |
|---|---|---|
| 0 | `prepare_primary_dataset.py`, `split_by_respondent.py` + tes dummy | ✅ selesai (2026-12-09) — menunggu data Gelombang 2 untuk eksekusi nyata |
| 3 | S4: `T*` dari val manusia, Risk–Coverage, `ABSTAIN` + `HUMAN_REVIEW_PPKS` | ✅ selesai (2026-12-07) — menunggu data primer untuk angka eksperimen |
| 4 | McNemar + Paired Bootstrap (cluster `respondent_id`) | ✅ selesai (2026-12-09) |
| 5 | `ppks_recall`, `ppks_false_negative`, reliability diagram 15 bin | ✅ selesai (2026-12-09) |

**Kesiapan pipeline skripsi: TAHAP 0–5 SELESAI SEMUA** (kode + tes). Yang tersisa
bukan pekerjaan kode: (a) data kuesioner Gelombang 2 + anotasi ganda, (b) eksekusi
nyata `prepare_primary_dataset.py` → `split_by_respondent.py`, (c) pelatihan M2 di
GPU dengan data riil, (d) kalibrasi S4 & uji statistik pada `primary_val`/test manusia.


## Audit sinkronisasi v3.docx (Bab III) — 2026-12-09

Referensi resmi sekarang **Tabel 3.4–3.12** (`docs/PROPOSAL_SEMPRO_..._v3.docx`).
Perubahan yang menyertainya:

### 1. Ekspor Google Form Gelombang 2 (Tabel 3.5 & 3.6)
- `_deteksi_alias()` mencocokkan **header kalimat penuh** (Lampiran 3), bukan
  hanya `Q1`/`Q11`: Saringan Awal, Prodi, Angkatan, Q1, Q2–Q10, Q11, Q12.
- **Dua consent** dipisah: Saringan Awal ("bersedia mengikuti penelitian") dan
  Q11 ("dataset setelah dianonimkan"); keduanya wajib Ya. Nilai opsi penuh
  ("Ya, saya bersedia") diterima lewat `_ya()`.
- Metadata **D2/D3** (Tabel 3.5) dilestarikan: `q2_waktu`, `q3_masih_terjadi`,
  `q4_gangguan`, `q5_dampak`, `q6_urgensi`, `q7_sebaran`, `q8_pelaporan`,
  `q9_upaya_masked`, `q10_info_tambahan_masked`, `q12_saran_masked` — teks bebas
  Q9/Q10/Q12 ikut disamarkan (zero PII: tanpa `text_raw`).
- `respondent_id` jujur soal sumbernya: `identitas` > `timestamp` > `baris`
  (dicatat `ringkasan["respondent_id_source"]`; mode `baris` diberi peringatan
  karena klaster = baris).
- Split: `stratifikasi_kelas=True` mengalokasikan per kelas dominan responden
  sehingga PPKS tidak bersupport 0 di val/test pada N ≈ 300; `dukungan_kelas()`
  melaporkan support 11 kelas per split + peringatan kelas kritis.

### 2. M2 (Tabel 3.9) + ekspor logits
- CLI `run_scenarios.py`: `--lr`, `--batch-size`, `--max-length`, `--epochs`
  (divalidasi `SpekM2`), `--sweep-m2` (8 kombinasi lr × batch × max_length,
  pemilihan pada validation set → `{scenario}_m2_sweep.json`),
  `--save-predictions` (JSONL per baris: `y_true`, `y_pred`, `proba`,
  `logits` mentah, `conf`, `respondent_id`) — jembatan resmi ke S4 & uji statistik.

### 3. Uji H₁–H₃ (Tabel 3.12) & Tabel 3.10
- `stat_tests.py` kini mendukung metrik probabilitas pada paired cluster
  bootstrap: `ece_15bin`, `nll`, `risk` (+`tau`); `bootstrap_ci_metrik()` untuk
  H₁ (himpunan berbeda → CI per himpunan, jujur `berpasangan=False`);
  `route_mask()` + `mcnemar_subset_diterima()` untuk H₃ (McNemar pada subset
  ROUTE); `koreksi_holm()` untuk perbandingan ganda.
- `metrik_lengkap()` memuat **`per_kelas`** (support, precision, recall, f1)
  untuk seluruh 11 biro (Tabel 3.10), dan `agregasi()` merangkumnya
  (`per_kelas_11` mean ± std lintas seed).

### 4. TAHAP 6 — `ml/research/run_final.py` + `error_analysis.py`
- Menolak berjalan tanpa `--final` (`ButuhFlagFinal`); memverifikasi SHA-256
  `test_human_locked/checksum.sha256` dan hash `s4_frozen_config.json`.
- Evaluasi terpisah S1/S2/S3/S4 sekali pakai; mengekspor `final_{S}.json` dan
  `final_summary.json` berisi H₁/H₂/H₃.
- `kandidat_error_analysis()` (Tabel 3.11 #9): pasangan confusion teratas,
  PPKS false negative, high-confidence error > 0,90, indikator multi-topik —
  hanya teks tersamar, tanpa teks mentah.

### Catatan angka split (Tabel 3.4 v3)
| Sumber | Train | Val | Test | Dipakai riset? |
|---|---|---|---|---|
| Korpus sintetis `data/splits/grouped/` | 31.208 | 6.669 | 6.673 | **Ya** (S1/S3 + diagnostik) |
| Split lama `data/splits/` | 31.185 | 6.682 | 6.683 (`test_locked`) | Tidak (dokumen lama saja) |
| Korpus primer manusia | pasca-G2 | pasca-G2 | `test_human_locked` | Ya (S2/S3/S4 + evaluasi final) |
