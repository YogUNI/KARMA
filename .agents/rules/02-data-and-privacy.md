# Rule 02 — Data, Privasi, Rahasia (aktifkan: Always On)

## Larangan mutlak
- Membaca/mengubah/memakai `data/splits/test_locked/` kecuali skrip dijalankan dengan `--final` dan pengguna memintanya eksplisit pada pesan itu.
- Menulis API key, token, `JWT_SECRET`, kata sandi di mana pun (kode, tes, dokumen, log, contoh). Jangan membuat/membaca/mengubah `.env`. Hanya `.env.example` (tanpa nilai).
- Mengirim teks keluhan MENTAH ke LLM atau API eksternal apa pun. Wajib lewat `services/masking.py`.
- Menyimpan teks asli (sebelum penyamaran). Kolom/tabel untuk itu tidak boleh dibuat.
- Menulis teks keluhan penuh ke log, pesan error, atau `audit_logs`.
- Memasukkan data sintetis (termasuk `data/synthetic/`) ke data uji atau val resmi, atau melaporkan skor dari data sintetis sebagai hasil. Hasil uji asap disimpan di `experiments/smoke/`, bukan `experiments/results/`.
- Memasukkan `data/raw/`, dump database (`*.dump`, `backups/`), cache LLM, bobot model ke Git.

## Aturan data
- Data berlabel dan split tidak boleh memuat NIM, telepon, email, URL, nama orang.
- `source` wajib `real` untuk baris test.
- Contoh few-shot hanya dari `train`. Penyetelan prompt/ambang/hyperparameter hanya dengan `train`/`val`.
- Cek duplikat lintas split sebelum mengklaim skor.
- Data demo (seed) harus sintetis dan dapat direset.

## Jika menemukan pelanggaran
Hentikan, laporkan lokasi dan jenisnya, jangan perbaiki diam-diam di luar lingkup tugas. Jika kunci API terlihat di file: sarankan pencabutan kunci.

## Contoh yang BENAR
- Tes masking memakai NIM palsu seperti `12345678901` yang jelas fiktif.
- Fixture keluhan sintetis di `backend/tests/fixtures/`.

## Contoh yang SALAH
- `GEMINI_API_KEY = "AIza..."` di kode.
- `logger.info(f"keluhan: {text}")`.
- Memilih contoh few-shot dari baris yang ada di `test.csv`.
