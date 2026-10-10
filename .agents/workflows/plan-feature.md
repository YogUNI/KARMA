# Workflow: /rencana-fitur

Input: deskripsi fitur dari pengguna.

1. Baca `AGENTS.md`, `docs/01`, `docs/02`, dan dokumen teknis yang relevan.
2. Cocokkan fitur dengan kebutuhan (`FR-xx`) di `docs/02_REQUIREMENTS.md`. Jika tidak ada, tandai sebagai di luar cakupan dan tanyakan.
3. Tulis rencana:
   - Tujuan dan kriteria penerimaan
   - File yang dibuat/diubah (path lengkap)
   - Langkah berurutan (kecil dan dapat diuji)
   - Tes yang akan ditulis (termasuk kasus gagal)
   - Dampak ke kontrak (skema/endpoint/tabel/enum) dan dokumen yang harus diperbarui
   - Risiko privasi/keamanan
   - Estimasi ukuran (kecil/sedang/besar); jika besar, usulkan pemecahan
4. Daftar pertanyaan terbuka.
5. **Jangan mengubah file apa pun.** Tunggu persetujuan.
