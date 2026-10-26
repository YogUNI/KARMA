#!/usr/bin/env python3
"""KARMA normalizer: mengubah teks keluhan mahasiswa (informal) menjadi teks yang lebih rapi
TANPA membuang sinyal emosi, dan menandai hal-hal yang harus ditinjau manusia.

Sumber data (satu folder dengan file ini, atau set env KARMA_DATA_DIR):
  karma_aturan_pola_normalisasi.csv   -> pola regex (pola_regex dibaca dari CSV; pengganti ada di kode ini)
  karma_kamus_singkatan_slang.csv     -> kamus token (baris 'frasa_*' TIDAK dipakai untuk mengganti kata)
  karma_pola_imbuhan_informal.csv     -> bentuk imbuhan informal -> baku
  karma_leksikon_sensitif.csv         -> frasa sensitif (deteksi saja)
  kata_baku_id.txt (opsional)         -> daftar kata baku, satu per baris; mengurangi noise laporan OOV

Prinsip:
  1. Teks asli tidak pernah ditimpa: hasil berupa dict {asli, normal, fitur, ...}.
  2. Token ambigu (ambigu=ya atau >1 pemetaan) TIDAK diganti, hanya dicatat untuk diserahkan ke LLM.
  3. Akronim domain (KRS, BAP, ULT, ...) tidak diperluas secara default; dicatat sebagai `entitas` untuk routing.
  4. Sinyal emosi (tawa, emoji, umpatan, tanda seru, KAPITAL, regangan huruf) disimpan sebagai fitur.
  5. Hit sensitif => perlu_review_manusia=True. Jangan pernah membalas otomatis.

PENTING: modul ini BUKAN pengganti masking.py. `mask_dasar` hanya URL/email/telepon.
Nama orang dan NIM harus ditangani masking.py sebelum teks dikirim ke API mana pun (pasang lewat parameter `masker`).
"""
import argparse
import collections
import csv
import json
import os
import re
from pathlib import Path


def _get_data_dir() -> str:
    if "KARMA_DATA_DIR" in os.environ and os.path.isdir(os.environ["KARMA_DATA_DIR"]):
        return os.environ["KARMA_DATA_DIR"]
    # 1. Path standar di folder data/dictionaries (root KARMA)
    try:
        repo_dict = Path(__file__).resolve().parents[3] / "data" / "dictionaries"
        if (repo_dict / "karma_aturan_pola_normalisasi.csv").exists():
            return str(repo_dict)
    except Exception:
        pass
    # 2. Path satu folder dengan normalizer.py
    curr = Path(__file__).resolve().parent
    if (curr / "karma_aturan_pola_normalisasi.csv").exists():
        return str(curr)
    # 3. Path dari current working directory
    cwd_dict = Path.cwd() / "data" / "dictionaries"
    if cwd_dict.exists():
        return str(cwd_dict)
    return str(curr)


DATA_DIR = _get_data_dir()
F_RULES = "karma_aturan_pola_normalisasi.csv"
F_AFFIX = "karma_pola_imbuhan_informal.csv"
F_LEX = "karma_kamus_singkatan_slang.csv"
F_SENS = "karma_leksikon_sensitif.csv"


def _baca(nama):
    with open(os.path.join(DATA_DIR, nama), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


KATA = re.compile(r"[A-Za-z0-9]+(?:[-'][A-Za-z0-9]+)*")
FITUR_KAT = {"partikel", "ekspresi", "emoji", "umpatan"}
ENTITAS_KAT = {"akademik_kampus", "entitas_umb"}
EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF]")
DILINDUNGI_CAMEL = {"WhatsApp", "FastLearning", "YouTube", "iPhone", "LinkedIn", "TikTok", "GitHub", "OneDrive",
                    "PowerPoint", "PlayStation", "iPad", "UMBCAN", "eLearning", "iOS", "macOS"}
INGGRIS_VOKAL_GANDA = {"free", "see", "tree", "three", "bee", "fee", "zoo", "too", "boo", "moo", "coo", "wee"}

# ------------------------------------------------------------------ aturan regex
_POLA = {r["nama_aturan"]: r["pola_regex"] for r in _baca(F_RULES)}
_RX = {n: re.compile(p) for n, p in _POLA.items()}


def _kali(faktor):
    return lambda m: str(int(round(float(m.group(1).replace(",", ".")) * faktor)))


