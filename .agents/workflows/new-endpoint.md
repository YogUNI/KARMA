# Workflow: /endpoint-baru

Input: nama/deskripsi endpoint.

1. Baca `docs/05_API_SPEC.md`, `docs/04_DATABASE_SCHEMA.md`, `docs/10_SECURITY_PRIVACY_ETHICS.md`.
2. Jika endpoint belum ada di spesifikasi: usulkan perubahan spesifikasi (path, metode, akses, request, response, error) dan **tunggu persetujuan** sebelum mengkode.
3. Implementasi: skema Pydantic di `schemas/`, router tipis di `api/`, logika di `services/`.
4. Keamanan: endpoint admin → dependency auth; endpoint publik → rate limit + validasi panjang.
5. Tes: sukses, validasi gagal, tidak terautentikasi, tidak ditemukan, kasus khusus (sensitif).
6. Perbarui `docs/05_API_SPEC.md` dan, bila perlu, `frontend/src/lib/api.js` (diusulkan, bukan diam-diam).
7. Laporkan sesuai format akhir tugas.
