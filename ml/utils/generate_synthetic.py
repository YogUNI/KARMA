"""Generator dataset SINTETIS KARMA (bahasa Indonesia sehari-hari).

PENTING:
- Data ini sintetis (dibuat dari template + augmentasi). BUKAN data mahasiswa asli.
- Hanya untuk: smoke test pipeline, pengembangan awal, seed demo, uji masking, uji duplikat.
- JANGAN dipakai sebagai data uji (test) atau untuk melaporkan skor akhir.
- Semua baris source='synthetic'. Teks sudah "tersamar" (dosen = DOSEN_n).

Pemakaian:
    python ml/utils/generate_synthetic.py --n 4000 --seed 42 --out data/synthetic
"""
import argparse
import csv
import json
import os
import random
import re
from collections import Counter

# --------------------------------------------------------------------------------------
# Slot
# --------------------------------------------------------------------------------------
MATKUL = ["Basis Data", "Struktur Data", "Kalkulus", "Pemrograman Web", "Jaringan Komputer",
          "Statistika", "Aljabar Linear", "Sistem Operasi", "Pemrograman Berorientasi Objek",
          "Kecerdasan Buatan", "Rekayasa Perangkat Lunak", "Matematika Diskrit", "Etika Profesi",
          "Bahasa Inggris", "Algoritma dan Pemrograman", "Interaksi Manusia dan Komputer",
          "Machine Learning", "Keamanan Informasi", "Analisis Sistem", "Pemrograman Mobile"]
WAKTU = ["2 minggu", "3 minggu", "1 bulan", "seminggu", "hampir 2 bulan", "4 hari", "10 hari"]
UJIAN = ["UTS", "UAS", "tugas besar", "kuis", "praktikum"]
RUANG = ["ruang 3.2", "ruang 4.1", "lab 2", "kelas B-204", "ruang 2.5", "aula gedung A"]
UNIT = ["BAAK", "bagian akademik", "TU fakultas", "admin prodi", "bagian keuangan", "layanan IT",
        "perpustakaan"]
GEDUNG = ["gedung A", "gedung B", "gedung C", "gedung D"]
HARI = ["1", "2", "3", "5"]
NTUGAS = ["4", "5", "6"]
ORMAWA = ["HIMA", "BEM", "UKM Fotografi", "UKM Basket", "UKM Musik"]
BEASISWA = ["KIP-K", "beasiswa prestasi", "beasiswa yayasan", "beasiswa unggulan"]
ROLE = ["oknum staf", "salah satu senior", "oknum di lingkungan kampus", "oknum pengajar"]

EMO_RANK = {"marah": 5, "frustrasi": 4, "cemas": 3, "kecewa": 2, "berharap": 1, "netral": 0}
PRIO_RANK = {"Rendah": 0, "Sedang": 1, "Tinggi": 2}
CAT_WEIGHTS = {"AKD": 18, "DSN": 18, "FAS": 16, "KEU": 12, "ADM": 15, "KMH": 8, "KSJ": 6, "LNN": 7}


def I(iid, cat, detail, prio, emo, forms, sarc=None, impl=None):
    return dict(id=iid, cat=cat, detail=detail, prio=prio, emo=emo, forms=forms,
                sarc=sarc or [], impl=impl or [])


