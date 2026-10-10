# 17 — Visi dan Ide Inovasi KARMA

Dokumen ini menjelaskan **kenapa** KARMA dibuat dan apa yang membuatnya berbeda, supaya setiap keputusan kecil (UI, prompt, evaluasi, dokumentasi) searah dengan ide besarnya.

## 1. Satu kalimat

> KARMA membaca keluhan mahasiswa **sebagaimana mahasiswa menulisnya** (bahasa sehari-hari, campur-campur, kadang menyindir), lalu mengubahnya menjadi informasi terstruktur yang **bisa diverifikasi admin**, dengan privasi terjaga dan manusia tetap memegang keputusan.

## 2. Masalah nyata

- Admin kampus membaca keluhan satu per satu; yang mendesak tenggelam di antara yang ringan.
- Mahasiswa malas mengisi form kaku. Mereka menulis seperti ngobrol: singkatan, slang, typo, campur Inggris, sindiran, dan sering memuat beberapa masalah sekaligus.
- Sistem klasifikasi sederhana (satu label per teks, kamus kata kunci) gagal di sini.
- Pola tersembunyi: masalah yang dialami banyak orang tidak terlihat karena keluhan tersebar.

## 3. Ide inovasi (nilai pembeda)

| # | Ide | Kenapa bernilai | Bukti di sistem |
|---|---|---|---|
| 1 | **Input bebas tanpa template** | Menurunkan hambatan; keluhan lebih jujur dan lengkap | Satu kotak teks; tidak ada pilihan kategori di sisi mahasiswa |
| 2 | **Ekstraksi multi-isu terstruktur** | Satu pesan = beberapa masalah = beberapa unit penanggung jawab | `issues[]` dengan kategori, detail, entitas |
| 3 | **Keluaran yang dapat diverifikasi** | Mengurangi halusinasi LLM; admin bisa cek cepat | `evidence_span` = kutipan persis; `evidence_ok`; sorotan di UI |
| 4 | **Privasi sebelum AI** | Data pribadi tidak keluar ke API pihak ketiga | `masking.py` wajib, hanya teks tersamar disimpan |
| 5 | **Human-in-the-loop dan jalur sensitif** | Keputusan tetap di manusia; kasus perundungan/pelecehan tidak dibalas mesin | `needs_human_review`, KSJ tanpa balasan otomatis, balasan butuh persetujuan |
| 6 | **Evaluasi per gaya bahasa** | Menunjukkan seberapa tangguh tiap metode pada slang, typo, campur kode, sarkasme | Tag gaya, uji gangguan, tabel metode × tag |
| 7 | **Perbandingan metode yang jujur** | Menjawab "apakah LLM benar-benar lebih baik dari baseline?" | TF-IDF vs IndoBERT vs LLM zero/few-shot, multi-penyedia, biaya dan latensi |
| 8 | **Wawasan lintas keluhan** | Dari tumpukan keluhan menjadi tren | Deteksi keluhan mirip, cluster, grafik tren |

Kontribusi akademis yang realistis: **kumpulan data keluhan berlabel berbahasa Indonesia informal beserta evaluasi ketangguhan beberapa metode terhadap gaya bahasa tidak baku**, plus rancangan sistem yang memperhatikan privasi dan verifikasi.

## 4. Pengguna dan nilai bagi mereka

- **Mahasiswa:** menulis santai, mendapat kode tiket, melihat status; tidak perlu paham struktur birokrasi.
- **Admin:** inbox terurut prioritas, ringkasan, kutipan bukti, saran keluhan mirip, draf balasan yang tinggal disunting.
- **Pengambil keputusan kampus:** tren masalah per kategori dan minggu.
- **Tim (konteks kuliah):** bahan evaluasi NLP yang kuat dan demo yang meyakinkan.

## 5. Prinsip yang menjaga ide ini tetap lurus

1. Jangan memaksa mahasiswa mengikuti format. Kompleksitas ada di sistem, bukan di pengguna.
2. LLM adalah komponen, bukan jawaban. Nilai ada di pipeline, validasi, dan evaluasi.
3. Lebih baik ragu dan menyerahkan ke manusia daripada yakin dan salah.
4. Evaluasi jujur lebih berharga daripada angka bagus.
5. Privasi dan keselamatan tidak dinegosiasikan demi fitur.

## 6. Klaim yang BOLEH dan TIDAK BOLEH dibuat (di UI, laporan, presentasi, dokumentasi)

**Boleh (jika didukung hasil di `experiments/results/`):**
- "Sistem memproses keluhan berbahasa Indonesia informal dan menghasilkan keluaran terstruktur dengan kutipan bukti."
- "Pada data kami, metode X mencapai macro-F1 Y (lihat tabel), dan performanya turun/naik pada gaya Z."
- "Kasus sensitif ditandai untuk ditangani manusia dan tidak dibalas otomatis."
- "Data pribadi disamarkan sebelum dikirim ke penyedia LLM."

**TIDAK boleh:**
1. "Akurat 100%", "tanpa kesalahan", atau jaminan sejenis.
2. "Pertama di Indonesia" / "belum pernah ada" / klaim kebaruan mutlak.
3. "Siap produksi" atau "siap dipakai kampus" (ini prototipe tugas kuliah dengan data terbatas).
4. Menyebut skor dari data sintetis sebagai hasil.
5. Menyiratkan sistem mengambil keputusan akhir atau menggantikan petugas.
6. Menyatakan privasi "terjamin sempurna" (penyamaran berbasis aturan tidak sempurna; jelaskan keterbatasannya).
7. Menggeneralisasi hasil ke semua kampus (data berasal dari satu lingkungan, jumlah terbatas).

## 7. Cerita demo (urutan yang dirancang)

1. Masalah: keluhan menumpuk dan ditulis santai.
2. Mahasiswa menulis keluhan gaul panjang berisi beberapa masalah.
3. Admin melihat: isu terpisah, kutipan bukti tersorot, prioritas dan alasan, keyakinan.
4. Keluhan sensitif ditandai, tanpa balasan otomatis.
5. Dua keluhan mirip dikelompokkan; dashboard menunjukkan tren.
6. Inti NLP: tabel perbandingan metode dan ketangguhan per gaya bahasa, plus contoh kesalahan dan analisisnya.
7. Penutup: keterbatasan dan rencana lanjutan (data lebih banyak, evaluasi lebih luas).

## 8. Diagram konsep (teks)

```
 Mahasiswa menulis bebas
        │
        ▼
 [Penyamaran data pribadi] ──gagal──▶ berhenti, tinjauan manusia
        │
        ▼
 [Analisis LLM → JSON] ──tidak valid/ragu/sensitif──▶ tinjauan manusia
        │ (kutipan bukti, keyakinan)
        ▼
 [Embedding → keluhan mirip → cluster]
        │
        ▼
 [Draf balasan, hanya non-sensitif]
        │
        ▼
 Admin meninjau, mengoreksi, menyetujui ──▶ mahasiswa melihat status/balasan
        │
        └──▶ koreksi admin tercatat (bahan evaluasi dan perbaikan)
```
