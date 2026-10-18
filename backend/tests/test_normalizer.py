"""Uji otomatis KARMA normalizer.  Jalankan:  python -m unittest test_normalizer -v
Uji ini mengunci perilaku PENTING: angka tidak rusak, token ambigu tidak diganti buta,
hit sensitif selalu minta review manusia, dan data CSV tetap konsisten."""
import csv, os, re, tempfile, time, unittest

try:
    from app.services import normalizer as N
except ImportError:
    import normalizer as N

N_ = N.normalisasi


def norm(t, **kw):
    return N_(t, **kw)["normal"]


class TestAturan(unittest.TestCase):
    def test_zero_width_dan_negasi_terikat(self):
        self.assertIn("tidak bisa masuk", norm("ga\u200bbisa masuk"))

    def test_lantai_gedung_menara(self):
        n = norm("kelas di lt3 gdd")
        self.assertIn("lantai 3", n)
        self.assertIn("gedung D", n)
        self.assertIn("menara lantai 4", norm("menaraLt4"))

    def test_uang_dan_angka_tidak_rusak(self):
        n = norm("bayar 100rb dan 2jt, Rp1.500.000, 50k")
        for x in ("100000", "2000000", "1500000", "50000"):
            self.assertIn(x, n)
        self.assertIn("1000000", norm("nominal 1000000"))  # bug lama: 1000000 -> 10

    def test_jam_ipk_tanggal(self):
        self.assertIn("jam 10", norm("jam10"))
        self.assertIn("10:00 WIB", norm("10.00wib"))
        self.assertIn("IPK 3.5", norm("ipk3,5"))
        self.assertIn("tanggal 17", norm("tgl17"))
        self.assertIn("17 okt", norm("17okt"))
        self.assertIn("2 minggu", norm("2minggu"))

    def test_negasi_aman(self):
        self.assertEqual(norm("gaji dan gaya"), "gaji dan gaya")
        n = norm("gabisa gaada gamau")
        self.assertEqual(n.count("tidak"), 3)

    def test_regangan_dan_inggris_dilindungi(self):
        n = norm("bangeeettt")
        self.assertIn("sangat", n)
        self.assertNotIn("banget", n)
        self.assertEqual(norm("free"), "free")

    def test_tawa_dan_markup_wa(self):
        r = N_("wkwkwkwk parah")
        self.assertGreaterEqual(r["fitur"]["tawa"], 1)
        self.assertIn("wkwk", r["normal"])
        self.assertNotIn("*", norm("*penting* banget"))

    def test_tanda_baca_dan_leet(self):
        self.assertIn("mati, dosen", norm("mati,dosen"))
        self.assertIn("tagihan", norm("t4gihan"))


class TestKamus(unittest.TestCase):
    def test_ganti_dasar(self):
        self.assertEqual(norm("yg udh kmrn pdhl"), "yang sudah kemarin padahal")

    def test_multikata(self):
        self.assertIn("tidak ada", norm("gak ada"))
        self.assertIn("memberi tahu", norm("kasih tau"))

    def test_ambigu_tidak_diganti(self):
        r = N_("dr kmrn, pas uts")
        self.assertIn("dr", r["normal"])
        self.assertIn("pas", r["normal"])
        self.assertTrue({"dr", "pas"} <= {a["teks"] for a in r["ambigu"]})

    def test_entitas_tidak_diperluas_default(self):
        r = N_("krs saya error")
        self.assertIn("krs", r["normal"].lower())
        self.assertTrue(any(e["teks"].lower() == "krs" for e in r["entitas"]))
        self.assertIn("kartu rencana studi", norm("krs", perluas_akronim=True))

    def test_entri_tbd_tidak_dipakai(self):
        r = N_("postiga bima sita")
        self.assertEqual(r["pengganti"], [])
        self.assertEqual(r["normal"], "postiga bima sita")

    def test_partikel(self):
        r = N_("tolong dong sih")
        self.assertEqual(r["normal"], "tolong")
        self.assertIn("dong", r["fitur"]["fitur_kata"]["partikel"])
        self.assertIn("kok", norm("nilai kok belum keluar"))  # 'kok' ambigu -> tetap

    def test_penanda_dan_placeholder(self):
        r = N_("bro tolong")
        self.assertIn("bro", r["normal"])
        self.assertIn("bro", r["fitur"]["fitur_kata"].get("penanda", []))

    def test_masking_telp(self):
        r = N_("hubungi 081234567890 ya")
        self.assertIn("[TELP]", r["normal"])
        self.assertNotIn("081234567890", r["normal"])
        self.assertNotIn("telp", r["tidak_dikenal"])  # placeholder bukan kandidat entri baru

    def test_asli_tidak_ditimpa_dan_idempoten(self):
        for t in ["Kak, KRS gw gabisa dibuka dr kmrn!!!", "ult tutup cepet bgt wkwk", "tagihan 100rb kok naik"]:
            r = N_(t)
            self.assertEqual(r["asli"], t)
            self.assertEqual(N_(r["normal"])["normal"], r["normal"], f"tidak idempoten: {t}")

    def test_frasa_cocok_memberi_intent(self):
        r = N_("krs bentrok")
        self.assertTrue(any("jadwal kuliah bentrok" in f["intent"] for f in r["frasa_cocok"]))

    def test_input_aneh_tidak_crash(self):
        for t in ["", "   ", "😭🙏🙂", "!!!???", "a" * 5000, "\n\n", "[TELP]"]:
            self.assertIsInstance(N_(t)["normal"], str)


