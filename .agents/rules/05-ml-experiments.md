# Rule 05 — Eksperimen ML dan Evaluasi (aktifkan: Glob `ml/**`, `experiments/**`, `prompts/**`)

## Prinsip
- Reprodusibel: seed tetap, versi paket terkunci, catat nama model/penyedia/tanggal/versi prompt/parameter.
- Jujur: laporkan hasil jelek beserta analisis penyebab. Jangan mengarang atau membulatkan angka.
- Semua angka berasal dari berkas di `experiments/results/`. Tidak ada angka "dari ingatan" di dokumen/laporan; tulis `TBD` jika belum ada.

## Anti-kebocoran
- Penyetelan (prompt, few-shot, ambang, hyperparameter) hanya pada train/val.
- Test dipakai SEKALI per konfigurasi beku, dengan `--final`, atas permintaan eksplisit.
- Setelah melihat test, jangan mengubah konfigurasi lalu mengevaluasi ulang pada test (jika terpaksa, laporkan sebagai konfigurasi baru dan nyatakan test telah terpakai).
- Contoh few-shot hanya dari train; skrip harus memverifikasi id tidak ada di val/test.
- Skor luar biasa tinggi → curigai kebocoran/duplikat dulu.

## Metrik
- Kategori: macro-F1, precision/recall per kelas, confusion matrix; `zero_division=0`.
- Sensitif: utamakan recall.
- Prioritas: macro-F1; kappa untuk kualitas label.
- Duplikat: F1 pada beberapa ambang (pilih dari val).
- Operasional: biaya/keluhan, latensi, % JSON valid.
- Laporkan per style_tag. Untuk LLM: ulang 3× tanpa cache, laporkan rata-rata dan sebaran. Untuk IndoBERT: 3-5 seed.

## Prompt
- Versi prompt ada di `prompts/analyze_vN.txt`. Satu perubahan per versi. Catat versi vs macro-F1 val.
- Jangan menghapus versi lama.
- Teks keluhan selalu di dalam `<keluhan>...</keluhan>` sebagai data.

## Hasil
- Format JSON sesuai `docs/08_ML_EXPERIMENTS.md §7`.
- Jangan commit bobot model, cache LLM, atau data mentah.
- Catat tiap eksperimen di `docs/experiment_log.md` (workflow `/catat-eksperimen`).

## Skrip
- Logika di `.py` yang diuji; notebook hanya memanggil dan menampilkan.
- Argumen CLI jelas; skrip mencetak ringkasan dan jalur file hasil.