# --------------------------------------------------------------------------------------
# Daftar isu (kontrak label ada di docs/07_DATA_AND_LABELING.md)
# Aturan: keselamatan fisik akibat FASILITAS (lampu tangga mati) = FAS + Tinggi, sensitive=false.
#         ancaman/pelecehan/perundungan oleh ORANG = KSJ + sensitive=true.
#         dosen kasar/ngomel = DSN (bukan KSJ); dipermalukan berulang/diskriminasi = KSJ.
# --------------------------------------------------------------------------------------
ISSUES = [
    # ---------------- AKD ----------------
    I("akd_nilai_belum_keluar", "AKD", "nilai {ujian} {matkul} belum keluar selama {waktu}", "Sedang", "kecewa", [
        "Nilai {ujian} mata kuliah {matkul} belum keluar sampai sekarang, sudah {waktu} sejak ujian.",
        "Mengapa nilai {ujian} {matkul} belum diinput juga? Sudah {waktu} berlalu.",
        "Nilai {ujian} {matkul} tidak muncul-muncul di portal, sudah {waktu}.",
        "Mohon kejelasan soal nilai {matkul}, belum ada kabar {waktu} setelah {ujian}.",
    ], sarc=["Makasih ya kampus, nilai {matkul} belum keluar juga, lumayan buat latihan sabar."],
        impl=["Tiap hari saya refresh portal menunggu nilai {matkul}, hasilnya tetap kosong sudah {waktu}."]),
    I("akd_nilai_salah", "AKD", "nilai {matkul} salah input", "Tinggi", "frustrasi", [
        "Nilai {matkul} saya di portal tertulis E padahal saya mengikuti UAS dan mengumpulkan semua tugas.",
        "Nilai akhir {matkul} saya turun drastis dan sepertinya ada kesalahan input, tidak sesuai nilai UTS dan tugas saya.",
        "Di transkrip nilai {matkul} saya D, padahal nilai komponennya lumayan semua. Mohon dicek ulang.",
    ]),
    I("akd_krs_error", "AKD", "KRS tidak bisa diisi, batas {hari} hari lagi", "Tinggi", "cemas", [
        "Saya tidak bisa mengisi KRS karena sistem terus menolak, padahal batas pengisian tinggal {hari} hari lagi.",
        "KRS saya error terus, katanya kuota penuh padahal {matkul} itu matkul wajib. Batasnya {hari} hari lagi.",
        "Mata kuliah {matkul} tidak muncul di pilihan KRS dan masa pengisian tinggal {hari} hari.",
    ], sarc=["SIAKAD memang selalu bisa diandalkan, buat error tepat saat masa KRS tinggal {hari} hari."],
        impl=["Dari pagi saya mencoba masuk ke menu KRS berkali-kali dan selalu muncul pesan gagal, sementara batasnya {hari} hari lagi."]),
    I("akd_jadwal_bentrok", "AKD", "jadwal {matkul} bentrok dengan {matkul2}", "Sedang", "frustrasi", [
        "Jadwal {matkul} bentrok dengan {matkul2} di hari dan jam yang sama.",
        "Saya tidak bisa mengikuti keduanya karena kuliah {matkul} dan {matkul2} jadwalnya bertabrakan.",
        "Kenapa jadwal {matkul} dan {matkul2} dijadwalkan bersamaan? Kami harus memilih salah satu.",
    ]),
    I("akd_ujian_mendadak", "AKD", "jadwal ujian {matkul} diubah mendadak", "Sedang", "kecewa", [
        "Jadwal ujian {matkul} diubah mendadak dan informasinya baru diberikan {hari} hari sebelumnya.",
        "Ujian {matkul} dimajukan tanpa pemberitahuan yang layak, kami hanya tahu {hari} hari sebelumnya.",
    ], sarc=["Mantap banget jadwal ujian {matkul} dimajuin mendadak, belajar emang nggak perlu persiapan."]),
    I("akd_susulan_ditolak", "AKD", "ujian susulan {matkul} ditolak meski ada surat dokter", "Tinggi", "marah", [
        "Saya sakit saat UAS {matkul} dan sudah membawa surat dokter, tetapi ujian susulan saya ditolak.",
        "Permohonan ujian susulan {matkul} saya ditolak padahal surat keterangan sakit sudah saya lampirkan.",
    ]),
    I("akd_info_kurikulum", "AKD", "informasi syarat skripsi dan SKS tidak jelas", "Rendah", "kecewa", [
        "Informasi syarat skripsi dan jumlah SKS minimal tidak jelas, setiap orang menjawab berbeda.",
        "Saya bingung syarat mengambil skripsi, jawaban dari tiap bagian selalu berbeda-beda.",
    ]),
    # ---------------- DSN ----------------
    I("dsn_jarang_masuk", "DSN", "{dosen} tidak masuk mengajar {matkul} selama {waktu}", "Sedang", "kecewa", [
        "{Dosen} sudah {waktu} tidak masuk mengajar {matkul} tanpa pemberitahuan.",
        "Kuliah {matkul} dengan {dosen} sering kosong, sudah {waktu} tidak ada pertemuan.",
        "{Dosen} jarang hadir di kelas {matkul}, sudah {waktu} kami hanya menerima tugas lewat grup.",
    ], sarc=["Mantap {dosen} rajin banget masuknya, {waktu} nggak kelihatan di kelas {matkul}."],
        impl=["Sudah {waktu} kami duduk menunggu di kelas {matkul}, tiap minggu hanya dikabari bahwa dosen berhalangan."]),
    I("dsn_telat", "DSN", "{dosen} sering terlambat sampai 1 jam", "Rendah", "frustrasi", [
        "{Dosen} sering terlambat sampai satu jam sehingga waktu kuliah {matkul} terpotong terus.",
        "Kuliah {matkul} hampir selalu mulai telat karena {dosen} datang belakangan.",
    ], impl=["Kuliah {matkul} jam 8, tapi biasanya baru mulai jam 9 lewat, jadi materinya selalu dikebut."]),
    I("dsn_materi_tidak_jelas", "DSN", "cara mengajar {dosen} di {matkul} sulit dipahami", "Sedang", "kecewa", [
        "Cara mengajar {dosen} di {matkul} sulit dipahami, slide hanya dibaca tanpa penjelasan.",
        "Materi {matkul} dari {dosen} tidak terstruktur dan kami kesulitan mengikuti.",
        "Penjelasan {dosen} di kelas {matkul} terlalu cepat dan jarang ada contoh.",
    ],
        impl=["Hampir seluruh kelas {matkul} mengandalkan YouTube untuk mengerti materi karena penjelasan di kelas sulit diikuti."]),
    I("dsn_tugas_berlebihan", "DSN", "{n} tugas {matkul} dalam seminggu", "Sedang", "frustrasi", [
        "Tugas {matkul} menumpuk, ada {n} tugas dalam seminggu dengan tenggat yang berdekatan.",
        "Beban tugas {matkul} berlebihan, {n} tugas sekaligus dan semuanya harus dikumpulkan minggu ini.",
    ], sarc=["Senang banget tugas {matkul} {n} biji seminggu, tidur memang cuma buat orang lemah."],
        impl=["Minggu ini saya tidur tidak teratur karena harus menyelesaikan {n} tugas {matkul} yang tenggatnya hampir bersamaan."]),
    I("dsn_penilaian_tidak_adil", "DSN", "penilaian {dosen} di {matkul} terasa tidak adil", "Sedang", "marah", [
        "Penilaian {dosen} di {matkul} terasa tidak adil, jawaban hampir sama tetapi nilainya berbeda jauh.",
        "Kriteria nilai {matkul} dari {dosen} tidak transparan, kami tidak tahu dasar pemberian nilainya.",
    ]),
    I("dsn_sulit_dihubungi", "DSN", "{dosen} sulit dihubungi untuk bimbingan", "Rendah", "frustrasi", [
        "{Dosen} sulit dihubungi untuk bimbingan, pesan hanya dibaca tanpa dibalas.",
        "Saya sudah beberapa kali menghubungi {dosen} untuk konsultasi {matkul} tetapi tidak pernah dibalas.",
    ],
        impl=["Pesan saya ke {dosen} soal konsultasi {matkul} sudah centang biru berhari-hari tanpa balasan."]),
    I("dsn_nada_kasar", "DSN", "{dosen} sering berbicara kasar di kelas", "Sedang", "marah", [
        "{Dosen} sering berbicara dengan nada kasar di kelas {matkul} sehingga mahasiswa jadi takut bertanya.",
        "Cara {dosen} menegur mahasiswa di kelas {matkul} terlalu keras dan membuat suasana tidak nyaman.",
    ]),
    I("dsn_bimbingan_lambat", "DSN", "revisi skripsi belum dikoreksi {dosen} selama {waktu}", "Tinggi", "cemas", [
        "Revisi skripsi saya sudah {waktu} belum dikoreksi {dosen}, padahal batas pendaftaran sidang tinggal {hari} minggu lagi.",
        "Draf skripsi saya belum ditanggapi {dosen} selama {waktu} dan saya khawatir tidak sempat sidang semester ini.",
    ]),
    # ---------------- FAS ----------------
    I("fas_wifi_lemot", "FAS", "wifi kampus lambat", "Sedang", "frustrasi", [
        "Wifi kampus sangat lambat, membuka e-learning saja sulit.",
        "Koneksi internet di {gedung} sering putus sehingga kami tidak bisa mengikuti kuis daring.",
        "Wifi di {gedung} lemot sekali, mengunggah tugas sampai berkali-kali gagal.",
    ], sarc=["Wah keren banget wifi kampus, buka satu halaman bisa sambil makan siang dulu."],
        impl=["Setiap ada kuis online saya harus pindah ke warung depan kampus supaya sinyalnya kuat."]),
    I("fas_ac_rusak", "FAS", "AC di {ruang} mati selama {waktu}", "Sedang", "frustrasi", [
        "AC di {ruang} mati sudah {waktu} sehingga kelas sangat panas dan sulit berkonsentrasi.",
        "Pendingin ruangan di {ruang} rusak sejak {waktu} lalu dan belum diperbaiki.",
    ], sarc=["Enak banget kelas di {ruang}, gratis sauna tiap hari karena AC mati."],
        impl=["Di {ruang} kami kipas-kipasan pakai modul sepanjang kuliah karena ruangannya pengap."]),
    I("fas_proyektor", "FAS", "proyektor di {ruang} rusak", "Sedang", "kecewa", [
        "Proyektor di {ruang} rusak sehingga perkuliahan {matkul} terganggu.",
        "Proyektor di {ruang} tidak berfungsi, dosen harus menjelaskan tanpa slide.",
    ]),
    I("fas_komputer_lab", "FAS", "komputer di {ruang} lambat dan tidak cukup", "Sedang", "frustrasi", [
        "Komputer di {ruang} banyak yang rusak dan lambat, jumlahnya tidak cukup untuk praktikum satu kelas.",
        "Saat praktikum {matkul}, kami harus berbagi komputer karena banyak unit di {ruang} yang tidak bisa dipakai.",
    ],
        impl=["Saat praktikum {matkul} di {ruang} saya harus menunggu giliran komputer hampir satu jam karena banyak unit yang mati."]),
    I("fas_toilet", "FAS", "toilet {gedung} kotor dan air sering mati", "Rendah", "kecewa", [
        "Toilet di {gedung} kotor dan airnya sering mati.",
        "Kebersihan toilet {gedung} sangat kurang, bau dan air tidak mengalir.",
    ]),
    I("fas_parkir", "FAS", "area parkir penuh", "Rendah", "frustrasi", [
        "Area parkir motor selalu penuh sebelum jam kuliah dimulai sehingga banyak yang parkir sembarangan.",
        "Parkiran kampus tidak cukup menampung kendaraan mahasiswa, kami sering terlambat karena mencari tempat.",
    ]),
    I("fas_lampu_tangga", "FAS", "lampu tangga {gedung} mati total", "Tinggi", "cemas", [
        "Lampu tangga di {gedung} mati total dan sangat gelap saat malam, berbahaya karena mudah terpeleset.",
        "Tangga {gedung} gelap sudah {waktu} karena lampunya tidak diganti, saya khawatir ada yang terjatuh.",
    ]),
    I("fas_perpus", "FAS", "buku referensi {matkul} kurang di perpustakaan", "Rendah", "kecewa", [
        "Buku referensi {matkul} di perpustakaan sangat sedikit dan edisinya sudah lama.",
        "Perpustakaan tidak punya cukup buku untuk mata kuliah {matkul}, kami berebut satu eksemplar.",
    ]),
    # ---------------- KEU ----------------
    I("keu_tagihan_ganda", "KEU", "tagihan UKT muncul dua kali padahal sudah bayar", "Tinggi", "cemas", [
        "Tagihan UKT saya muncul dua kali padahal sudah dibayar lunas dan saya takut terkena denda.",
        "Di portal tertera dua tagihan UKT semester ini, padahal saya hanya membayar satu kali dan bukti transfer masih ada.",
    ], sarc=["Hebat sistemnya, bayar sekali ditagih dua kali, dompet jadi hemat banget."],
        impl=["Di portal ada dua tagihan UKT semester ini, padahal saya cuma transfer sekali dan buktinya masih saya simpan."]),
    I("keu_ukt_naik", "KEU", "UKT naik tanpa penjelasan", "Sedang", "marah", [
        "UKT saya naik tanpa pemberitahuan dan tanpa penjelasan dasar penentuannya.",
        "Nominal UKT semester ini berbeda dari sebelumnya dan tidak ada informasi resmi mengenai alasannya.",
    ]),
    I("keu_beasiswa_telat", "KEU", "dana {beasiswa} belum cair selama {waktu}", "Tinggi", "cemas", [
        "Dana {beasiswa} saya belum cair sudah {waktu}, padahal saya sangat membutuhkannya untuk biaya kos.",
        "Pencairan {beasiswa} terlambat {waktu} dan tidak ada kejelasan dari pihak kampus.",
    ],
        impl=["Uang kos bulan ini terpaksa saya pinjam ke teman karena {beasiswa} belum cair sampai {waktu}."]),
    I("keu_refund", "KEU", "pengembalian kelebihan bayar belum diproses selama {waktu}", "Sedang", "kecewa", [
        "Pengembalian kelebihan pembayaran saya belum diproses selama {waktu} meski berkas sudah lengkap.",
        "Permohonan refund biaya sudah {waktu} diajukan tetapi belum ada kabar dari {unit}.",
    ]),
    I("keu_status_bayar", "KEU", "status pembayaran belum berubah sehingga KRS terblokir", "Tinggi", "cemas", [
        "Saya sudah transfer pembayaran tetapi status di sistem masih belum bayar sehingga tidak bisa mengisi KRS.",
        "Pembayaran UKT saya tidak terdeteksi sistem, akibatnya KRS saya terblokir dan batasnya {hari} hari lagi.",
    ],
        impl=["Bukti transfer sudah saya kirim ke {unit} dua kali, tetapi status di sistem tetap belum berubah dan KRS saya belum bisa dibuka."]),
    I("keu_biaya_tidak_jelas", "KEU", "biaya tambahan praktikum tidak jelas", "Sedang", "kecewa", [
        "Ada biaya tambahan praktikum yang tidak disertai rincian dan tidak diinformasikan sebelumnya.",
        "Kami diminta membayar biaya praktikum {matkul} tanpa penjelasan penggunaannya.",
    ]),
    # ---------------- ADM ----------------
    I("adm_surat_lama", "ADM", "pengurusan surat di {unit} belum selesai selama {waktu}", "Sedang", "frustrasi", [
        "Pengurusan surat keterangan aktif kuliah di {unit} sudah {waktu} belum selesai.",
        "Surat yang saya ajukan ke {unit} sudah {waktu} tetapi belum ada kejelasan.",
    ], sarc=["Cepat banget ngurus surat di {unit}, baru {waktu} aja kok."],
        impl=["Saya sudah bolak-balik ke {unit} tiga kali, tiap kali disuruh kembali lagi besok."]),
    I("adm_portal_error", "ADM", "SIAKAD sering error saat jam sibuk", "Sedang", "frustrasi", [
        "SIAKAD sering error saat jam sibuk dan kami tidak bisa login.",
        "Portal akademik sering down saat masa pengisian KRS dan pengumuman nilai.",
    ], sarc=["SIAKAD memang selalu bisa diandalkan, buat error pas dibutuhin."],
        impl=["Setiap jam pengumuman nilai saya harus mencoba login belasan kali sampai akhirnya bisa masuk."]),
    I("adm_layanan_kurang_ramah", "ADM", "pelayanan di {unit} kurang ramah", "Rendah", "marah", [
        "Pelayanan di {unit} kurang ramah dan jawaban petugasnya berputar-putar.",
        "Petugas di {unit} menjawab dengan ketus dan tidak memberikan kejelasan prosedur.",
    ]),
    I("adm_data_salah", "ADM", "nama atau data di transkrip salah dan belum direvisi", "Sedang", "kecewa", [
        "Nama saya salah ketik di transkrip dan permohonan revisi sudah {waktu} belum ada kabar.",
        "Data tanggal lahir saya di sistem keliru, sudah {waktu} mengajukan perbaikan ke {unit} tetapi belum diproses.",
    ]),
    I("adm_berkas_hilang", "ADM", "berkas pengajuan hilang, batas {hari} hari lagi", "Tinggi", "cemas", [
        "Berkas pengajuan sidang saya dinyatakan hilang di {unit}, padahal batas pengumpulan tinggal {hari} hari lagi.",
        "Berkas cuti saya katanya tidak ditemukan oleh {unit} dan batas pengajuan tinggal {hari} hari.",
    ],
        impl=["Saya sudah menyerahkan berkas ke {unit} dengan tanda terima, tapi sekarang katanya tidak ada dan batasnya {hari} hari lagi."]),
    I("adm_jam_layanan", "ADM", "jam layanan {unit} tidak jelas", "Rendah", "kecewa", [
        "Jam layanan {unit} tidak jelas, kadang tutup padahal jam kerja.",
        "Informasi jam buka {unit} berbeda-beda sehingga kami sering datang sia-sia.",
    ]),
    I("adm_info_wisuda", "ADM", "informasi yudisium dan wisuda tidak jelas", "Sedang", "cemas", [
        "Informasi jadwal yudisium dan persyaratan wisuda tidak jelas dan setiap bagian memberi jawaban berbeda.",
        "Kami belum menerima pengumuman resmi tentang persyaratan wisuda padahal waktunya sudah dekat.",
    ]),
    # ---------------- KMH ----------------
    I("kmh_izin_ditolak", "KMH", "izin acara {ormawa} ditolak tanpa alasan", "Sedang", "marah", [
        "Izin kegiatan {ormawa} ditolak tanpa alasan yang jelas padahal proposal sudah lengkap.",
        "Pengajuan izin acara {ormawa} sudah {waktu} belum disetujui dan tidak ada penjelasan.",
    ], sarc=["Makasih lho izin acara {ormawa} diproses {waktu}, kreatif banget menunda-nunda."]),
    I("kmh_dana_tertahan", "KMH", "dana kegiatan {ormawa} belum cair, acara {hari} hari lagi", "Tinggi", "cemas", [
        "Dana kegiatan {ormawa} belum cair padahal acara tinggal {hari} hari lagi.",
        "Pencairan dana {ormawa} tertahan di {unit} dan acara kami sudah dekat, tinggal {hari} hari.",
    ],
        impl=["Panitia {ormawa} terpaksa patungan untuk kebutuhan acara karena dana belum juga cair, padahal acaranya {hari} hari lagi."]),
    I("kmh_ruang_organisasi", "KMH", "ruang sekretariat {ormawa} tidak memadai", "Rendah", "kecewa", [
        "Ruang sekretariat {ormawa} sempit dan tidak cukup untuk rapat anggota.",
        "{ormawa} tidak punya tempat tetap untuk menyimpan peralatan kegiatan.",
    ]),
    I("kmh_peminjaman_aula", "KMH", "peminjaman aula sulit dan berbelit", "Sedang", "frustrasi", [
        "Peminjaman aula untuk kegiatan {ormawa} berbelit dan jadwalnya sering berubah.",
        "Prosedur peminjaman aula tidak jelas, {ormawa} harus bolak-balik ke {unit}.",
    ]),
    I("kmh_info_lomba", "KMH", "informasi lomba terlambat disampaikan", "Rendah", "kecewa", [
        "Informasi lomba tingkat nasional baru disampaikan {hari} hari sebelum pendaftaran ditutup.",
        "Pengumuman kompetisi mahasiswa selalu terlambat sehingga kami tidak sempat mendaftar.",
    ]),
    # ---------------- KSJ (SENSITIF, non-grafis) ----------------
    I("ksj_perundungan", "KSJ", "perundungan oleh teman satu angkatan", "Tinggi", "cemas", [
        "Saya sering dikucilkan dan dijadikan bahan olok-olokan oleh beberapa teman satu angkatan di grup kelas, saya sudah sangat tertekan.",
        "Beberapa teman terus mengejek dan mengucilkan saya, sudah melapor ke dosen tetapi tidak ada tindakan.",
    ]),
    I("ksj_pelecehan_verbal", "KSJ", "komentar tidak pantas dari {role}", "Tinggi", "cemas", [
        "Ada {role} yang sering memberi komentar tidak pantas tentang fisik mahasiswi sehingga kami tidak nyaman dan takut datang ke kampus.",
        "Saya mengalami komentar bernada melecehkan dari {role} dan tidak tahu harus melapor ke mana.",
    ]),
    I("ksj_ancaman", "KSJ", "ancaman dari senior", "Tinggi", "cemas", [
        "Saya diancam oleh {role} jika tidak mengikuti kegiatan tertentu dan saya takut bercerita kepada siapa pun.",
        "Ada tekanan dan ancaman dari {role} kepada mahasiswa baru, kami takut melapor.",
    ]),
    I("ksj_diskriminasi", "KSJ", "diperlakukan berbeda karena asal daerah", "Tinggi", "kecewa", [
        "Saya merasa diperlakukan berbeda dan sering diejek karena asal daerah dan logat saya.",
        "Ada diskriminasi terhadap mahasiswa dari daerah tertentu dalam pembagian kelompok dan kegiatan.",
    ]),
    I("ksj_tekanan_mental", "KSJ", "stres berat dan butuh layanan konseling", "Tinggi", "cemas", [
        "Akhir-akhir ini saya kewalahan dan stres berat dengan perkuliahan, susah tidur, dan butuh konseling tetapi tidak tahu harus ke mana.",
        "Saya merasa sangat tertekan dengan beban kuliah dan membutuhkan layanan konseling kampus, namun informasinya tidak jelas.",
    ]),
    I("ksj_orang_asing", "KSJ", "orang asing mengikuti mahasiswi di parkiran", "Tinggi", "cemas", [
        "Ada orang asing yang mengikuti mahasiswi di area parkir saat malam dan tidak ada satpam yang berjaga.",
        "Beberapa kali ada orang tidak dikenal mengikuti mahasiswi di sekitar parkiran, kami merasa tidak aman.",
    ]),
    # ---------------- LNN ----------------
    I("lnn_saran_kantin", "LNN", "saran menu kantin", "Rendah", "berharap", [
        "Semoga kantin menambah menu sehat dengan harga yang ramah untuk mahasiswa.",
        "Usul agar kantin menyediakan lebih banyak pilihan makanan dan buka lebih sore.",
    ]),
    I("lnn_saran_ruang_diskusi", "LNN", "saran ruang diskusi 24 jam", "Rendah", "berharap", [
        "Saya mengusulkan agar kampus menyediakan ruang diskusi yang bisa dipakai sampai malam.",
        "Semoga ada ruang belajar bersama yang buka lebih lama selama masa ujian.",
    ]),
    I("lnn_saran_karir", "LNN", "saran acara karier", "Rendah", "berharap", [
        "Mohon kampus mengadakan career day dan seminar dunia kerja lebih sering.",
        "Semoga ada lebih banyak program magang dan kerja sama dengan perusahaan untuk mahasiswa.",
    ]),
    I("lnn_pertanyaan_umum", "LNN", "pertanyaan informasi umum", "Rendah", "netral", [
        "Saya ingin bertanya informasi tentang program pertukaran mahasiswa, harus mulai dari mana?",
        "Mohon informasi mengenai layanan konsultasi karier yang tersedia di kampus.",
    ]),
]
ISSUE_BY_ID = {i["id"]: i for i in ISSUES}
ISSUES_BY_CAT = {}
for _i in ISSUES:
    ISSUES_BY_CAT.setdefault(_i["cat"], []).append(_i)

