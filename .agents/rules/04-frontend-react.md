# Rule 04 — Frontend React (aktifkan: Glob `frontend/**`)

## Stack dan gaya
- React (Vite), Tailwind CSS, react-router, Recharts, Vitest + Testing Library. ESLint + Prettier.
- Komponen fungsional + hooks. `PascalCase.jsx` untuk komponen, `camelCase.js` untuk util.
- Tidak menambah library UI/state besar tanpa persetujuan di rencana.

## Aturan wajib
- Semua request lewat `src/lib/api.js`. Tidak ada `fetch` tersebar di komponen.
- Tidak ada kunci API atau panggilan langsung ke LLM dari frontend.
- Konstanta kontrak (kategori, status, prioritas, emosi) hanya di `src/lib/constants.js` dan identik dengan `docs/04`/`docs/06`.
- Mahasiswa TIDAK diminta memilih kategori. Satu kotak teks bebas.
- Mahasiswa hanya melihat status dan balasan yang sudah disetujui.
- Kasus sensitif: penanda mencolok di admin, tanpa draf otomatis, pengingat penanganan manual.
- 401 → hapus token, arahkan ke `/admin/login`.
- Setiap daftar/halaman data punya state loading, kosong, dan error.
- Jangan menyimpan teks keluhan di localStorage/sessionStorage.

## UX
- Mobile-first (uji 375px), ukuran sentuh ≥ 44px, kontras cukup, informasi tidak hanya lewat warna.
- Label pada input, `aria-live` untuk status/error, fokus terlihat.
- Teks antarmuka bahasa Indonesia, ramah, tanpa jargon teknis untuk mahasiswa.
- Teks keluhan tidak hilang saat error jaringan.

## Struktur
`src/pages`, `src/components`, `src/lib`, `src/hooks`, `src/styles`. Lihat `docs/09_FRONTEND_SPEC.md` untuk rute dan komponen.

## Tes
Vitest: validasi form, salin tiket, render daftar (kosong/error/berisi), sorotan evidence, proteksi rute admin. Mock fetch; tidak memanggil backend asli.

## Hindari
- Efek visual berat yang memakan waktu; fokus pada fungsi dan keterbacaan.
- Menyalin gaya dari proyek lain yang tidak ada di spesifikasi, kecuali diminta.
