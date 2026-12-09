"""Tes TAHAP 0 — pipeline data primer (persiapan + split anti-kebocoran).

Semua tes memakai fixture dummy di `tmp_path`; tidak ada data asli, tidak ada
`data/splits/test_locked/` atau `test_human_locked` nyata yang disentuh, dan
tidak ada model/GPU.

Yang dikunci:
1. Penyaringan: `Q11=Tidak` dibuang, duplikat teks dibuang, teks kosong dibuang;
   ringkasan mencatat n_mentah / n_non_consent_dibuang / n_duplikat_dibuang / n_sah.
2. Masking: nama, NIM, kontak, email hilang dari keluaran; `respondent_id`
   ter-hash (hex 16), tanpa PII mentah; keluaran default zero-PII (tanpa text_raw).
3. Cohen's Kappa: cocok dengan hitungan manual untuk kasus multi-kelas.
4. GroupShuffleSplit: `respondent_id` yang sama TIDAK PERNAH muncul di dua split
   (dicek lintas beberapa seed); `manual_pii_checked=False` menolak split final.
5. Checksum `test_human_locked` tercipta, stabil, dan menolak timpa tanpa izin.
"""
import hashlib
import json
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ml.research import primary_pipeline as pp  # noqa: E402


# --------------------------------------------------------------- fixture
def _ekspor(n_responden: int = 8, per_responden: int = 3) -> pd.DataFrame:
    """Ekspor kuesioner dummy: Q1/Q11/Email + anotasi ganda + label final."""
    biro = ["BAK", "BAP", "BSP", "BTI", "BIMA", "PPKS", "PERPUS", "ULT"]
    baris = []
    for r in range(n_responden):
        for j in range(per_responden):
            k = biro[r % len(biro)]
            baris.append(
                {
                    "Q1": f"Aduan {k} nomor {j} dari responden {r}",
                    "Q11": "Ya",
                    "Email": f"mhs{r}@example.com",
                    "label_anotator_1": k,
                    "label_anotator_2": k,
                    "label_final": k,
                    "secondary_topics": "ukt" if k == "BAK" else "",
                    "anotator_id": "lukman",
                }
            )
    return pd.DataFrame(baris)


# ------------------------------------------------------- 1. penyaringan
def test_izin_belum_verifikasi_tidak_menandai_true():
    """`izinkan_belum_verifikasi` hanya mengizinkan penulisan, BUKAN verifikasi.

    Kolom `manual_pii_checked` yang tidak ada di sumber wajib tetap False,
    walau pemanggil memakai izin tulis (agar data belum terverifikasi tidak
    pernah dianggap selesai).
    """
    df = pd.DataFrame(
        [{"Q1": "UKT naik tanpa penjelasan", "Q11": "Ya", "label_final": "BAK"}]
    )
    hasil, ring = pp.proses_mentah(df, izinkan_belum_verifikasi=True)

    assert "manual_pii_checked" in hasil.columns
    assert hasil["manual_pii_checked"].dtype == bool
    assert (~hasil["manual_pii_checked"]).all(), "status tidak boleh otomatis True"
    assert ring["manual_pii_checked"] == 0
    assert ring["belum_verifikasi"] == len(hasil)
    assert "_peringatan" in ring

    # Split final tetap ditolak tanpa izin eksplisit pada tahap split.
    with pytest.raises(pp.SplitGagal, match="manual_pii_checked"):
        pp.split_per_responden(hasil)


def test_izinkan_belum_verifikasi_menulis_berkas_tanpa_menandai(tmp_path):
    """CLI-level: berkas boleh ditulis dengan izin, isinya tetap False."""
    df = pd.DataFrame(
        [
            {"Q1": "UKT naik", "Q11": "Ya", "label_final": "BAK"},
            {"Q1": "AC mati", "Q11": "Ya", "label_final": "BSP"},
        ]
    )
    hasil, ring = pp.proses_mentah(df, izinkan_belum_verifikasi=True)
    tujuan = pp.simpan_persiapan(hasil, ring, tmp_path / "processed.csv")

    dibaca = pd.read_csv(tujuan)
    assert "manual_pii_checked" in dibaca.columns
    assert dibaca["manual_pii_checked"].astype(str).str.lower().isin(["false", "0"]).all()


