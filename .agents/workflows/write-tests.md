# Workflow: /tulis-tes

Input: modul/fungsi/endpoint yang akan dites.

1. Baca kode target dan bagian dokumen terkait (`docs/11_TESTING_STRATEGY.md` kasus wajib).
2. Tulis tes untuk: kasus normal, kasus batas, kasus gagal, dan aturan kontrak (enum, skema, aturan keamanan).
3. LLM selalu `MockProvider`; DB = PostgreSQL `karma_test` (nama harus berakhiran `_test`, dibersihkan per tes); tidak ada panggilan jaringan eksternal.
4. Jalankan tes dan laporkan: jumlah lulus/gagal, cakupan bila tersedia.
5. Jika tes menemukan bug di kode: laporkan; jangan mengubah kode di luar lingkup tanpa izin.
6. Jangan melemahkan assertion agar lulus.
