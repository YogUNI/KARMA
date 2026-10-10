# 09 — Spesifikasi Frontend

Stack: React (Vite), Tailwind CSS, react-router, Recharts, Vitest + Testing Library. Mobile-first. Tidak ada kunci API di frontend. Semua request lewat `src/lib/api.js`.

## 1. Peta halaman

| Rute | Halaman | Akses | Tujuan |
|---|---|---|---|
| `/` | Beranda | Publik | Penjelasan singkat + tombol "Tulis keluhan" + "Cek status" |
| `/kirim` | Formulir keluhan | Publik | FR-01..FR-06 |
| `/sukses` | Sukses kirim | Publik | Tampilkan kode tiket (dari query/state) + tombol salin |
| `/status` | Cek status | Publik | Input kode tiket → status + balasan disetujui |
| `/admin/login` | Login | Publik | Autentikasi admin |
| `/admin` | Dashboard | Admin | Kartu ringkasan + grafik tren |
| `/admin/inbox` | Inbox | Admin | Daftar keluhan + filter |
| `/admin/keluhan/:id` | Detail | Admin | Analisis, koreksi, balasan |
| `/admin/cluster` | Cluster | Admin | Kelompok keluhan mirip |
| `/admin/evaluasi` | Hasil evaluasi (opsional) | Admin | Tabel dari JSON statis |

Rute `/admin/*` dilindungi (redirect ke login jika tidak ada token / 401).

## 2. Komponen kunci

| Komponen | Props utama | Catatan |
|---|---|---|
| `FormKeluhan` | `onSuccess` | textarea, counter, anonim, kontak opsional, validasi 10-3000 |
| `TicketBadge` | `code` | salin ke clipboard + umpan balik |
| `StatusPill` | `status` | warna + teks (jangan hanya warna) |
| `PriorityBadge` | `priority` | Tinggi/Sedang/Rendah |
| `SensitiveFlag` | — | penanda mencolok untuk kasus sensitif |
| `InboxTable` | `items`, `filters`, `onSort` | tabel di desktop, kartu di ponsel |
| `FilterBar` | `value`, `onChange` | status, kategori, prioritas, sensitif, perlu tinjauan, pencarian |
| `ComplaintText` | `text`, `spans` | menyorot `evidence_span` pada teks |
| `IssueList` | `issues` | kategori, detail, entitas, indikator `evidence_ok` |
| `AnalysisPanel` | `analysis` | emosi, sarkasme, prioritas+alasan, keyakinan, model/prompt |
| `SimilarList` | `similar` | skor dan label duplikat/mirip |
| `ReplyEditor` | `reply`, `disabled` | edit draf, tombol setujui; nonaktif untuk sensitif auto-draf |
| `OverrideForm` | `complaint` | koreksi kategori/prioritas/sensitif/status |
| `TrendChart` | `data` | Recharts, garis per kategori |
| `StatCard` | `label`, `value` | ringkasan |
| `EmptyState`, `ErrorState`, `Loading` | | semua daftar punya 3 state ini |

## 3. Perilaku halaman

### `/kirim`
- Textarea besar, placeholder bergaya santai ("Ceritain aja masalahnya, bebas pakai bahasa sehari-hari").
- Counter `n/3000`; tombol kirim nonaktif jika < 10 karakter.
- Checkbox "Kirim anonim" (default tercentang). Kontak hanya muncul jika tidak anonim; opsional.
- Teks privasi: data dipakai untuk tugas kuliah, disamarkan, jangan menulis data pribadi orang lain.
- Saat kirim: loading, cegah klik ganda; error jaringan → pesan ramah + tombol coba lagi (teks tidak hilang).
- Sukses → `/sukses` dengan kode tiket.

### `/status`
- Input kode (huruf besar otomatis). Hasil: status (pill), tanggal, balasan (jika ada). 404 → "Kode tidak ditemukan."

### `/admin/inbox`
- Urutan default: prioritas Tinggi → terbaru. Baris sensitif diberi penanda; baris `needs_human_review` diberi penanda lain.
- Filter dan pencarian tersimpan di query string (bisa dibagikan/refresh).
- Paginasi 20/halaman.

### `/admin/keluhan/:id`
- Kiri/atas: teks tersamar dengan sorotan bukti. Kanan/bawah: analisis, isu, mirip, koreksi, balasan.
- Isu dengan `evidence_ok=false` diberi tanda peringatan ("kutipan tidak cocok").
- Koreksi: simpan → tampilkan "tersimpan"; riwayat koreksi terlihat.
- Balasan: sensitif → tampil peringatan "kasus sensitif: tangani manual", tidak ada draf otomatis; admin boleh menulis manual.
- Tombol setujui meminta konfirmasi.

### `/admin` (dashboard)
- Kartu: total, baru, prioritas tinggi, perlu tinjauan, sensitif.
- Grafik tren 8 minggu per kategori.

## 4. State dan data

- Token JWT: simpan di memori (state/context). Jika perlu bertahan saat refresh, gunakan penyimpanan sesi dengan kesadaran risiko; jangan menyimpan data keluhan di penyimpanan browser.
- Pengambilan data: hook kecil (`useApi`) atau TanStack Query bila ditambahkan (sebutkan di rencana). Tangani loading/error/kosong untuk setiap daftar.
- Respons 401 → hapus token, arahkan ke login.

## 5. Desain

- Mobile-first (uji lebar 375px), lalu tablet/desktop. Bersih dan terbaca; kontras cukup; ukuran sentuh ≥ 44px.
- Informasi tidak bergantung warna saja (ikon/teks pendamping).
- Gaya visual konsisten (satu palet, satu keluarga huruf). Mode gelap opsional, bukan prioritas.
- Tidak memakai library UI berat tanpa persetujuan.
- Teks antarmuka bahasa Indonesia, ramah dan jelas, tanpa jargon teknis untuk mahasiswa.

## 6. Aksesibilitas dasar

Label untuk setiap input, `aria-live` untuk pesan status/error, fokus terlihat, urutan tab logis, tombol berupa `<button>`, tabel punya header.

## 7. Struktur folder

```
frontend/src/
  main.jsx  App.jsx  routes.jsx
  pages/        Home, Kirim, Sukses, Status, AdminLogin, Dashboard, Inbox, Detail, Clusters, Evaluasi
  components/   (lihat tabel komponen)
  lib/          api.js, auth.js, format.js, constants.js (kode kategori, label, warna)
  hooks/        useApi.js, useDebounce.js
  styles/       index.css
```

`constants.js` memuat kode kategori, nama tampilan, status, prioritas, emosi persis seperti kontrak di `04_DATABASE_SCHEMA.md`.

## 8. Tes frontend (Vitest)

Minimal: validasi `FormKeluhan` (panjang), `TicketBadge` (salin), `InboxTable` (render status kosong/error/berisi), `ComplaintText` (sorotan span), proteksi rute admin.

## 9. Mode demo

Sediakan variabel `VITE_DEMO_BANNER=true` untuk menampilkan banner "Mode demo: data contoh". Halaman evaluasi memakai `public/results.json` hasil ekspor `scripts/export_results.py`.
