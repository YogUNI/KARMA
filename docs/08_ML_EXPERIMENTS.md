# 08 — Eksperimen ML

Semua angka laporan berasal dari `experiments/results/`. Setiap eksperimen mencatat: tanggal, metode, penyedia+nama model, versi prompt, parameter, seed, file hasil. Gunakan `.agents/workflows/log-experiment.md`.

## 1. Metode yang dibandingkan

| Kode | Metode | Detail |
|---|---|---|
| A | TF-IDF + Logistic Regression / LinearSVC | Kata 1-2 gram dan karakter 3-5 gram; pra-proses khas Indonesia (huruf berulang, kamus slang); OneVsRest multi-label |
| B | IndoBERT fine-tuning | Multi-label BCE; multi-seed (3-5); early stopping pada val |
| C | LLM zero-shot | Instruksi + definisi kategori |
| D | LLM few-shot | + contoh dari train (k = 5-10) |
| E (opsional) | LLM + normalisasi slang | Slang → baku sebelum analisis |

LLM dibandingkan lintas penyedia (Gemini, OpenAI, DeepSeek) dengan prompt identik dan suhu rendah.

## 2. Tugas dan metrik

| Tugas | Metrik utama | Metrik pendukung |
|---|---|---|
| Target Biro (11 Unit UMB) | macro-F1, top-1 accuracy | confusion matrix 11 unit, per-class F1, zero-division=0 |
| Core Subject Extraction | Exact match / ROUGE-L / Evidence Coverage | BLEU, manual audit 1-sentence relevance |
| Kategori (multi-label) | macro-F1 | precision/recall per kelas, micro-F1, confusion matrix (kategori utama) |
| Prioritas | macro-F1 | Cohen's kappa antar-pelabel (kualitas label) |
| Sensitif (`KSJ`) | **recall (target 100%)** | precision, F1, zero false-negative on sexual violence |
| Emosi | macro-F1 | sebaran sentimen per kategori |
| Sarkasme | F1 kelas positif | ketahanan terhadap sindiran fasilitas/layanan |
| Duplikat | F1 | precision, recall pada beberapa ambang cosine similarity |
| Ringkasan, balasan | skor rubrik 1-5 (relevansi, akurasi, kesopanan) | kesepakatan antar-penilai, grounding SOP kampus |
| Operasional | biaya/keluhan, latensi (ms), % JSON valid | cache hit rate, throughput |

Catatan multi-label: gunakan `sklearn.metrics` dengan `average='macro'`, `zero_division=0`, dan laporkan kelas yang tidak muncul di test.

## 3. Daftar eksperimen

| ID | Eksperimen | Menjawab |
|---|---|---|
| E1 | Perbandingan A, B, C, D pada kategori | RQ2 |
| E2 | Skor per tag gaya bahasa untuk semua metode | RQ3 |
| E3 | Uji gangguan: versi gaul/typo dari keluhan formal; ukur perubahan prediksi | Ketangguhan |
| E4 | Jumlah contoh few-shot (0, 3, 5, 10) dan versi prompt | Iterasi prompt |
| E5 | Deteksi duplikat: beberapa model embedding dan ambang | RQ4 |
| E6 | Penilaian manusia atas ringkasan dan balasan (30-50 contoh, ≥ 2 penilai) | RQ5 |
| E7 | Biaya dan latensi per metode/penyedia | Kelayakan |
| E8 (opsional) | Normalisasi slang sebelum analisis | Pengaruh pra-proses |

Pertanyaan penelitian: RQ1 sistem terstruktur, RQ2 LLM vs baseline vs IndoBERT, RQ3 pengaruh gaya bahasa, RQ4 efektivitas embedding untuk duplikat, RQ5 kualitas ringkasan/balasan dan human-in-the-loop.

## 4. Prosedur wajib (anti-kebocoran)