REPL = {
    "gedung_huruf": lambda m: "gedung " + m.group(1).upper(),
    "kode_gedung_ruang": lambda m: f"{m.group(1)} ruang {m.group(2).upper()}{m.group(3)}",
    "format_jam_zona": lambda m: f"{int(m.group(1)):02d}:{m.group(2)} {m.group(3).upper()}",
    "ribu_rb_k": _kali(1000),
    "juta_jt": _kali(1000000),
    "rupiah_pemisah": lambda m: re.sub(r"[.,]", "", m.group(1)),
    "tawa_haha": lambda m: m.group(0)[:2].lower() * 2,
    "leet_dalam_kata": lambda m: {"4": "a", "@": "a", "3": "e", "0": "o", "1": "i", "5": "s"}[m.group(1)],
    "regang_vokal_akhir": lambda m: m.group(0) if m.group(0).lower() in INGGRIS_VOKAL_GANDA else m.group(1) + m.group(2),
}
S = lambda n, r: (n, r)  # noqa
T0 = [S("hapus_zero_width", ""), S("nbsp_ke_spasi", " "), S("hapus_karakter_kontrol", ""), S("hapus_variation_selector", ""),
      S("kutip_keriting_ganda", '"'), S("kutip_keriting_tunggal", "'"), S("ellipsis_unicode", "..."),
      S("tanda_hubung_unicode", "-"), S("penanda_media_wa", ""), S("markup_wa_tebal", r"\1"), S("markup_wa_miring", r"\1"),
      S("markup_wa_coret", r"\1"), S("markup_wa_monospace", r"\1"), S("mention_wa_nomor", "[MENTION]"),
      S("baris_baru_ke_spasi", " "), S("spasi_tepi", "")]
T_FASILITAS = [S("menara_lantai", r"menara lantai \1"), S("lantai_angka", r"lantai \1"), S("gedung_huruf", None),
               S("ruang_angka", r"ruang \1"), S("kode_gedung_ruang", None)]
T_PUNKTUASI = [S("spasi_setelah_koma", r"\1, "), S("spasi_setelah_titik_sebelum_penghubung", r"\1. "),
               S("spasi_setelah_titik_koma", r"\1; "), S("spasi_setelah_tanya_seru", r"\1 "), S("hapus_spasi_sebelum_tanda", r"\1")]
T_WAKTU_UANG = [S("jam_tanpa_spasi", r"\1 "), S("format_jam_zona", None), S("rupiah_pemisah", None), S("ribu_rb_k", None),
                S("juta_jt", None), S("tanggal_tgl", r"tanggal \1"), S("bulan_menempel", r"\1 \2\3"),
                S("semester_angka", r"semester \1"), S("ipk_format", r"IPK \1.\2"), S("angka_satuan_waktu", r"\1 \2")]
T4 = [S("leet_dalam_kata", None), S("tawa_wkwk", "wkwk"), S("tawa_haha", None), S("negasi_terikat", r"tidak \1"),
      S("negasi_tdk_menempel", r"tidak \1"), S("banget_variasi", "banget"), S("woi_variasi", "woi"),
      S("huruf_berulang", r"\1"), S("regang_vokal_akhir", None), S("konsonan_ganda_akhir", r"\1\2")]


def _terapkan(teks, daftar, log):
    for nama, repl in daftar:
        baru = _RX[nama].sub(REPL[nama] if repl is None else repl, teks)
        if baru != teks:
            log.append(nama)
            teks = baru
    return teks


def _pisah_camel(teks, log):
    rx = _RX["pisah_camelcase"]

    def f(m):
        t = m.group(0)
        return t if t in DILINDUNGI_CAMEL else rx.sub(" ", t)
    baru = KATA.sub(f, teks)
    if baru != teks:
        log.append("pisah_camelcase")
    return baru


# ------------------------------------------------------------------ masking dasar (BUKAN pengganti masking.py)
_URL = re.compile(r"(?i)\b(?:https?://|www\.)\S+")
_EMAIL = re.compile(r"(?i)\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b")
_TELP = re.compile(r"(?<![\d.])(?:\+?62|0)\s?8\d{1,3}[\s-]?\d{3,4}[\s-]?\d{2,5}(?![\d])")


def mask_dasar(teks):
    teks = _URL.sub("[URL]", teks)
    teks = _EMAIL.sub("[EMAIL]", teks)
    return _TELP.sub("[TELP]", teks)