# --------------------------------------------------------------------------------------
# Gaya bahasa
# --------------------------------------------------------------------------------------
GAUL_MAP = {
    "tidak": ["gak", "ga", "nggak", "enggak"], "belum": ["blm", "belom"], "sudah": ["udah", "udh", "dah"],
    "sekali": ["banget", "bgt"], "saya": ["aku", "gue", "gw"], "yang": ["yg"], "dengan": ["sama", "dgn"],
    "karena": ["krn", "soalnya", "gara-gara"], "tetapi": ["tapi", "tp"], "padahal": ["padahal", "pdhl"],
    "juga": ["jg"], "kenapa": ["knp"], "mengapa": ["kenapa", "knp"], "mohon": ["tolong"], "sampai": ["sampe"],
    "sekarang": ["skrg"], "tanpa": ["tnp"], "mahasiswa": ["mhs"], "hanya": ["cuma"], "saja": ["aja", "doang"],
    "seperti": ["kayak"], "sangat": ["banget", "parah"], "kalau": ["kalo"], "jika": ["kalo"],
    "terlalu": ["kelewat"], "selalu": ["selalu", "slalu"], "sedang": ["lagi"], "lebih": ["lbh"], "dari": ["dr"],
    "untuk": ["buat", "utk"], "ketika": ["pas", "waktu"], "saat": ["pas", "waktu"], "kami": ["kita", "kami"],
    "sering": ["sering banget", "sering"], "berbeda": ["beda"], "jelas": ["jelas"], "bagaimana": ["gimana"],
    "memang": ["emang"], "tidak ada": ["ga ada"], "banyak": ["banyak", "banyak banget"],
    "sempat": ["sempet"], "bahkan": ["bahkan", "malah"], "tetap": ["tetep"], "benar-benar": ["bener-bener"],
}
ENG_MAP = {
    "jadwal": "schedule", "masalah": "problem", "lambat": "slow", "lemot": "slow", "tolong": "please",
    "bingung": "confused", "pelayanan": "service", "cepat": "fast", "keterlaluan": "unacceptable",
    "tenggat": "deadline", "penting": "urgent", "kelas": "class", "tugas": "assignment",
    "kejelasan": "clarity", "informasi": "info", "berbahaya": "dangerous", "sistem": "system",
}
ENG_FILLERS = ["literally", "honestly", "so far", "which is", "super annoying", "seriously"]
EMOJI = ["😭", "🙏", "😤", "😅", "🙄", "😢"]
OPENERS_GAUL = ["Hadeh, ", "Jujur ", "Btw ", "Oiya ", "Astaga, ", "Guys, ", "Min, ", "Kak, "]
OPENERS_FORMAL = ["Dengan hormat, ", "Selamat siang, ", "Kepada pihak kampus, ", "Selamat pagi, "]
CLOSERS_FORMAL = [" Mohon tindak lanjutnya. Terima kasih.", " Atas perhatiannya kami ucapkan terima kasih.",
                  " Terima kasih atas perhatian dan bantuannya."]