def test_kolom_manual_pii_checked_dari_sumber_dihormati():
    df = pd.DataFrame(
        [
            {"Q1": "satu", "Q11": "Ya", "label_final": "BAK", "manual_pii_checked": "Ya"},
            {"Q1": "dua", "Q11": "Ya", "label_final": "BSP", "manual_pii_checked": "Tidak"},
        ]
    )
    hasil, ring = pp.proses_mentah(df)
    assert hasil["manual_pii_checked"].tolist() == [True, False]
    assert ring["manual_pii_checked"] == 1
    assert ring["belum_verifikasi"] == 1


def test_menyaring_non_consent_duplikat_dan_kosong():
    df = pd.DataFrame(
        [
            {"Q1": "UKT naik tanpa penjelasan", "Q11": "Ya", "label_final": "BAK"},
            {"Q1": "UKT naik tanpa penjelasan", "Q11": "Ya", "label_final": "BAK"},  # duplikat
            {"Q1": "Portal error", "Q11": "Tidak", "label_final": "BAP"},  # non-consent
            {"Q1": "   ", "Q11": "Ya", "label_final": "BSP"},  # kosong
            {"Q1": "AC mati", "Q11": "ya", "label_final": "BSP"},
        ]
    )
    hasil, ring = pp.proses_mentah(df, izinkan_belum_verifikasi=True)

    assert ring["n_mentah"] == 5
    assert ring["n_non_consent_dibuang"] == 1
    assert ring["n_kosong_dibuang"] == 1
    assert ring["n_duplikat_dibuang"] == 1
    assert ring["n_sah_setelah_bersih"] == 2
    assert len(hasil) == 2
    assert set(hasil["target_biro"]) == {"BAK", "BSP"}


def test_menolak_ekspor_tanpa_kolom_wajib():
    df = pd.DataFrame([{"foo": "x", "bar": "y"}])
    with pytest.raises(pp.GalatSkema, match="teks"):
        pp.proses_mentah(df)


# ------------------------------------------------------------ 2. masking
def test_masking_menghilangkan_pii_dan_hash_responden():
    df = pd.DataFrame(
        [
            {
                "Q1": (
                    "Halo nama saya Budi Santoso, NIM 41524010010, "
                    "email budi.santoso@example.com, WA 081234567890. UKT saya naik."
                ),
                "Q11": "Ya",
                "Email": "budi.santoso@example.com",
                "label_final": "BAK",
            },
            {
                "Q1": "AC ruang D-202 mati, hubungi 081298765432",
                "Q11": "Ya",
                "Email": "siti@example.com",
                "label_final": "BSP",
            },
        ]
    )
    hasil, ring = pp.proses_mentah(df, izinkan_belum_verifikasi=True)
    teks = hasil.to_csv(index=False)

    # Tidak ada PII yang lolos
    assert "Budi Santoso" not in teks
    assert "41524010010" not in teks
    assert "budi.santoso@example.com" not in teks
    assert "081234567890" not in teks
    assert "081298765432" not in teks
    assert "example.com" not in teks

    # Placeholder masking muncul
    assert any(t in teks for t in ("[NAMA]", "[NIM]", "[EMAIL]", "[TELP]"))

    # respondent_id = hash hex 16; identitas berbeda -> hash berbeda
    assert hasil["respondent_id"].str.fullmatch(r"[0-9a-f]{16}").all()
    assert hasil["respondent_id"].nunique() == 2

    # Zero PII: text_raw tidak ditulis secara default
    assert ring["zero_pii"] is True
    assert "text_raw" not in hasil.columns