# ------------------------------------------------------------------ kamus
COMMON = set("""yang dan di ke dari untuk dengan pada ini itu saya kamu dia kami kita mereka tidak bukan belum sudah akan sedang masih juga lagi
hanya saja atau tetapi karena jika kalau supaya agar sampai sebelum sesudah setelah ketika saat waktu hari minggu bulan tahun jam menit nanti tadi
kemarin besok sekarang ada adalah apa siapa kapan dimana mana bagaimana mengapa berapa bisa dapat harus boleh mau ingin perlu tolong mohon terima kasih
maaf selamat pagi siang sore malam kuliah kelas dosen mahasiswa nilai ujian tugas jadwal ruang gedung lantai biaya bayar tagihan surat keterangan
kampus fakultas prodi semester sks skripsi sidang bimbingan wisuda ijazah transkrip beasiswa akun password email internet sistem portal aplikasi
layanan petugas staf admin unit biro pimpinan rektor dekan informasi pengumuman pesan chat telepon nomor kontak formulir dokumen berkas syarat
proses status masalah kendala keluhan laporan saran masukan jawaban pertanyaan respon balasan lama cepat lambat jelas salah benar baik buruk
banyak sedikit semua beberapa setiap orang teman kakak adik bapak ibu pak bu mas mba bang kak sangat sekali lebih kurang paling cukup terlalu
sama beda lain baru lama pernah selalu sering jarang kadang lalu terus kemudian akhirnya padahal meskipun walaupun sehingga maka jadi oleh
bagi tentang terhadap antara dalam luar atas bawah depan belakang sini situ sana dulu nanti masuk keluar buka tutup naik turun datang pergi
pulang ambil beri kasih minta tanya jawab kirim terima lihat dengar baca tulis ubah ganti hapus tambah kurang cek isi cari temu tunggu urus""".split())
_PLACEHOLDER = re.compile(r"^\[.*\]$")
ABAIKAN_AMBIGU = {"bisa"}  # hampir selalu 'dapat' di domain ini; tidak perlu diserahkan ke LLM


class Kamus:
    def __init__(self):
        self.tabel = {}
        self.semua_kunci = set()
        self.maks_n = 1
        self.maks_n_semua = 1
        self.emoji = {}
        self.frasa = {}
        self.maks_frasa = 1
        self.dikenal = set(COMMON)
        # opsional: daftar kata baku (satu kata per baris) untuk menekan false positive di laporan OOV
        daftar = os.path.join(DATA_DIR, "kata_baku_id.txt")
        if os.path.exists(daftar):
            with open(daftar, encoding="utf-8") as fh:
                self.dikenal.update(line.strip().lower() for line in fh if line.strip())
        grup = collections.defaultdict(list)
        for r in _baca(F_LEX):
            grup[r["bentuk_tidak_baku"].lower()].append((r["bentuk_baku"], r["kategori"], r["ambigu"], r["status"]))
            self.dikenal.update(re.findall(r"[a-z]+", r["bentuk_baku"].lower()))
        for r in _baca(F_AFFIX):
            grup[r["bentuk_informal"].lower()].append((r["bentuk_baku"], "imbuhan", r["ambigu"], r["status"]))
            self.dikenal.update(re.findall(r"[a-z]+", r["bentuk_baku"].lower()))
        for kunci, ents in grup.items():
            toks = tuple(KATA.findall(kunci))
            if not toks:
                if EMOJI.fullmatch(kunci or "x"):
                    self.emoji[kunci] = ents[0][0]
                continue
            self.semua_kunci.add(toks)
            self.maks_n_semua = max(self.maks_n_semua, len(toks))
            for e in ents:
                if e[1].startswith("frasa_"):
                    self.frasa.setdefault(toks, []).append((e[0], e[1]))
                    self.maks_frasa = max(self.maks_frasa, len(toks))
            pakai = [e for e in ents if not e[1].startswith("frasa_")]
            if not pakai or any(e[3] == "perlu_konfirmasi_tim" or e[0] == "[TBD]" for e in pakai):
                continue
            kats = {e[1] for e in pakai}
            baku = {e[0] for e in pakai}
            amb = any(e[2] == "ya" for e in pakai) or len(baku) > 1
            kat = sorted(kats)[0]
            if kats & FITUR_KAT or any(b.startswith("[") for b in baku):
                tipe = "fitur"
            elif amb:
                tipe = "ambigu"
            elif kats & ENTITAS_KAT:
                tipe = "entitas"
            else:
                tipe = "ganti"
            self.tabel[kunci] = (tipe, sorted(baku)[0], kat, amb, sorted(baku))
            self.maks_n = max(self.maks_n, len(toks))