CONN_FORMAL = [". Selain itu, ", "; selain itu, ", ". Selain itu, ada juga masalah lain, "]
CONN_GAUL = [", terus ", ", mana ", ". Belum lagi ", ", dan juga ", ". Plus ", ", ditambah "]
EXPR = {
    "frustrasi": (["capek banget sumpah", "udah bingung mau gimana lagi", "jujur udah lelah", "pusing banget"],
                  ["Hal ini cukup menyulitkan kami."]),
    "marah": (["ini keterlaluan banget", "bener-bener nggak bisa diterima", "kesel banget gue"],
              ["Kami sangat menyayangkan hal ini."]),
    "cemas": (["aku khawatir banget", "takut kenapa-kenapa nanti", "deg-degan terus"],
              ["Kami khawatir hal ini berdampak pada studi kami."]),
    "kecewa": (["kecewa banget sih", "sayang banget kayak gini", "padahal ekspektasinya lebih"],
               ["Kami cukup kecewa dengan hal ini."]),
    "berharap": (["semoga cepet ditindaklanjuti", "mohon segera dibantu ya", "semoga ada solusi"],
                 ["Kami berharap ada tindak lanjut segera."]),
    "netral": ([], []),
}
FILLER_GAUL = [
    "Dari awal semester aku udah berusaha sabar dan nunggu info resmi, tapi sampe sekarang belum ada kejelasan.",
    "Aku udah coba tanya ke temen dan senior, tapi jawabannya beda-beda semua.",
    "Aku nulis ini karena udah bingung harus lapor ke mana lagi.",
    "Udah coba nanyain langsung ke bagian terkait juga, tapi disuruh balik lagi besok.",
    "Temen-temen sekelas juga banyak yang ngerasain hal yang sama tapi pada males ngomong.",
    "Kalo bisa tolong dibantu secepatnya karena ini ngaruh banget ke kuliahku.",
]
FILLER_FORMAL = [
    "Sejak awal semester kami telah berusaha bersabar dan menunggu informasi resmi, namun hingga kini belum ada kejelasan.",
    "Kami telah mencoba bertanya kepada teman dan senior, tetapi jawaban yang diberikan selalu berbeda.",
    "Kami menyampaikan hal ini karena belum mengetahui kepada siapa harus melapor.",
    "Kami juga telah menanyakan langsung kepada bagian terkait, tetapi diminta untuk kembali lagi di lain waktu.",
]
MOD_GROUP_GAUL = "Ini bukan cuma aku doang, satu angkatan ngalamin hal yang sama."
MOD_GROUP_FORMAL = "Hal ini dialami oleh hampir seluruh mahasiswa satu angkatan."