def test_hash_responden_stabil_dan_kolom_identitas_tidak_ada():
    df = pd.DataFrame(
        [
            {"Q1": "Keluhan satu", "Q11": "Ya", "Email": "Sama@Example.com", "label_final": "BAK"},
            {"Q1": "Keluhan dua", "Q11": "Ya", "Email": "sama@example.com", "label_final": "BAP"},
        ]
    )
    hasil, _ = pp.proses_mentah(df, izinkan_belum_verifikasi=True)

    assert "Email" not in hasil.columns
    # Normalisasi huruf kecil -> email sama menghasilkan id sama
    assert hasil["respondent_id"].nunique() == 1


def test_opsi_simpan_teks_mentah_untuk_verifikasi():
    df = pd.DataFrame([{"Q1": "NIM 41524010010 UKT naik", "Q11": "Ya", "label_final": "BAK"}])
    hasil, ring = pp.proses_mentah(
        df, izinkan_belum_verifikasi=True, simpan_teks_mentah=True
    )
    assert "text_raw" in hasil.columns
    assert ring["zero_pii"] is False
    # Teks tersamar tetap tersedia & bersih
    assert "[NIM]" in hasil["text_masked"].iloc[0]


# ------------------------------------------------------ 3. Cohen's Kappa
def test_cohen_kappa_cocok_hitungan_manual():
    # a1: BAK,BAP,BSP,PPKS ; a2: BAK,BAP,BSP,BIMA -> po=0.75, pe=0.1875
    kappa = pp.cohen_kappa_multi(
        ["BAK", "BAP", "BSP", "PPKS"], ["BAK", "BAP", "BSP", "BIMA"]
    )
    assert kappa == pytest.approx(0.692308, abs=1e-6)

    # Kesepakatan sempurna -> kappa 1.0
    assert pp.cohen_kappa_multi(["BAK", "BSP"], ["BAK", "BSP"]) == pytest.approx(1.0)


def test_kappa_dimasukkan_ke_ringkasan():
    df = pd.DataFrame(
        [
            {"Q1": "satu", "Q11": "Ya", "label_anotator_1": "BAK", "label_anotator_2": "BAK", "label_final": "BAK"},
            {"Q1": "dua", "Q11": "Ya", "label_anotator_1": "BAK", "label_anotator_2": "BAP", "label_final": "BAK"},
            {"Q1": "tiga", "Q11": "Ya", "label_anotator_1": "BAP", "label_anotator_2": "BAP", "label_final": "BAP"},
            {"Q1": "empat", "Q11": "Ya", "label_anotator_1": "BAP", "label_anotator_2": "BSP", "label_final": "BAP"},
        ]
    )
    _, ring = pp.proses_mentah(df, izinkan_belum_verifikasi=True)
    assert ring["n_dinilai_kappa"] == 4
    assert ring["kesepakatan_mentah_persen"] == pytest.approx(50.0)
    # po=0.5; pe = 0.5*0.25 (BAK) + 0.5*0.5 (BAP) = 0.375 -> kappa = 0.2
    assert ring["kappa_anotasi"] == pytest.approx(0.2)


def test_kappa_menolak_panjang_beda():
    with pytest.raises(ValueError):
        pp.cohen_kappa_multi(["BAK"], ["BAK", "BAP"])


# ------------------------------------------------ 4. split tanpa kebocoran
@pytest.mark.parametrize("seed", [1, 7, 42, 2024])
def test_split_tidak_pernah_memecah_responden(seed):
    hasil, _ = pp.proses_mentah(_ekspor(n_responden=10, per_responden=4),
                                izinkan_belum_verifikasi=True)
    splits = pp.split_per_responden(hasil, seed=seed, izinkan_belum_verifikasi=True)

    set_train = set(splits["train"]["respondent_id"])
    set_val = set(splits["val"]["respondent_id"])
    set_test = set(splits["test"]["respondent_id"])

    assert not (set_train & set_val), f"seed {seed}: responden bocor train<->val"
    assert not (set_train & set_test), f"seed {seed}: responden bocor train<->test"
    assert not (set_val & set_test), f"seed {seed}: responden bocor val<->test"
    assert len(set_train | set_val | set_test) == hasil["respondent_id"].nunique()

    # Semua baris satu responden berada utuh di satu split saja
    peta = {}
    for nama, sub in splits.items():
        for rid in set(sub["respondent_id"]):
            peta.setdefault(rid, set()).add(nama)
    assert all(len(v) == 1 for v in peta.values())