_KAMUS = None
_SENS = None


def kamus():
    global _KAMUS
    if _KAMUS is None:
        _KAMUS = Kamus()
    return _KAMUS


# ------------------------------------------------------------------ deteksi sensitif
_URUT = {"sedang": 1, "tinggi": 2, "sangat tinggi": 3}
TRIGGER = {  # (tingkat, ambigu) ; pra-filter berbasis aturan, BUKAN pengganti penilaian manusia/LLM
    "sangat tinggi": ["diperkosa", "perkosa", "pemerkosaan", "rudapaksa", "dirudapaksa", "dicabuli", "pencabulan", "bundir",
                      "bunuh diri", "self harm", "selfharm", "self-harm", "suicide", "suicidal", "mengakhiri hidup",
                      "ngakhirin hidup", "foto bugil", "video bugil", "kekerasan seksual", "pelecehan seksual"],
    "tinggi": ["dilecehin", "dilecehkan", "dilecehi", "melecehkan", "pelecehan", "dicolek", "diraba", "digrepe", "mesum", "cabul",
               "diancam", "diancem", "ancaman", "diteror", "teror", "dipukul", "ditampar", "dikeroyok", "dianiaya", "dipalak",
               "diperas", "dibully", "dibuli", "bullying", "perundungan", "dikucilkan", "dikuntit", "dibuntuti", "distalking",
               "stalking", "diskriminasi", "didiskriminasi", "rasis", "pungli", "suap", "sogok", "nyogok", "gratifikasi",
               "uang pelicin", "jual beli nilai", "titip nilai", "korupsi", "dikorupsi", "kekerasan fisik", "capek hidup",
               "cape hidup", "putus asa", "pengen mati", "pengin mati", "ingin mati", "mau mati"],
    "sedang": ["depresi", "depress", "anxiety", "panic attack", "serangan panik", "burnout", "stres berat", "stress berat",
               "trauma", "konseling", "psikolog", "insomnia", "mental breakdown"],
}
_HIPERBOLA = {"mau mati", "pengen mati", "pengin mati", "ingin mati", "capek hidup", "cape hidup", "burnout"}


class Sensitif:
    def __init__(self):
        self.frasa = {}
        self.maks_n = 1
        for r in _baca(F_SENS):
            m = re.search(r"\[risiko: ([a-z ]+)\]", r["catatan"])
            tingkat = m.group(1).strip() if m else "sedang"
            tingkat = tingkat if tingkat in _URUT else "sedang"
            toks = tuple(KATA.findall(r["bentuk_tidak_baku"].lower()))
            if toks:
                self.frasa[toks] = (tingkat, r["kategori"], r["ambigu"] == "ya")
                self.maks_n = max(self.maks_n, len(toks))
        for tingkat, daftar in TRIGGER.items():
            for t in daftar:
                toks = tuple(KATA.findall(t))
                self.frasa.setdefault(toks, (tingkat, "trigger", t in _HIPERBOLA))
                self.maks_n = max(self.maks_n, len(toks))

    def pindai(self, tokens):
        hit, tertinggi = [], None
        for n in range(1, self.maks_n + 1):
            for i in range(len(tokens) - n + 1):
                e = self.frasa.get(tuple(tokens[i:i + n]))
                if e:
                    hit.append({"frasa": " ".join(tokens[i:i + n]), "tingkat": e[0], "kategori": e[1], "mungkin_hiperbola": e[2]})
                    if tertinggi is None or _URUT[e[0]] > _URUT[tertinggi]:
                        tertinggi = e[0]
        return tertinggi, hit


def sensitif():
    global _SENS
    if _SENS is None:
        _SENS = Sensitif()
    return _SENS


# ------------------------------------------------------------------ fitur emosi
_TAWA = re.compile(r"(?i)\b(?:wk)+w?k*\b|\b(?:ha|he|hi){2,}h?\b|\bawok(?:awok)*\b|\blol\b|\blmao\b|\brofl\b|\bxd\b")