PROTECTED = re.compile(r"(DOSEN_\d|\d)")


def gaulify(text, rng, p=0.85):
    def rep(m):
        w = m.group(0)
        lw = w.lower()
        if lw in GAUL_MAP and rng.random() < p:
            r = rng.choice(GAUL_MAP[lw])
            return r.capitalize() if w[0].isupper() else r
        return w
    t = re.sub(r"[A-Za-z\-]+", rep, text)
    return t


def english_inject(text, rng):
    changed = 0

    def rep(m):
        nonlocal changed
        w = m.group(0)
        lw = w.lower()
        if lw in ENG_MAP and rng.random() < 0.8:
            changed += 1
            r = ENG_MAP[lw]
            return r.capitalize() if w[0].isupper() else r
        return w
    t = re.sub(r"[A-Za-z]+", rep, text)
    if changed == 0:
        f = rng.choice(ENG_FILLERS)
        t = (f + ", " + lower_first(t)) if rng.random() < 0.5 else (t + ", " + f)
    return t


def typo_noise(text, rng, p=0.3):
    out = []
    for tok in text.split(" "):
        core = re.sub(r"[^A-Za-z]", "", tok)
        if len(core) >= 4 and not PROTECTED.search(tok) and not tok.isupper() and rng.random() < p:
            op = rng.choice(["elong", "dropv", "swap"])
            chars = list(tok)
            idxs = [i for i, c in enumerate(chars) if c.isalpha()]
            if op == "elong":
                vow = [i for i in idxs if chars[i].lower() in "aiueo"]
                if vow:
                    i = rng.choice(vow)
                    chars[i] = chars[i] * rng.choice([2, 3])
            elif op == "dropv":
                vow = [i for i in idxs[1:] if chars[i].lower() in "aiueo"]
                if vow:
                    del chars[rng.choice(vow)]
            else:
                if len(idxs) >= 3:
                    k = rng.randrange(1, len(idxs) - 1)
                    a, b = idxs[k], idxs[k + 1] if k + 1 < len(idxs) else idxs[k]
                    if b == a + 1:
                        chars[a], chars[b] = chars[b], chars[a]
            tok = "".join(chars)
        out.append(tok)
    return " ".join(out)