class TestSensitif(unittest.TestCase):
    def test_trigger_wajib_review(self):
        for t, tk in [("saya diperkosa", "sangat tinggi"), ("pengen bundir", "sangat tinggi"), ("dilecehin sama senior", "tinggi")]:
            r = N_(t)
            self.assertTrue(r["perlu_review_manusia"], t)
            self.assertEqual(r["sensitif"]["tingkat"], tk, t)

    def test_hiperbola_tetap_review(self):
        r = N_("mau mati nunggu nilai")
        self.assertTrue(r["perlu_review_manusia"])
        self.assertTrue(r["sensitif"]["hit"][0]["mungkin_hiperbola"])

    def test_keluhan_biasa_tidak_ditandai(self):
        for t in ["krs gabisa dibuka", "wifi lemot parah", "tagihan salah kok naik", "capek bgt sama skripsi"]:
            self.assertFalse(N_(t)["perlu_review_manusia"], t)

    def test_setiap_frasa_sensitif_memicu_dirinya_sendiri(self):
        rows = N._baca(N.F_SENS)
        gagal = [r["bentuk_tidak_baku"] for r in rows if not N_(r["bentuk_tidak_baku"])["perlu_review_manusia"]]
        self.assertEqual(gagal[:5], [], f"{len(gagal)} frasa sensitif tidak terdeteksi")


class TestKorpus(unittest.TestCase):
    def test_oov_dan_frekuensi(self):
        korpus = ["wifi lemot, krs gabisa dibuka", "krs error lagi xyzq", "xyzq lagi", "yg penting udh bayar"]
        oov = {r["token"]: r for r in N.laporan_oov(korpus)}
        self.assertEqual(oov["xyzq"]["jumlah_pesan"], 2)
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "kamus.csv")
            self.assertGreater(N.isi_frekuensi(korpus, out), 0)
            with open(out, encoding="utf-8") as fh:
                rows = {r["bentuk_tidak_baku"]: r for r in csv.DictReader(fh)}
            self.assertEqual(rows["yg"]["frekuensi_korpus_karma"], "1")
            self.assertEqual(rows["udh"]["frekuensi_korpus_karma"], "1")

    def test_kecepatan(self):
        t = time.time()
        for _ in range(1000):
            N_("Kak, KRS gw gabisa dibuka dr kmrn pdhl udh bayar!!! tolong dong wkwk")
        self.assertLess(time.time() - t, 15)


class TestIntegritasData(unittest.TestCase):
    HDR = {
        N.F_RULES: "id,nama_aturan,pola_regex,aksi_pengganti,contoh,catatan,status",
        N.F_AFFIX: "id,bentuk_informal,bentuk_baku,kata_dasar,pola_imbuhan,ambigu,catatan,status",
        N.F_LEX: "id,bentuk_tidak_baku,bentuk_baku,kategori,ambigu,catatan,sumber,status,frekuensi_korpus_karma",
        N.F_SENS: "id,bentuk_tidak_baku,bentuk_baku,kategori,ambigu,catatan,sumber,status,frekuensi_korpus_karma",
    }

    def test_skema_dan_id_unik(self):
        for f, h in self.HDR.items():
            with open(os.path.join(N.DATA_DIR, f), encoding="utf-8", newline="") as fh:
                rd = csv.reader(fh)
                self.assertEqual(",".join(next(rd)), h, f)
                ids = [r[0] for r in rd]
            self.assertEqual(len(ids), len(set(ids)), f)

    def test_semua_regex_valid(self):
        for r in N._baca(N.F_RULES):
            re.compile(r["pola_regex"])

    def test_kunci_kamus_huruf_kecil_dan_nilai_ambigu_valid(self):
        for f in (N.F_LEX, N.F_AFFIX, N.F_SENS):
            for r in N._baca(f):
                k = r.get("bentuk_tidak_baku") or r.get("bentuk_informal")
                self.assertEqual(k, k.lower(), f"{f}: {k}")
                self.assertIn(r["ambigu"], ("ya", "tidak"), f"{f}: {k}")

    def test_pengganti_tidak_kosong_untuk_tipe_ganti(self):
        for k, (tipe, baku, *_r) in N.kamus().tabel.items():
            if tipe == "ganti":
                self.assertTrue(baku.strip(), k)

    def test_token_ambigu_kunci_tidak_pernah_diganti_buta(self):
        for k in ["bak", "ta", "sp", "dl", "kp", "her", "pas", "kali", "dr"]:
            e = N.kamus().tabel.get(k)
            self.assertTrue(e is None or e[0] in ("ambigu", "fitur", "entitas"), k)



