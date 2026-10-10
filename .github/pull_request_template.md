## Tugas
T-xx (judul sub-tugas):

## Ringkasan perubahan
<!-- Apa yang berubah dan kenapa, 2-4 kalimat -->

## Cara menguji
<!-- Perintah dan hasil yang diharapkan -->
- [ ] `pytest -q` (backend) / `npm run test` (frontend) lulus
- Hasil:

## Area yang tersentuh
- [ ] frontend  - [ ] API  - [ ] database/migrasi  - [ ] services NLP/LLM  - [ ] prompts  - [ ] data/ml/experiments  - [ ] docs

## Apakah kontrak berubah? (taksonomi, skema JSON, enum, endpoint, tabel, env inti)
- [ ] Tidak
- [ ] Ya → beri label `kontrak`, dokumen terkait diperbarui di PR ini, ADR dicatat, **disetujui bertiga**

## Yang perlu disesuaikan orang lain
<!-- Tag orangnya dan tuliskan tindakan. Contoh: @haikal skrip eval perlu memakai field baru `evidence_ok` -->

## Setelah merge, yang lain perlu menjalankan
- [ ] `pip install -r backend/requirements.txt`
- [ ] `npm --prefix frontend install`
- [ ] `alembic upgrade head`
- [ ] Menambah variabel di `.env` (sebutkan nama saja, tanpa nilai):

## Checklist keamanan dan aturan
- [ ] Tidak ada kunci API, password, atau `.env` di perubahan
- [ ] Tidak ada teks keluhan asli atau data pribadi (kode, log, tes, dokumen)
- [ ] Tidak menyentuh `data/splits/test_locked/`
- [ ] Angka eksperimen (jika ada) berasal dari `experiments/results/`
- [ ] `docs/PROGRESS.md` diperbarui (baris tugas sendiri)