def lower_first(s):
    if len(s) >= 2 and s[0].isupper() and s[1].islower():
        return s[0].lower() + s[1:]
    return s


def upper_first(s):
    return s[0].upper() + s[1:] if s else s


# --------------------------------------------------------------------------------------
# Render segmen
# --------------------------------------------------------------------------------------
def draw_slots(rng):
    n = rng.randint(1, 4)
    dosen_n = rng.randint(1, 4)
    dosen = rng.choice(["Pak DOSEN_{}", "Bu DOSEN_{}", "dosen DOSEN_{}", "DOSEN_{}"]).format(dosen_n)
    m1, m2 = rng.sample(MATKUL, 2)
    return dict(
        dosen=dosen, dosen_id="DOSEN_%d" % dosen_n, matkul=m1, matkul2=m2, waktu=rng.choice(WAKTU),
        ujian=rng.choice(UJIAN), ruang=rng.choice(RUANG), unit=rng.choice(UNIT),
        gedung=rng.choice(GEDUNG), n=rng.choice(NTUGAS), hari=rng.choice(HARI),
        ormawa=rng.choice(ORMAWA), beasiswa=rng.choice(BEASISWA), role=rng.choice(ROLE),
    )


class _Fmt(dict):
    def __missing__(self, k):
        return "{" + k + "}"


def fill(tpl, slots):
    d = _Fmt(slots)
    d["Dosen"] = upper_first(slots["dosen"])
    return tpl.format_map(d)


def used_entities(tpl, slots):
    return {
        "dosen": slots["dosen_id"] if "{dosen}" in tpl or "{Dosen}" in tpl else None,
        "mata_kuliah": slots["matkul"] if "{matkul}" in tpl else None,
        "unit": slots["unit"] if "{unit}" in tpl else None,
        "waktu": slots["waktu"] if "{waktu}" in tpl else None,
    }


def render_segment(rng, issue, slots, style, kind="normal", form_idx=None):
    """Mengembalikan (teks_segmen, detail, entities). kind: normal|sarc|impl."""
    pool = issue["forms"]
    if kind == "sarc" and issue["sarc"]:
        pool = issue["sarc"]
    elif kind == "impl" and issue["impl"]:
        pool = issue["impl"]
    tpl = pool[form_idx % len(pool)] if form_idx is not None else rng.choice(pool)
    text = fill(tpl, slots).rstrip(".")
    ent = used_entities(tpl, slots)
    detail = fill(issue["detail"], slots)
    if style != "formal":
        text = gaulify(text, rng)
        if style == "typo_berat":
            text = typo_noise(text, rng)
        elif style == "campur_kode":
            text = english_inject(text, rng)
        if rng.random() < 0.75:
            text = lower_first(text)
    return text, detail, ent


def compose(rng, segs, style, emo, long_mode, group_mod):
    """segs: list of (text, issue_id, cat, detail, entities). Mengembalikan (teks, bagian_segmen_final)."""
    formal = style == "formal"
    opener = None
    if formal:
        opener = rng.choice(OPENERS_FORMAL)
    elif rng.random() < 0.45:
        opener = rng.choice(OPENERS_GAUL)
    parts = []
    for i, s in enumerate(segs):
        t = s[0]
        if i > 0 or opener:
            t = lower_first(t)
        parts.append(t)
    body = parts[0]
    for i in range(1, len(parts)):
        conn = rng.choice(CONN_FORMAL if formal else CONN_GAUL)
        body += conn + parts[i]
    if not body.endswith(("?", "!")):
        body += "."
    extra = []
    if long_mode:
        pool = FILLER_FORMAL if formal else FILLER_GAUL
        extra += rng.sample(pool, k=len(pool) if not formal else rng.randint(3, 4))
    if group_mod:
        extra.append(MOD_GROUP_FORMAL if formal else MOD_GROUP_GAUL)
    if extra:
        body += " " + " ".join(extra)
    expr_g, expr_f = EXPR.get(emo, ([], []))
    if formal and expr_f and rng.random() < 0.6:
        body += " " + rng.choice(expr_f)
    if not formal and expr_g and rng.random() < 0.6:
        body += " " + upper_first(rng.choice(expr_g)) + rng.choice([".", "!", "..."])
    if opener:
        body = opener + body
    if formal:
        body += rng.choice(CLOSERS_FORMAL)
    elif rng.random() < 0.25:
        body += " wkwk" if rng.random() < 0.5 else " " + rng.choice(EMOJI)
    return body.strip(), parts


def dominant_emotion(emos):
    return max(emos, key=lambda e: EMO_RANK[e])


def pick_first_issue(rng):
    cats = list(CAT_WEIGHTS)
    cat = rng.choices(cats, weights=[CAT_WEIGHTS[c] for c in cats])[0]
    return rng.choice(ISSUES_BY_CAT[cat])