def _fitur(raw):
    huruf = [c for c in raw if c.isalpha()]
    return {"panjang_karakter": len(raw), "jumlah_baris": raw.count("\n") + 1,
            "regangan_huruf": len(re.findall(r"([^\W\d_])\1{2,}", raw)),
            "tanda_seru": raw.count("!"), "tanda_tanya": raw.count("?"),
            "kata_kapital_semua": len(re.findall(r"\b[A-Z]{4,}\b", raw)),
            "rasio_kapital": round(sum(c.isupper() for c in huruf) / len(huruf), 2) if len(huruf) >= 5 else 0.0,
            "tawa": len(_TAWA.findall(raw)),
            "emoji": [e for e in EMOJI.findall(raw)]}


def _token(teks):
    out = []
    for m in KATA.finditer(teks):
        if m.start() > 0 and teks[m.start() - 1] == "[" and m.end() < len(teks) and teks[m.end()] == "]":
            continue
        out.append(m)
    return out


# ------------------------------------------------------------------ pipeline
def pra_kamus(raw, masker=None):
    log = []
    fitur = _fitur(raw)
    t = _terapkan(raw, T0, log)
    t = (masker or mask_dasar)(t)
    t = _terapkan(t, T_FASILITAS, log)
    t = _terapkan(t, T_PUNKTUASI, log)
    t = _pisah_camel(t, log)
    t = _terapkan(t, T_WAKTU_UANG, log)
    t = _terapkan(t, T4, log)
    return re.sub(r" {2,}", " ", t).strip(), fitur, log


def normalisasi(raw, masker=None, perluas_akronim=False, buang_partikel=True):
    """Kembalikan dict hasil. `normal` hanya mengganti token yang aman (tidak ambigu)."""
    km = kamus()
    teks, fitur, log = pra_kamus(raw, masker)
    ms = _token(teks)
    out, pos, i = [], 0, 0
    ganti, ambigu, entitas, tdk_dikenal = [], [], [], []
    fitur_kata = collections.defaultdict(list)
    while i < len(ms):
        cocok = False
        for n in range(min(km.maks_n, len(ms) - i), 0, -1):
            if n > 1 and not all(teks[ms[j].end():ms[j + 1].start()] == " " for j in range(i, i + n - 1)):
                continue
            kunci = " ".join(ms[j].group().lower() for j in range(i, i + n))
            e = km.tabel.get(kunci)
            if e is None:
                continue
            tipe, baku, kat, amb, opsi = e
            a, b = ms[i].start(), ms[i + n - 1].end()
            asli = teks[a:b]
            out.append(teks[pos:a])
            if tipe == "ganti":
                out.append(baku)
                ganti.append((asli, baku))
            elif tipe == "entitas":
                entitas.append({"teks": asli, "arti": baku})
                out.append(baku if perluas_akronim else asli)
            elif tipe == "ambigu":
                if kunci not in ABAIKAN_AMBIGU:
                    ambigu.append({"teks": asli, "kemungkinan": opsi})
                out.append(asli)
            else:  # fitur
                fitur_kata[kat if kat in FITUR_KAT else "penanda"].append(kunci)
                if kat == "partikel" and not amb and buang_partikel:
                    pass
                else:
                    out.append(asli)
            pos, i, cocok = b, i + n, True
            break
        if not cocok:
            tl = ms[i].group().lower()
            if not tl.isdigit() and len(tl) >= 2 and tl not in km.dikenal:
                tdk_dikenal.append(tl)
            i += 1
    out.append(teks[pos:])
    normal = re.sub(r" {2,}", " ", "".join(out)).strip()
    normal = re.sub(r"\s+([,.;!?])", r"\1", normal)
    for emo, label in km.emoji.items():
        if emo in raw:
            fitur_kata["emoji"].append(emo)
    fitur["fitur_kata"] = dict(fitur_kata)
    toks_l = [m.group().lower() for m in _token(teks)]
    # pindai sensitif pada DUA versi teks: setelah pembersihan unicode saja (bentuk asli, mis. 'gamau')
    # dan setelah aturan (mis. 'tidak mau'), supaya frasa tidak lolos karena normalisasi
    t0 = (masker or mask_dasar)(_terapkan(raw, T0, []))
    tingkat, hit = sensitif().pindai([m.group().lower() for m in _token(t0)])
    t2, h2 = sensitif().pindai(toks_l)
    ada = {h["frasa"] for h in hit}
    hit += [h for h in h2 if h["frasa"] not in ada]
    for kandidat in (tingkat, t2):
        if kandidat and (tingkat is None or _URUT[kandidat] > _URUT[tingkat]):
            tingkat = kandidat
    frasa = []
    for n in range(2, km.maks_frasa + 1):
        for j in range(len(toks_l) - n + 1):
            e = km.frasa.get(tuple(toks_l[j:j + n]))
            if e:
                frasa.append({"teks": " ".join(toks_l[j:j + n]), "intent": sorted({b for b, _ in e}), "kategori": sorted({k for _, k in e})})
    return {"asli": raw, "normal": normal, "fitur": fitur, "pengganti": ganti, "ambigu": ambigu, "entitas": entitas,
            "tidak_dikenal": tdk_dikenal, "aturan_terpakai": log, "frasa_cocok": frasa,
            "sensitif": {"tingkat": tingkat, "hit": hit}, "perlu_review_manusia": bool(hit)}