1. Data uji dikunci; hash tercatat.
2. Semua penyetelan (prompt, contoh few-shot, ambang keyakinan, ambang duplikat, hyperparameter) memakai **train/val saja**.
3. Baseline: validasi silang pada train+val untuk memilih hyperparameter.
4. IndoBERT: beberapa seed; laporkan rata-rata ± sebaran.
5. LLM: bekukan prompt, contoh, dan parameter **sebelum** evaluasi akhir; jalankan 3 kali tanpa cache untuk variasi; laporkan rata-rata dan sebaran.
6. Evaluasi akhir pada test: satu kali per konfigurasi beku, dengan `--final`.
7. Setelah melihat test, **dilarang** mengubah konfigurasi lalu mengevaluasi ulang pada test. Jika terpaksa, laporkan sebagai konfigurasi baru dan nyatakan bahwa test telah terpakai.
8. Periksa duplikat lintas split sebelum menyimpulkan skor tinggi.
9. Skor yang "terlalu bagus" → curigai kebocoran sebelum merayakan.

## 5. Uji gangguan (E3)

- Ambil keluhan `formal` di test. Buat varian: (a) slang/singkatan, (b) typo, (c) campur kode. Boleh dibantu aturan sederhana atau LLM, **simpan sebagai set terpisah** `experiments/perturbation/`, jangan menimpa test.
- Ukur: persentase prediksi kategori yang berubah, dan penurunan F1.

## 6. Error analysis (wajib)

1. Kumpulkan 30-50 kesalahan (campuran metode).
2. Kelompokkan penyebab: sarkasme, multi-isu, implisit, istilah lokal, label meragukan, typo berat, kategori batas, halusinasi evidence.
3. Catat contoh representatif per kelompok (teks tersamar, label benar, prediksi, dugaan penyebab, usulan perbaikan).
4. Tulis di `docs/error_analysis.md`.

## 7. Format hasil

`experiments/results/<id>_<metode>_<split>_<tanggal>.json`:
```json
{
  "experiment": "E1",
  "method": "D",
  "provider": "gemini",
  "model_name": "(dari env)",
  "prompt_version": "v3",
  "fewshot_k": 8,
  "split": "val",
  "seed": 42,
  "date": "2026-11-10",
  "metrics": {"macro_f1": 0.0, "per_class": {}},
  "per_style_tag": {},
  "cost_per_item": 0.0,
  "latency_ms_avg": 0,
  "predictions_file": "..."
}
```
Prediksi per baris: `{id, pred_categories, pred_priority, pred_sensitive, confidence}`.

## 8. Skrip dan lokasi

| Skrip | Fungsi |
|---|---|
| `ml/utils/prepare_data.py` | Bersihkan dan samarkan data mentah |
| `ml/utils/kappa.py` | Cohen's kappa antar-pelabel |
| `ml/utils/make_splits.py` | Split stratifikasi + hash test |
| `ml/baseline/run_baseline.py` | Metode A |
| `ml/indobert/train.py` | Metode B (Local GPU RTX 4060 Laptop) |
| `ml/llm_eval/run_llm_eval.py` | Metode C/D/E, `--final` untuk test |
| `ml/eval/metrics.py` | Fungsi metrik (diuji) |
| `ml/eval/report.py` | Tabel/grafik/daftar kesalahan dari hasil |
| `ml/eval/eval_duplicates.py` | E5 |
| `ml/eval/perturb.py` | E3 |

## 9. Penyajian di laporan

Tabel metode × metrik; tabel metode × tag gaya; confusion matrix; grafik biaya vs latensi; kurva macro-F1 vs jumlah few-shot; contoh kesalahan. Semua dihasilkan skrip.

## 10. Hipotesis kerja (untuk diuji, bukan diasumsikan)

1. LLM few-shot lebih tahan terhadap slang/typo daripada TF-IDF.
2. IndoBERT bisa bersaing pada kelas yang datanya banyak, lemah pada kelas langka.
3. Semua metode kesulitan pada sarkasme dan keluhan implisit.
4. Tambahan contoh few-shot membantu sampai titik tertentu.