def sample_row(rng, idx):
    style = rng.choices(["formal", "gaul", "typo_berat", "campur_kode"], weights=[16, 44, 15, 15])[0]
    first = pick_first_issue(rng)
    sarcasm = rng.random() < 0.08 and bool(first["sarc"])
    if not sarcasm and rng.random() < 0.08:  # coba pilih isu yang punya bentuk sarkas
        cands = [i for i in ISSUES if i["sarc"] and i["cat"] != "KSJ"]
        if rng.random() < 0.5:
            first, sarcasm = rng.choice(cands), True
    implicit = False
    if not sarcasm and rng.random() < 0.10:
        cands_i = [i for i in ISSUES if i["impl"] and i["cat"] != "KSJ"]
        first, implicit = rng.choice(cands_i), True
    if sarcasm and style == "formal":
        style = rng.choice(["gaul", "typo_berat", "campur_kode"])
    n = rng.choices([1, 2, 3], weights=[72, 22, 6])[0]
    long_mode = rng.random() < 0.06
    if long_mode:
        n = max(n, 3)
        if style == "campur_kode":
            style = "gaul"
    chosen = [first]
    while len(chosen) < n:
        if first["cat"] == "KSJ":
            cat = rng.choice(["DSN", "AKD", "KMH", "ADM"])
        else:
            cats = [c for c in CAT_WEIGHTS if c != "KSJ"]
            cat = rng.choices(cats, weights=[CAT_WEIGHTS[c] for c in cats])[0]
        cand = rng.choice(ISSUES_BY_CAT[cat])
        if cand["id"] not in [c["id"] for c in chosen]:
            chosen.append(cand)
    slots = draw_slots(rng)
    segs = []
    for k, iss in enumerate(chosen):
        kind = "normal"
        if k == 0 and sarcasm:
            kind = "sarc"
        elif k == 0 and implicit:
            kind = "impl"
        text, detail, ent = render_segment(rng, iss, slots, style, kind)
        segs.append((text, iss["id"], iss["cat"], detail, ent))
    emo = dominant_emotion([i["emo"] for i in chosen])
    ksj = any(i["cat"] == "KSJ" for i in chosen)
    prio_pre = max((i["prio"] for i in chosen), key=lambda p: PRIO_RANK[p])
    if style == "formal" and not ksj and prio_pre != "Tinggi" and rng.random() < 0.35:
        emo = "netral"
    prio = max((i["prio"] for i in chosen), key=lambda p: PRIO_RANK[p])
    group_mod = prio == "Sedang" and rng.random() < 0.05
    if group_mod:
        prio = "Tinggi"
    if any(i["cat"] == "KSJ" for i in chosen):
        prio = "Tinggi"
    text, final_parts = compose(rng, segs, style, emo, long_mode, group_mod)
    # urutan kategori: kategori pertama = utama (sesuai urutan segmen)
    cats, seen = [], set()
    for s in segs:
        if s[2] not in seen:
            cats.append(s[2])
            seen.add(s[2])
    wc = len(text.split())
    tags = [style]
    if len(chosen) > 1:
        tags.append("multi_isu")
    if wc > 120:
        tags.append("panjang")
    if sarcasm:
        tags.append("sarkastik")
    if implicit:
        tags.append("implisit")
    if style == "formal":
        tags = ["formal"] + tags[1:]
    issues_json = [{"category": s[2], "detail": s[3], "entities": s[4], "evidence_span": fp}
                   for s, fp in zip(segs, final_parts)]
    # evidence harus substring teks
    for ij in issues_json:
        assert ij["evidence_span"] in text, (ij["evidence_span"], text)
    return dict(
        id="SYN-%05d" % idx, text=text, source="synthetic", categories="|".join(cats),
        primary_category=cats[0], priority=prio, sensitive="true" if "KSJ" in cats else "false",
        emotion=emo, sarcasm="true" if sarcasm else "false", style_tags="|".join(tags),
        n_issues=len(chosen), issues_json=json.dumps(issues_json, ensure_ascii=False),
        split="", synthetic_method="template_v1",
    )


# --------------------------------------------------------------------------------------
# Pasangan keluhan mirip (untuk uji deteksi duplikat)
# --------------------------------------------------------------------------------------
def make_pairs(rng, n_each=150):
    rows = []
    cands = [i for i in ISSUES if i["cat"] != "KSJ"]
    pid = 0

    def single(issue, slots, style, form_idx):
        t, _, _ = render_segment(rng, issue, slots, style, "normal", form_idx)
        return compose(rng, [(t, issue["id"], issue["cat"], "", {})], style, issue["emo"], False, False)[0]

    for _ in range(n_each):  # duplikat: isu sama, slot sama, gaya/bentuk beda
        iss = rng.choice(cands)
        slots = draw_slots(rng)
        s1, s2 = rng.sample(["formal", "gaul", "typo_berat", "campur_kode"], 2)
        f1 = rng.randrange(len(iss["forms"]))
        f2 = (f1 + 1) % len(iss["forms"])
        rows.append((single(iss, slots, s1, f1), single(iss, slots, s2, f2), "duplikat", iss["id"], iss["id"]))
    slot_keys = ["dosen", "matkul", "unit", "ruang", "ormawa", "gedung", "beasiswa"]
    mirip_cands = [i for i in cands
                   if any("{" + k + "}" in f or ("{Dosen}" in f and k == "dosen") for f in i["forms"] for k in slot_keys)]
    for _ in range(n_each):  # mirip: isu sama, entitas (dosen/matkul/unit/dst) berbeda
        iss = rng.choice(mirip_cands)
        used = [k for k in slot_keys if any("{" + k + "}" in f or ("{Dosen}" in f and k == "dosen") for f in iss["forms"])]
        sl1, sl2 = draw_slots(rng), draw_slots(rng)
        tries = 0
        while any(sl1[k] == sl2[k] for k in used) and tries < 30:
            sl2 = draw_slots(rng)
            tries += 1
        s1, s2 = rng.choice(["gaul", "formal"]), rng.choice(["gaul", "typo_berat"])
        rows.append((single(iss, sl1, s1, None), single(iss, sl2, s2, None), "mirip", iss["id"], iss["id"]))
    for _ in range(n_each):  # beda: kategori berbeda
        a, b = rng.sample(cands, 2)
        tries = 0
        while a["cat"] == b["cat"] and tries < 20:
            a, b = rng.sample(cands, 2)
            tries += 1
        rows.append((single(a, draw_slots(rng), rng.choice(["gaul", "formal"]), None),
                     single(b, draw_slots(rng), rng.choice(["gaul", "formal"]), None), "beda", a["id"], b["id"]))
    rng.shuffle(rows)
    out = []
    for k, r in enumerate(rows):
        out.append(dict(pair_id="PAIR-%04d" % (k + 1), text_a=r[0], text_b=r[1], label=r[2],
                        issue_a=r[3], issue_b=r[4]))
    return out


