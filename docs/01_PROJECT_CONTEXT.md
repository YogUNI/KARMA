# 01 — Konteks Proyek KARMA

## 1. Ringkasan

KARMA = **K**eluhan **A**kademik dan **R**espons **M**ahasiswa **O**tomatis. Sistem web yang membantu admin kampus memilah keluhan mahasiswa. Mahasiswa menulis bebas dengan bahasa sehari-hari; sistem menghasilkan informasi terstruktur untuk admin.

Judul formal (proposal): *KARMA (Keluhan Akademik dan Respons Mahasiswa Otomatis): Sistem Pengelolaan Keluhan Mahasiswa Berbasis Large Language Model yang Memahami Bahasa Indonesia Sehari-hari.*

## 2. Masalah yang diselesaikan

- Keluhan masuk lewat banyak kanal dan dibaca satu per satu oleh admin → lambat, rawan salah rute.
- Keluhan mendesak tertimbun keluhan ringan.
- Mahasiswa menulis informal (singkatan, slang, typo, campur kode, sindiran) dan sering memuat beberapa masalah dalam satu pesan. Form kaku/pilih-kategori membuat keluhan tidak lengkap; klasifikasi sederhana kesulitan pada teks tidak baku.
- Admin sulit melihat pola: masalah apa yang sedang banyak dialami mahasiswa.

## 3. Apa yang dibangun

1. **Aplikasi web** (React + FastAPI): formulir keluhan bebas (anonim opsional), cek status tiket, dashboard admin.
2. **Pipeline NLP**: penyamaran data pribadi → analisis LLM terstruktur (multi-isu, entitas, emosi, sarkasme, prioritas, sensitif, ringkasan, keyakinan) → deteksi keluhan mirip (embedding) → draf balasan.
3. **Paket eksperimen**: dataset berlabel, baseline TF-IDF, IndoBERT fine-tuning, LLM zero/few-shot, evaluasi per gaya bahasa, uji gangguan, analisis kesalahan.

## 4. Apa yang DINILAI (urutan kepentingan)

1. Dataset berlabel + kualitas pelabelan (kappa) + data uji yang bersih.
2. Perbandingan metode dengan metrik yang benar (macro-F1, per kelas) dan analisis per gaya bahasa.
3. Error analysis yang jujur.
4. Rancangan sistem (privasi, human-in-the-loop, validasi keluaran LLM).
5. Aplikasi demo.

**Implikasi untuk agen:** jika waktu terbatas, korbankan fitur aplikasi, bukan evaluasi. Urutan pemotongan fitur ada di `14_ROADMAP_TASKS.md`.

## 5. Ruang lingkup

**Termasuk:** aplikasi web; bahasa Indonesia sehari-hari termasuk campuran Inggris; keluhan akademik dan layanan kampus; 8 kategori; human-in-the-loop.

**Tidak termasuk:** aplikasi mobile native; bahasa daerah sebagai fokus; melatih LLM dari nol; integrasi dengan sistem akademik kampus sungguhan; pengiriman balasan otomatis tanpa persetujuan admin; penanganan otomatis kasus sensitif; penilaian hukum/disipliner.

## 6. Pengguna

| Peran | Kebutuhan | Catatan |
|---|---|---|
| Mahasiswa | Menulis keluhan bebas, mendapat kode tiket, melihat status/balasan | Tanpa akun. Anonim opsional. Mayoritas lewat ponsel |
| Admin | Melihat keluhan terurut prioritas, ringkasan, keluhan mirip, mengoreksi label, menyetujui balasan | Login per biro UMB (10 biro + Satgas PPKS) dan Super Admin BKP |
| Tim pengembang | Menjalankan eksperimen, mengekspor hasil | Python Lokal & Dedicated GPU Laptop (RTX 4060) |

## 7. Prinsip rancangan

1. **Teks bebas, keluaran terstruktur.**
2. **LLM tidak dipercaya buta:** validasi skema, kutipan bukti (`evidence_span`), skor keyakinan, retry terbatas, jalur tinjauan manusia.
3. **Manusia memegang keputusan.**
4. **Privasi sejak awal** (penyamaran sebelum keluar server; simpan hanya teks tersamar).
5. **Dapat diukur dan direproduksi:** catat model, versi prompt, parameter, seed, tanggal.
6. **Penyedia LLM dapat diganti** lewat konfigurasi.
7. **Kecil dan selesai lebih baik daripada besar dan setengah jadi.**

## 8. Batasan teknis dan non-teknis

- Tim 3 orang, ±10 minggu (5 Okt - pertengahan Des 2026).
- Biaya/kuota API terbatas → cache, batas harian, tier gratis/murah.
- Dataset ultra-masif 11 unit UMB: diekspansi menjadi 44.000+ baris data teranotasi 11 kolom ground truth (minimal 4.000+ per unit) sesuai arahan dosen penguji NLP dan evaluasi tim KARMA untuk pematangan model lokal IndoBERT dan evaluasi zero/few-shot LLM tanpa miss, dikembangkan terfokus satu per satu via Single-Biro Deep Focus Protocol.
- Versi model LLM bisa berubah → catat nama model dan tanggal setiap eksperimen.
- Dosen membebaskan metode; LLM via API boleh.

## 9. Risiko utama

Lihat tabel di `DEVELOPMENT_GUIDE.md` dan `10_SECURITY_PRIVACY_ETHICS.md`. Ringkas: data sedikit, label subjektif, kuota API, kebocoran data uji, kebocoran data pribadi, scope creep.

## 10. Ketentuan komunikasi hasil

- Jangan melebih-lebihkan: LLM tidak akan 100% akurat; laporkan angka dan kegagalannya.
- Hasil yang buruk tetap dilaporkan dengan analisis penyebab.
- Semua angka bersumber dari `experiments/results/`.