# ------------------------------------------------------------------ alat korpus
def hitung_kunci(teks_pra):
    km = kamus()
    toks = [m.group().lower() for m in _token(teks_pra)]
    c = collections.Counter()
    for n in range(1, km.maks_n_semua + 1):
        for i in range(len(toks) - n + 1):
            k = tuple(toks[i:i + n])
            if k in km.semua_kunci:
                c[" ".join(k)] += 1
    return c


def laporan_oov(teks_list):
    """Token yang tidak dikenal kamus, urut frekuensi: kandidat entri baru."""
    cnt, konteks = collections.Counter(), {}
    for raw in teks_list:
        h = normalisasi(raw)
        for t in set(h["tidak_dikenal"]):
            cnt[t] += 1
            konteks.setdefault(t, raw[:90])
    rows = []
    for t, c in cnt.most_common():
        flag = []
        if not re.search(r"[aiueo]", t) and 2 <= len(t) <= 6:
            flag.append("tanpa_vokal")
        if re.search(r"\d", t):
            flag.append("ada_angka")
        if len(t) <= 3:
            flag.append("pendek")
        rows.append({"token": t, "jumlah_pesan": c, "tanda": "|".join(flag), "contoh_konteks": konteks[t]})
    return rows


def isi_frekuensi(teks_list, keluar):
    total = collections.Counter()
    for raw in teks_list:
        total.update(hitung_kunci(pra_kamus(raw)[0]))
    rows = _baca(F_LEX)
    for r in rows:
        r["frekuensi_korpus_karma"] = str(total.get(r["bentuk_tidak_baku"].lower(), 0))
    with open(keluar, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    return sum(1 for r in rows if r["frekuensi_korpus_karma"] != "0")


def _muat_korpus(path, kolom):
    if path.endswith(".txt"):
        with open(path, encoding="utf-8") as f:
            return [line.rstrip("\n") for line in f if line.strip()]
    with open(path, encoding="utf-8", newline="") as f:
        return [r[kolom] for r in csv.DictReader(f) if r.get(kolom, "").strip()]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="KARMA normalizer")
    ap.add_argument("teks", nargs="?", help="satu pesan untuk dinormalisasi")
    ap.add_argument("--file", help="korpus .csv (kolom --kolom) atau .txt (satu pesan per baris)")
    ap.add_argument("--kolom", default="text")
    ap.add_argument("--oov", help="tulis kandidat entri baru ke CSV ini")
    ap.add_argument("--isi-frekuensi", help="tulis salinan kamus dengan frekuensi_korpus_karma terisi ke CSV ini")
    ap.add_argument("--perluas-akronim", action="store_true")
    a = ap.parse_args()
    if a.file:
        korpus = _muat_korpus(a.file, a.kolom)
        if a.oov:
            rows = laporan_oov(korpus)
            with open(a.oov, "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=["token", "jumlah_pesan", "tanda", "contoh_konteks"])
                w.writeheader()
                w.writerows(rows)
            print(f"{len(korpus)} pesan | {len(rows)} token tidak dikenal -> {a.oov}")
        if a.isi_frekuensi:
            print(f"{isi_frekuensi(korpus, a.isi_frekuensi)} entri kamus muncul di korpus -> {a.isi_frekuensi}")
        if not (a.oov or a.isi_frekuensi):
            for raw in korpus:
                print(json.dumps(normalisasi(raw, perluas_akronim=a.perluas_akronim), ensure_ascii=False))
    elif a.teks:
        print(json.dumps(normalisasi(a.teks, perluas_akronim=a.perluas_akronim), ensure_ascii=False, indent=2))
    else:
        ap.print_help()