# --------------------------------------------------------------------------------------
# Kasus uji masking (data pribadi FIKTIF)
# --------------------------------------------------------------------------------------
FAKE_NAMES = ["Budi Santoso", "Siti Rahayu", "Agus Prasetyo", "Dewi Lestari", "Hendra Wijaya",
              "Rina Kartika", "Eko Nugroho", "Maya Puspita", "Andi Kurniawan", "Lestari Wulandari"]
STUDENT_NAMES = ["Ahmad Fauzi", "Nadia Putri", "Rizky Ramadhan", "Salsabila Aulia", "Fajar Pratama"]
HONOR = ["Pak", "Bu", "Dr.", "Prof."]


def make_masking_cases(rng, n=150):
    cases = []

    def nim():
        s = "00" + "".join(rng.choice("0123456789") for _ in range(9))
        fmt = rng.choice(["plain", "space", "dash"])
        if fmt == "space":
            return s[:4] + " " + s[4:8] + " " + s[8:]
        if fmt == "dash":
            return s[:4] + "-" + s[4:8] + "-" + s[8:]
        return s

    def phone():
        d = "".join(rng.choice("0123456789") for _ in range(6))
        return rng.choice(["08000" + d, "0800-0" + d[:3] + "-" + d[3:] + "1", "+62 800 0" + d[:3] + " " + d[3:],
                           "62800" + d])

    for _ in range(n):
        kind = rng.choice(["nim", "phone", "email", "url", "dosen", "dosen_multi", "nama", "multi",
                           "none", "tricky"])
        base = rng.choice(["Nilai {m} saya belum keluar sudah {w}", "Wifi di {g} lemot banget",
                           "Tagihan UKT saya dobel", "Mohon dibantu soal jadwal {m}"])
        base = base.format(m=rng.choice(MATKUL), w=rng.choice(WAKTU), g=rng.choice(GEDUNG))
        raw, exp, note = base, base, ""
        if kind == "nim":
            v = nim()
            lead = rng.choice(["NIM saya", "nim", "NPM"])
            raw, exp = "%s %s. %s." % (lead, v, base), "%s [NIM]. %s." % (lead, base)
        elif kind == "phone":
            v = phone()
            raw, exp = "%s. Hubungi saya di %s ya." % (base, v), "%s. Hubungi saya di [TELP] ya." % base
        elif kind == "email":
            v = "mhs%d.contoh@example.com" % rng.randint(1, 999)
            raw, exp = "%s, kirim balasan ke %s." % (base, v), "%s, kirim balasan ke [EMAIL]." % base
        elif kind == "url":
            v = rng.choice(["https://example.com/form/%d" % rng.randint(1, 99), "www.contoh-kampus.example/info"])
            raw, exp = "%s, lihat %s." % (base, v), "%s, lihat [URL]." % base
        elif kind == "dosen":
            h, nm = rng.choice(HONOR), rng.choice(FAKE_NAMES)
            raw, exp = "%s %s %s tidak masuk 3 minggu." % (base, h, nm), "%s %s DOSEN_1 tidak masuk 3 minggu." % (base, h)
        elif kind == "dosen_multi":
            n1, n2 = rng.sample(FAKE_NAMES, 2)
            h1, h2 = rng.sample(HONOR, 2)
            raw = "%s %s %s dan %s %s sama-sama jarang masuk. %s %s juga telat." % (h1, n1, "", h2, n2, h1, n1)
            raw = re.sub(r"\s+", " ", raw).replace(" ,", ",")
            raw = "%s %s dan %s %s sama-sama jarang masuk. %s %s juga telat." % (h1, n1, h2, n2, h1, n1)
            exp = "%s DOSEN_1 dan %s DOSEN_2 sama-sama jarang masuk. %s DOSEN_1 juga telat." % (h1, h2, h1)
            note = "nama yang sama harus mendapat indeks yang sama"
        elif kind == "nama":
            nm = rng.choice(STUDENT_NAMES)
            raw, exp = "Nama saya %s. %s." % (nm, base), "Nama saya [NAMA]. %s." % base
        elif kind == "multi":
            v, p, e = nim(), phone(), "mhs%d.contoh@example.com" % rng.randint(1, 999)
            raw = "NIM %s, hp %s, email %s. %s." % (v, p, e, base)
            exp = "NIM [NIM], hp [TELP], email [EMAIL]. %s." % base
        elif kind == "none":
            raw = exp = base + "."
            note = "tidak ada data pribadi; harus tidak berubah"
        else:  # tricky: angka yang BUKAN data pribadi
            amount = rng.choice(["Rp 7.500.000", "Rp 12.500.000", "Rp 3.250.000"])
            extra = rng.choice(["semester 5", "kelas 3.2", "tahun 2026", "sejak 12/10/2026", "nilai 3,75"])
            raw = exp = "UKT saya %s dan jadwalnya %s. %s." % (amount, extra, base)
            note = "angka nominal/tanggal bukan NIM atau telepon; harus tidak berubah"
        cases.append(dict(case_id="MASK-%04d" % (len(cases) + 1), kind=kind, raw_text=raw,
                          expected_masked=exp, note=note))
    return cases


# --------------------------------------------------------------------------------------
def write_csv(path, rows, fields):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, quoting=csv.QUOTE_MINIMAL)
        w.writeheader()
        w.writerows(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=4000)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--out", default="data/synthetic")
    ap.add_argument("--dev-frac", type=float, default=0.10)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    rng = random.Random(a.seed)

    rows, seen, idx = [], set(), 0
    guard = 0
    while len(rows) < a.n and guard < a.n * 20:
        guard += 1
        idx += 1
        r = sample_row(rng, idx)
        key = re.sub(r"\W+", " ", r["text"].lower()).strip()
        if key in seen:
            continue
        seen.add(key)
        rows.append(r)
    for k, r in enumerate(rows):
        r["id"] = "SYN-%05d" % (k + 1)
    rng.shuffle(rows)
    n_dev = int(len(rows) * a.dev_frac)
    for k, r in enumerate(rows):
        r["split"] = "dev_smoke" if k < n_dev else "train"
    fields = ["id", "text", "source", "categories", "primary_category", "priority", "sensitive", "emotion",
              "sarcasm", "style_tags", "n_issues", "issues_json", "split", "synthetic_method"]
    write_csv(os.path.join(a.out, "complaints_synthetic_v1.csv"), rows, fields)
    pairs = make_pairs(rng)
    write_csv(os.path.join(a.out, "similar_pairs_synthetic_v1.csv"), pairs,
              ["pair_id", "text_a", "text_b", "label", "issue_a", "issue_b"])
    mask = make_masking_cases(rng)
    write_csv(os.path.join(a.out, "masking_test_cases_v1.csv"), mask,
              ["case_id", "kind", "raw_text", "expected_masked", "note"])
    print("rows:", len(rows), "pairs:", len(pairs), "masking:", len(mask))


if __name__ == "__main__":
    main()