class TestKelengkapan(unittest.TestCase):
    """Mengunci SEMUA butir yang diminta tim agar tidak ada yang terlewat saat dataset berkembang."""
    PENDING = {"tbl"}  # makna belum dikonfirmasi tim; JANGAN diisi dengan tebakan

    def _tok(self):
        t = {r["bentuk_tidak_baku"] for r in N._baca(N.F_LEX)}
        return t | {r["bentuk_tidak_baku"] for r in N._baca(N.F_SENS)}

    def test_butir_kamus_yang_diminta(self):
        minta = ("kpn gmn knp krn bkk byr bls krm tny mnta lht bntr skrg kmrn bsk pdhl sdh blm utk dgn bgt tlg dftr msk kls mhs dsn "
                 "jujurly anw spill fomo burnout clueless kicep ygy mager gabut valid relate struggle overthinking bapuk zonk hadeh plisss "
                 "teu kumaha tos atuh punten euy ora pie piye wes wis nggih monggo opo "
                 "menara gdd postiga sita edom fastlearning fl sso bap baa bsp bti bak bima ditmawa ppks bpkpm bpkkpu humas ult "
                 "spp bpp va kip-k skp herreg dispensasi perwalian dospa dospem bak ta sp dl kp her pas bisa kali").split()
        minta += ["gd d", "gd e", "gde", "b202", "posko ult", "posko bsp", "portal sia", "satgas ppks", "red flag", "capek bgt"]
        hilang = [x for x in minta if x not in self._tok() and x not in self.PENDING]
        self.assertEqual(hilang, [])

    def test_token_ambigu_yang_diminta_ber_flag_ya(self):
        for x in "bak ta sp dl kp her pas bisa kali".split():
            baris = [r for r in N._baca(N.F_LEX) if r["bentuk_tidak_baku"] == x]
            self.assertTrue(baris and all(r["ambigu"] == "ya" for r in baris), x)

    def test_pola_imbuhan_yang_diminta(self):
        pola = {r["pola_imbuhan"] for r in N._baca(N.F_AFFIX)}
        for p in ["nge-", "ng-", "ny-", "m-", "n-", "-in", "-an", "-nya", "di-...-in", "nge-...-in", "ke-...-an", "di-...-kan", "ke-"]:
            self.assertIn(p, pola, p)
        inf = {r["bentuk_informal"] for r in N._baca(N.F_AFFIX)}
        for x in "kelock kehapus ketolak keblokir ketunda keinput keselip kedobel ketabrak".split():
            self.assertIn(x, inf, x)

    def test_typo_qwerty_untuk_istilah_yang_diminta(self):
        bk = collections_counter = {}
        for r in N._baca(N.F_LEX):
            if r["kategori"] == "typo_qwerty":
                bk[r["bentuk_baku"].lower()] = bk.get(r["bentuk_baku"].lower(), 0) + 1
        for w in "krs khs jadwal ujian skripsi dosen bayar tagihan proyektor internet wifi portal siakad".split():
            self.assertGreater(bk.get(w, 0), 0, w)

    def test_aturan_yang_diminta(self):
        nama = {r["nama_aturan"] for r in N._baca(N.F_RULES)}
        for x in ["lantai_angka", "gedung_huruf", "menara_lantai", "ruang_angka", "spasi_setelah_koma", "hapus_zero_width",
                  "nbsp_ke_spasi", "negasi_terikat", "banget_variasi", "woi_variasi", "jam_tanpa_spasi", "ribu_rb_k"]:
            self.assertIn(x, nama, x)


if __name__ == "__main__":
    unittest.main()