def test_split_menolak_tanpa_verifikasi_manual():
    hasil, _ = pp.proses_mentah(_ekspor(n_responden=5), izinkan_belum_verifikasi=False)
    assert (~hasil["manual_pii_checked"]).all()
    with pytest.raises(pp.SplitGagal, match="manual_pii_checked"):
        pp.split_per_responden(hasil)


def test_verifikasi_tanpa_kebocoran_mendeteksi_kebocoran():
    df = pd.DataFrame(
        {
            "respondent_id": ["a", "a", "b"],
            "target_biro": ["BAK", "BAK", "BAP"],
            "manual_pii_checked": [True, True, True],
        }
    )
    with pytest.raises(pp.SplitGagal, match="Kebocoran"):
        pp.verifikasi_tanpa_kebocoran(df.iloc[:2], df.iloc[1:], df.iloc[2:])


# --------------------------------------------- 5. checksum test_human_locked
def test_tulis_split_menulis_checksum_dan_menolak_timpa(tmp_path):
    hasil, _ = pp.proses_mentah(_ekspor(n_responden=8), izinkan_belum_verifikasi=True)
    splits = pp.split_per_responden(hasil, izinkan_belum_verifikasi=True)

    paths = pp.tulis_split(
        splits,
        data_primary=tmp_path / "primary",
        test_human_locked=tmp_path / "test_human_locked",
        ringkasan_out=tmp_path / "ringkasan.json",
    )

    assert paths["train"].exists() and paths["val"].exists() and paths["test"].exists()
    assert paths["checksum"].exists()

    isi_checksum = paths["checksum"].read_text(encoding="utf-8").strip()
    hash_tercatat, nama = isi_checksum.split()
    assert nama == "test.csv"
    assert hash_tercatat == hashlib.sha256(paths["test"].read_bytes()).hexdigest()

    # Ringkasan: tanpa teks keluhan, hanya distribusi
    ringkas = json.loads(paths["ringkasan"].read_text(encoding="utf-8"))
    assert ringkas["test"]["n"] == len(splits["test"])
    assert "text" not in json.dumps(ringkas).lower().replace("teks keluhan", "")

    # Menimpa tanpa izin -> ditolak, isi tidak berubah
    isi_sebelum = paths["test"].read_bytes()
    with pytest.raises(pp.SplitGagal, match="sudah ada"):
        pp.tulis_split(
            splits,
            data_primary=tmp_path / "primary",
            test_human_locked=tmp_path / "test_human_locked",
            ringkasan_out=tmp_path / "ringkasan.json",
        )
    assert paths["test"].read_bytes() == isi_sebelum

    # Dengan izin -> boleh, checksum ikut stabil (data sama -> hash sama)
    pp.tulis_split(
        splits,
        data_primary=tmp_path / "primary",
        test_human_locked=tmp_path / "test_human_locked",
        ringkasan_out=tmp_path / "ringkasan.json",
        izinkan_timpa=True,
    )
    assert paths["checksum"].read_text(encoding="utf-8").strip().split()[0] == hash_tercatat


def test_checksum_stabil_antar_penulisan_ulang(tmp_path):
    hasil, _ = pp.proses_mentah(_ekspor(n_responden=6), izinkan_belum_verifikasi=True)
    splits = pp.split_per_responden(hasil, izinkan_belum_verifikasi=True)

    p1 = pp.tulis_split(
        splits,
        data_primary=tmp_path / "p1",
        test_human_locked=tmp_path / "t1",
        ringkasan_out=tmp_path / "r1.json",
    )
    h1 = p1["checksum"].read_text(encoding="utf-8").strip()

    p2 = pp.tulis_split(
        splits,
        data_primary=tmp_path / "p2",
        test_human_locked=tmp_path / "t2",
        ringkasan_out=tmp_path / "r2.json",
    )
    h2 = p2["checksum"].read_text(encoding="utf-8").strip()

    assert h1 == h2, "Data split sama -> checksum harus identik"
