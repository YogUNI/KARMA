# Workflow: /prompt-versi-baru

Input: tujuan perubahan prompt (satu hal).

1. Salin `prompts/analyze_vN.txt` menjadi `analyze_v(N+1).txt`. Jangan mengubah versi lama.
2. Lakukan SATU perubahan terfokus (misalnya definisi kategori, aturan multi-isu, instruksi sarkasme, format kutipan). Catat perubahan di komentar awal file atau `docs/experiment_log.md`.
3. Jalankan evaluasi pada **val** (bukan test): `python ml/llm_eval/run_llm_eval.py --split val --prompt v(N+1) ...`.
4. Bandingkan macro-F1, % JSON valid, kesalahan baru vs versi sebelumnya (tabel).
5. Catat di log eksperimen (workflow `/catat-eksperimen`).
6. Jangan memilih versi akhir berdasarkan test. Jangan menyentuh `test_locked`.
