"""TAHAP 0 — pipeline data primer manusia (kuesioner) + split anti-kebocoran.

Dua tahap, keduanya murni atas DataFrame (bisa diuji dengan fixture dummy):

1. `proses_mentah()` — membersihkan ekspor kuesioner mentah:
   - menyaring baris tanpa consent (`Q11`), teks kosong, dan duplikat;
   - menyamarkan PII lewat masking kanonik backend (`ml.research.pii.samarkan`);
   - mengganti identitas responden menjadi `respondent_id` ter-hash (zero PII
     di CSV hasil — kolom identitas mentah TIDAK pernah ditulis);
   - menandai `manual_pii_checked` (wajib `True` sebelum split final, kecuali
     `izinkan_belum_verifikasi=True` untuk uji/dummy);
   - menghitung Cohen's Kappa pra-adjudikasi `label_anotator_1` vs
     `label_anotator_2` + persentase kesepakatan mentah;
   - menghasilkan baris teranotasi `source="real"` sesuai `TAKSONOMI` 11 unit.

2. `split_per_responden()` + `tulis_split()` — memecah hasil menjadi
   train / val / **test_human_locked** memakai `GroupShuffleSplit` berbasis
   `respondent_id` (satu responden tidak pernah terbelah antar-split), menulis
   `checksum.sha256` untuk berkas terkunci, dan menolak menimpa berkas yang
   sudah ada kecuali `izinkan_timpa=True`.

Kunci proteksi:
- `data/splits/test_locked/` TIDAK PERNAH disentuh (jalur terkunci hanya
  `test_human_locked/`, dan itu pun ditulis di sini bukan dibaca isinya).
- Ringkasan TIDAK memuat teks keluhan mentah/tersamar — hanya hitungan.
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Sequence

import numpy as np
import pandas as pd

from ml.research.common import (
    RESEARCH_OUT,
    TAKSONOMI,
    assert_bukan_data_terkunci,
    profil_dataset,
    sha256_berkas,
    simpan_json,
)
from ml.research.pii import (
    Masker,
    buat_respondent_id,
    normalisasi_teks,
    samarkan,
)

ROOT = Path(__file__).resolve().parents[2]
DATA_PRIMARY = ROOT / "data" / "primary"
DATA_TEST_HUMAN = ROOT / "data" / "splits" / "test_human_locked"

# Kolom kanonik -> alias yang mungkin muncul di ekspor Google Form / anotasi.
ALIAS_KOLOM: dict[str, tuple[str, ...]] = {
    "teks": ("q1", "text_raw", "teks_keluhan", "keluhan", "teks", "isi"),
    "saringan": ("saringan", "saringan_awal", "kesediaan", "partisipasi"),
    "consent": ("q11", "persetujuan", "consent", "izin", "setuju"),
    "identitas": (
        "respondent_id",
        "responden",
        "identitas",
        "email",
        "nim",
        "no_hp",
        "telepon",
        "whatsapp",
        "kode_responden",
    ),
    "waktu": ("timestamp", "stempel waktu", "waktu pengisian", "waktu_submit"),
    "prodi": ("prodi", "program_studi", "jurusan"),
    "angkatan": ("angkatan", "tahun_angkatan", "tahun_masuk"),
    "q2": ("q2", "waktu_kejadian"),
    "q3": ("q3", "masih_terjadi"),
    "q4": ("q4", "tingkat_gangguan"),
    "q5": ("q5", "dampak"),
    "q6": ("q6", "urgensi"),
    "q7": ("q7", "sebaran"),
    "q8": ("q8", "status_pelaporan"),
    "q9": ("q9", "upaya"),
    "q10": ("q10", "info_tambahan"),
    "q12": ("q12", "saran"),
    "label_anotator_1": ("label_anotator_1", "anotator_1", "label_1", "label_a"),
    "label_anotator_2": ("label_anotator_2", "anotator_2", "label_2", "label_b"),
    "label_final": ("label_final", "target_biro", "label", "biro_final"),
    "secondary_topics": ("secondary_topics", "topik_sekunder", "topik"),
    "anotator_id": ("anotator_id", "id_anotator", "pemberi_label"),
    "manual_pii_checked": (
        "manual_pii_checked",
        "pii_checked",
        "verifikasi_manual",
        "manual_verified",
    ),
}

# Frasa khas pada header kalimat penuh Google Form Gelombang 2 (Lampiran 3).
# Dicocokkan pada header yang sudah dinormalisasi (huruf kecil, tanpa tanda baca).
KATA_KUNCI: dict[str, tuple[str, ...]] = {
    "teks": (
        "ceritakan masalah",
        "keluhan yang pernah anda alami",
        "masalah atau keluhan",
    ),
    "saringan": ("bersedia mengikuti penelitian",),
    "consent": (
        "digunakan sebagai bagian dari dataset",
        "dianonimkan",
    ),
    "prodi": ("program studi",),
    "angkatan": ("tahun berapa", "tahun masuk", "angkatan"),
    "q2": ("kapan masalah",),
    "q3": ("masih terjadi",),
    "q4": ("seberapa besar",),
    "q5": ("dampak yang anda rasakan",),
    "q6": ("segera ditangani",),
    "q7": ("mahasiswa lain",),
    "q8": ("sudah mencoba menyelesaikan", "melaporkan masalah"),
    "q9": ("apa yang sudah anda lakukan",),
    "q10": ("informasi lain",),
    "q12": ("saran atau masukan",),
    "identitas": ("kode responden", "respondent id", "alamat surel", "email", "nim"),
    "waktu": ("timestamp", "stempel waktu", "waktu pengisian"),
}

KOLOM_MINIMUM = ("teks", "consent")

YA = {"ya", "y", "yes", "true", "1", "setuju", "yes i agree", "saya setuju"}


def _ya(nilai: object) -> bool:
    """True bila jawaban bernilai persetujuan.

    Menangani dua bentuk ekspor Google Form:
    - kode pendek: "Ya" / "Tidak" / "1";
    - label opsi penuh: "Ya, saya bersedia" / "Ya, saya setuju".
    """
    teks = str(nilai).strip().lower()
    if teks in YA:
        return True
    return teks.startswith("ya") or teks.startswith("yes") or teks.startswith("setuju")
TIDAK = {"tidak", "n", "no", "false", "0", "tolak", "tidak setuju"}


# ------------------------------------------------------------------ helpers
class GalatSkema(ValueError):
    """Dilempar bila ekspor kuesioner tidak punya kolom minimum."""


def _normalisasi_header(nama: str) -> str:
    """Normalisasi header: huruf kecil, tanda baca -> spasi, spasi dirapatkan."""
    teks = str(nama).strip().lower()
    teks = re.sub(r"[^a-z0-9\s]+", " ", teks)
    return re.sub(r"\s+", " ", teks).strip()


def _deteksi_alias(kolom_ada: list[str]) -> dict[str, str]:
    """Petakan kolom kanonik -> nama kolom nyata (alias pendek ATAU header penuh).

    Google Form Gelombang 2 mengekspor header berupa kalimat pertanyaan penuh
    (Lampiran 3 v3.docx), bukan kode pendek Q1/Q11. Karena itu pencocokan
    dilakukan dua lapis:
      1. alias pendek (exact, case-insensitive), lalu
      2. frasa khas pada header yang sudah dinormalisasi.
    """
    peta: dict[str, str] = {}
    terpakai: set[str] = set()
    dinorm = {nama: _normalisasi_header(nama) for nama in kolom_ada}

    # Lapis 1: alias pendek (paling aman, didahulukan)
    for kanonik, kandidat in ALIAS_KOLOM.items():
        for nama in kolom_ada:
            if nama in terpakai:
                continue
            if nama.lower().strip() in kandidat:
                peta[kanonik] = nama
                terpakai.add(nama)
                break

    # Lapis 2: frasa khas pada header kalimat penuh
    for kanonik, frasa in KATA_KUNCI.items():
        if kanonik in peta:
            continue
        for nama in kolom_ada:
            if nama in terpakai:
                continue
            if any(f in dinorm[nama] for f in frasa):
                peta[kanonik] = nama
                terpakai.add(nama)
                break
    return peta


def muat_ekspor(path: str | Path) -> pd.DataFrame:
    """Muat ekspor kuesioner (CSV; XLSX butuh openpyxl — belum dideklarasikan)."""
    p = Path(path)
    if p.suffix.lower() in {".xlsx", ".xls"}:
        try:
            import openpyxl  # noqa: F401
        except ImportError as exc:  # pragma: no cover - bergantung lingkungan
            raise GalatSkema(
                f"Membaca {p.name} butuh `openpyxl` yang belum terpasang/dideklarasikan "
                "(Rule #8: tidak menambah dependensi tanpa persetujuan). Ekspor CSV "
                "dari Google Sheets lebih dulu, atau setujui penambahan openpyxl."
            ) from exc
        df = pd.read_excel(p)
    elif p.suffix.lower() == ".csv":
        df = pd.read_csv(p, dtype=str, keep_default_na=False)
    else:
        raise GalatSkema(f"Format tidak dikenal: {p.suffix} (hanya .csv/.xlsx).")
    return df


def proses_mentah(
    df: pd.DataFrame,
    masker: Masker | None = None,
    izinkan_belum_verifikasi: bool = False,
    simpan_teks_mentah: bool = False,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Bersihkan + samarkan + hash ekspor mentah menjadi data teranotasi siap pakai.

    Mendukung ekspor Google Form Gelombang 2 (header kalimat penuh, Lampiran 3):
    Saringan Awal, Prodi/Angkatan, Q1 (keluhan), Q2–Q10 & Q12 (metadata), dan
    Q11 (consent dataset). Dua consent diperlakukan terpisah:
      - Saringan Awal ("bersedia mengikuti penelitian") -> gugur bila bukan Ya;
      - Q11 ("dataset setelah dianonimkan") -> syarat inklusi wajib.

    Keluaran default ZERO PII: tanpa `text_raw`, tanpa kolom identitas; teks
    bebas (Q1, Q9, Q10, Q12) disamarkan; identitas responden diganti hash
    `respondent_id`. Sumber klaster dilaporkan jujur di
    `ringkasan["respondent_id_source"]` (identitas | timestamp | baris).
    """
    masker = masker or samarkan
    kolom_ada = [str(c) for c in df.columns]
    peta = _deteksi_alias(kolom_ada)

    for wajib in KOLOM_MINIMUM:
        if wajib not in peta:
            raise GalatSkema(
                f"Kolom '{wajib}' tidak ditemukan di ekspor. Kolom tersedia: {kolom_ada}. "
                f"Alias yang dicari: {ALIAS_KOLOM[wajib]}; frasa khas: "
                f"{KATA_KUNCI.get(wajib, ())}"
            )

    n_mentah = len(df)
    d = df.copy()

    # 1a. Saringan Awal (kesediaan ikut penelitian) — bila kolomnya ada.
    n_non_consent_saringan = 0
    if "saringan" in peta:
        ok_saringan = d[peta["saringan"]].map(_ya)
        n_non_consent_saringan = int((~ok_saringan).sum())
        d = d[ok_saringan].copy()

    # 1b. Consent dataset (Q11) — syarat inklusi wajib.
    mask_consent = d[peta["consent"]].map(_ya)
    n_consent_ok = int(mask_consent.sum())
    n_non_consent_q11 = int((~mask_consent).sum())
    d = d[mask_consent].copy()
    n_non_consent = n_non_consent_saringan + n_non_consent_q11

    # 2. Teks kosong.
    teks = d[peta["teks"]].fillna("").astype(str).map(lambda v: v.strip())
    mask_ada_teks = teks.map(lambda v: len(v) > 0)
    n_kosong = int((~mask_ada_teks).sum())
    d = d[mask_ada_teks].copy()
    teks = teks[mask_ada_teks]

    # 3. Penyamaran PII — Q1 dan teks bebas tambahan (Q9/Q10/Q12).
    masked_list = [masker(t) for t in teks.tolist()]
    kolom_teks_bebas = {"q9": "q9_upaya_masked", "q10": "q10_info_tambahan_masked",
                        "q12": "q12_saran_masked"}
    teks_bebas = {
        kanonik: (
            [masker(v) for v in d[peta[kanonik]].fillna("").astype(str).tolist()]
            if kanonik in peta
            else [""] * len(d)
        )
        for kanonik in kolom_teks_bebas
    }

    # 4. Duplikat (teks tersamar ternormalisasi).
    kunci = pd.Series(masked_list, index=d.index).map(normalisasi_teks)
    mask_unik = ~kunci.duplicated(keep="first")
    n_duplikat_dibuang = int((~mask_unik).sum())
    d = d[mask_unik].copy()
    mask_kekalan = mask_unik.to_numpy()
    masked_list = [m for m, keep in zip(masked_list, mask_kekalan) if keep]
    for kanonik in kolom_teks_bebas:
        teks_bebas[kanonik] = [
            v for v, keep in zip(teks_bebas[kanonik], mask_kekalan) if keep
        ]

    n_setelah_bersih = len(d)

    # 5. Label & agreement pra-adjudikasi.
    n_dinilai_kappa = 0
    kappa: float | None = None
    agreement: float | None = None
    label_1 = pd.Series([""] * len(d), index=d.index)
    label_2 = pd.Series([""] * len(d), index=d.index)
    if "label_anotator_1" in peta and "label_anotator_2" in peta:
        label_1 = d[peta["label_anotator_1"]].astype(str).map(lambda v: v.strip().upper())
        label_2 = d[peta["label_anotator_2"]].astype(str).map(lambda v: v.strip().upper())
        dua_ada = label_1.map(bool) & label_2.map(bool)
        n_dinilai_kappa = int(dua_ada.sum())
        if n_dinilai_kappa:
            agreement = float((label_1[dua_ada] == label_2[dua_ada]).mean())
            kappa = cohen_kappa_multi(label_1[dua_ada].tolist(), label_2[dua_ada].tolist())

    # 6. Hash identitas responden (zero PII). Sumber klaster dilaporkan jujur:
    #    identitas eksplisit > timestamp pengisian > per-baris (tanpa klaster).
    if "identitas" in peta:
        mentah_id = d[peta["identitas"]].astype(str).tolist()
        sumber_id = "identitas"
    elif "waktu" in peta:
        mentah_id = d[peta["waktu"]].astype(str).tolist()
        sumber_id = "timestamp"
    else:
        mentah_id = [""] * len(d)
        sumber_id = "baris"
    respondent_id = [
        buat_respondent_id(ident, cadangan=f"anon|{i}|{teks_masked}")
        for i, (ident, teks_masked) in enumerate(zip(mentah_id, masked_list))
    ]

    # 7. Kolom keluaran (tanpa PII mentah; identitas diganti hash).
    def _kol(kunci: str) -> pd.Series:
        if kunci in peta:
            # fillna: sel kosong CSV/XLSX -> "" (bukan string "nan")
            return d[peta[kunci]].fillna("").astype(str)
        return pd.Series([""] * len(d), index=d.index)

    hasil = pd.DataFrame(
        {
            "text_masked": masked_list,
            "respondent_id": respondent_id,
            "target_biro": _kol("label_final").map(lambda v: v.strip().upper()).values,
            "label_anotator_1": label_1.values,
            "label_anotator_2": label_2.values,
            "secondary_topics": _kol("secondary_topics").values,
            "anotator_id": _kol("anotator_id").values,
            "prodi": _kol("prodi").values,
            "angkatan": _kol("angkatan").values,
            # Metadata D2/D3 (Tabel 3.5) — non-PII, dipertahankan untuk analisis.
            "q2_waktu": _kol("q2").values,
            "q3_masih_terjadi": _kol("q3").values,
            "q4_gangguan": _kol("q4").values,
            "q5_dampak": _kol("q5").values,
            "q6_urgensi": _kol("q6").values,
            "q7_sebaran": _kol("q7").values,
            "q8_pelaporan": _kol("q8").values,
            "q9_upaya_masked": teks_bebas["q9"],
            "q10_info_tambahan_masked": teks_bebas["q10"],
            "q12_saran_masked": teks_bebas["q12"],
        }
    )
    hasil["source"] = "real"
    hasil["sensitive"] = hasil["target_biro"].map(lambda v: v == "PPKS")

    if simpan_teks_mentah:
        # Hanya untuk alur verifikasi manual; berkas harus di-gitignore.
        hasil.insert(0, "text_raw", _kol("teks").values)

    # 8. Verifikasi manual PII.
    if "manual_pii_checked" in peta:
        hasil["manual_pii_checked"] = (
            d[peta["manual_pii_checked"]].map(_ya).values
        )
    else:
        # Kolom verifikasi manual tidak ada: JANGAN pernah menandai True.
        # `izinkan_belum_verifikasi=True` hanya mengizinkan PENULISAN
        # processed.csv agar bisa dicek manusia; status tetap False sampai
        # kolom `manual_pii_checked` diisi eksplisit pada sumber.
        hasil["manual_pii_checked"] = False

    # 9. Ringkasan pembersihan (tanpa isi teks).
    belum = int((~hasil["manual_pii_checked"].astype(bool)).sum())
    ringkasan: dict[str, Any] = {
        "n_mentah": n_mentah,
        "n_non_consent_saringan": n_non_consent_saringan,
        "n_non_consent_q11": n_non_consent_q11,
        "n_non_consent_dibuang": n_non_consent,
        "n_konsent_ok": n_consent_ok,
        "n_kosong_dibuang": n_kosong,
        "n_duplikat_dibuang": n_duplikat_dibuang,
        "n_sah_setelah_bersih": n_setelah_bersih,
        "kappa_anotasi": kappa,
        "kesepakatan_mentah_persen": round(agreement * 100, 4) if agreement is not None else None,
        "n_dinilai_kappa": n_dinilai_kappa,
        "manual_pii_checked": int(hasil["manual_pii_checked"].astype(bool).sum()),
        "belum_verifikasi": belum,
        "respondent_id_source": sumber_id,
        "n_responden": int(hasil["respondent_id"].nunique()),
        "profil_source": profil_dataset(hasil["source"]),
        "zero_pii": "text_raw" not in hasil.columns,
        "kolom_keluaran": [str(c) for c in hasil.columns],
    }
    if belum:
        ringkasan["_peringatan"] = (
            f"{belum} baris belum `manual_pii_checked`; split final ditolak sampai "
            "verifikasi manual selesai (kecuali flag uji `izinkan_belum_verifikasi`)."
        )
    if sumber_id == "baris":
        ringkasan["_catatan_responden"] = (
            "Ekspor tidak memuat identitas responden maupun timestamp: setiap baris "
            "dianggap responden berbeda, sehingga split per-responden = split per-baris. "
            "Untuk klaster yang benar, sertakan kolom kode responden atau timestamp."
        )
    return hasil, ringkasan


def cohen_kappa_multi(a: Sequence[str], b: Sequence[str]) -> float | None:
    """Cohen's Kappa multi-kelas (satu nilai) antara dua daftar label.

    `kappa = (po - pe) / (1 - pe)` dengan po = agreement mentah dan pe =
    agreement yang diharapkan dari marginal masing-masing penilai. Mengembalikan
    None bila label kosong (tidak bisa diukur).
    """
    a = [str(x).strip().upper() for x in a]
    b = [str(x).strip().upper() for x in b]
    if len(a) != len(b):
        raise ValueError("Panjang daftar label tidak sama.")
    if len(a) == 0:
        return None
    n = len(a)
    kelas = sorted(set(a) | set(b))
    po = sum(1 for x, y in zip(a, b) if x == y) / n

    pe = 0.0
    for k in kelas:
        pa = sum(1 for x in a if x == k) / n
        pb = sum(1 for x in b if x == k) / n
        pe += pa * pb
    if abs(1.0 - pe) < 1e-12:
        return None  # agreement sempurna trivial; kappa tak terdefinisi
    return round((po - pe) / (1.0 - pe), 6)


# ---------------------------------------------------------------------- split
class SplitGagal(RuntimeError):
    """Dilempar bila split tidak memenuhi syarat (kebocoran / verifikasi manual)."""


def _split_stratified_group(
    kerja: pd.DataFrame, test_frac: float, val_frac: float, seed: int
) -> dict[str, pd.DataFrame]:
    """Split berstrata per KELAS DOMINAN responden, tanpa memecah responden.

    Untuk tiap kelas, responden diacak lalu dialokasikan ke test/val/train
    secara proporsional (minimal 1 responden per split bila kelas punya >= 3
    responden). Kelas dengan < 3 responden seluruhnya ke train dan dilaporkan
    sebagai peringatan — lebih baik jujur daripada mengarang dukungan.
    """
    rng = np.random.default_rng(seed)
    dominan = kerja.groupby("respondent_id")["target_biro"].agg(
        lambda nilai: nilai.value_counts().idxmax()
    )
    id_train: list[str] = []
    id_val: list[str] = []
    id_test: list[str] = []
    kelas_kurang: list[str] = []

    for kelas, grup in dominan.groupby(dominan):
        ids = list(grup.index)
        rng.shuffle(ids)
        n = len(ids)
        if n >= 3:
            n_test = max(1, int(round(n * test_frac)))
            n_val = max(1, int(round(n * val_frac)))
            if n_test + n_val >= n:  # jaga agar train tidak kosong
                n_test, n_val = max(1, n - 2), 1
        elif n == 2:
            n_test, n_val = 1, 0
        else:
            n_test, n_val = 0, 0
            kelas_kurang.append(str(kelas))
        id_test += ids[:n_test]
        id_val += ids[n_test : n_test + n_val]
        id_train += ids[n_test + n_val :]

    if not id_train:
        raise SplitGagal(
            "Stratifikasi kelompok gagal: train kosong. Tambah data atau matikan "
            "`stratifikasi_kelas`."
        )
    return {
        "train": kerja[kerja["respondent_id"].isin(id_train)].reset_index(drop=True),
        "val": kerja[kerja["respondent_id"].isin(id_val)].reset_index(drop=True),
        "test": kerja[kerja["respondent_id"].isin(id_test)].reset_index(drop=True),
        "kelas_kurang": kelas_kurang,
    }


def split_per_responden(
    df: pd.DataFrame,
    test_frac: float = 0.15,
    val_frac: float = 0.15,
    seed: int = 42,
    izinkan_belum_verifikasi: bool = False,
    stratifikasi_kelas: bool = False,
) -> dict[str, pd.DataFrame]:
    """Split train/val/test_human_locked berbasis `respondent_id`.

    Default: `GroupShuffleSplit` dua tahap (test vs sisa, lalu val vs train).
    `stratifikasi_kelas=True`: alokasi per kelas dominan responden agar kelas
    kritis (mis. PPKS) tidak bersupport 0 di val/test pada N kecil (≈300).
    Keduanya menjamin tidak ada `respondent_id` di lebih dari satu split.
    """
    from sklearn.model_selection import GroupShuffleSplit

    for kolom in ("respondent_id", "target_biro"):
        if kolom not in df.columns:
            raise SplitGagal(
                f"Kolom '{kolom}' tidak ada; jalankan proses_mentah() lebih dulu."
            )
    if "manual_pii_checked" in df.columns and not izinkan_belum_verifikasi:
        belum = int((~df["manual_pii_checked"].astype(bool)).sum())
        if belum:
            raise SplitGagal(
                f"{belum} baris belum `manual_pii_checked`; verifikasi manual dulu "
                "sebelum split final."
            )
    if not (0 < test_frac < 1) or not (0 < val_frac < 1) or test_frac + val_frac >= 1:
        raise SplitGagal("test_frac & val_frac harus di (0,1) dan totalnya < 1.")
    if len(df) < 3:
        raise SplitGagal("Data terlalu sedikit untuk di-split menjadi tiga bagian.")

    kerja = df.reset_index(drop=True)

    if stratifikasi_kelas:
        hasil = _split_stratified_group(kerja, test_frac, val_frac, seed)
        kelas_kurang = hasil.pop("kelas_kurang", [])
        verifikasi_tanpa_kebocoran(hasil["train"], hasil["val"], hasil["test"])
        hasil["_kelas_kurang"] = kelas_kurang
        return hasil

    y = kerja["target_biro"]
    g = kerja["respondent_id"]

    gss1 = GroupShuffleSplit(n_splits=1, test_size=test_frac, random_state=seed)
    idx_a, idx_b = next(gss1.split(kerja, y, groups=g))
    # GSS tidak menandai mana "test"; ambil partisi lebih kecil sebagai test.
    idx_test, idx_sisa = (idx_a, idx_b) if len(idx_a) <= len(idx_b) else (idx_b, idx_a)

    sisa = kerja.iloc[np.sort(idx_sisa)].reset_index(drop=True)
    val_dari_sisa = val_frac / max(1e-9, 1.0 - test_frac)
    val_dari_sisa = min(max(val_dari_sisa, 1.0 / len(sisa)), 0.9)
    gss2 = GroupShuffleSplit(n_splits=1, test_size=val_dari_sisa, random_state=seed)
    idx_val, idx_train = next(
        gss2.split(sisa, sisa["target_biro"], groups=sisa["respondent_id"])
    )

    train = sisa.iloc[np.sort(idx_train)].reset_index(drop=True)
    val = sisa.iloc[np.sort(idx_val)].reset_index(drop=True)
    test = kerja.iloc[np.sort(idx_test)].reset_index(drop=True)

    verifikasi_tanpa_kebocoran(train, val, test)
    return {"train": train, "val": val, "test": test}


def verifikasi_tanpa_kebocoran(
    train: pd.DataFrame, val: pd.DataFrame, test: pd.DataFrame
) -> None:
    """Pastikan himpunan `respondent_id` ketiga split SANGAT terpisah."""
    s_train = set(train["respondent_id"])
    s_val = set(val["respondent_id"])
    s_test = set(test["respondent_id"])
    bocor = (s_train & s_val) | (s_train & s_test) | (s_val & s_test)
    if bocor:
        raise SplitGagal(
            f"Kebocoran terdeteksi: {len(bocor)} respondent_id muncul di >1 split!"
        )


def dukungan_kelas(
    dfs: dict[str, pd.DataFrame], kritis: Sequence[str] = ("PPKS",)
) -> dict[str, Any]:
    """Dukungan (support) tiap kelas per split + peringatan kelas kritis kosong.

    Dipakai untuk memastikan pada N ≈ 300 tidak ada kelas krusial (PPKS) yang
    diam-diam bersupport 0 di val/test.
    """
    split_valid = [k for k in ("train", "val", "test") if k in dfs]
    tabel: dict[str, dict[str, int]] = {}
    for kelas in TAKSONOMI:
        tabel[kelas] = {
            nama: int((dfs[nama]["target_biro"] == kelas).sum()) for nama in split_valid
        }

    peringatan: list[str] = []
    for kelas in TAKSONOMI:
        for nama in ("val", "test"):
            if nama in tabel[kelas] and tabel[kelas][nama] == 0:
                if kelas in kritis:
                    peringatan.append(
                        f"KELAS KRITIS {kelas} bersupport 0 di {nama} — pertimbangkan "
                        "stratifikasi_kelas=True atau tambah data."
                    )
                else:
                    peringatan.append(f"Kelas {kelas} bersupport 0 di {nama}.")
    return {"per_kelas": tabel, "peringatan": peringatan}


def ringkas_split(dfs: dict[str, pd.DataFrame]) -> dict[str, Any]:
    """Ringkasan distribusi (tanpa teks) untuk ketiga split."""
    ringkas: dict[str, Any] = {"_catatan": "Tanpa teks keluhan; hanya hitungan & distribusi."}
    for nama, df in dfs.items():
        if not isinstance(df, pd.DataFrame):
            continue  # mis. kunci "_kelas_kurang"
        dist = df["target_biro"].value_counts().to_dict() if len(df) else {}
        ringkas[nama] = {
            "n": int(len(df)),
            "n_responden": int(df["respondent_id"].nunique()),
            "distribusi_kelas": {str(k): int(v) for k, v in dist.items()},
        }
    if "train" in dfs:
        dukungan = dukungan_kelas(dfs)
        ringkas["dukungan_kelas"] = dukungan["per_kelas"]
        ringkas["peringatan_kelas"] = dukungan["peringatan"]
    if dfs.get("_kelas_kurang"):
        ringkas["kelas_kurang_untuk_stratifikasi"] = list(dfs["_kelas_kurang"])
    return ringkas


def tulis_split(
    dfs: dict[str, pd.DataFrame],
    data_primary: Path | None = None,
    test_human_locked: Path | None = None,
    ringkasan_out: Path | None = None,
    izinkan_timpa: bool = False,
) -> dict[str, Path]:
    """Tulis train/val ke `data/primary/` dan test ke `data/splits/test_human_locked/`.

    Proteksi: menolak menimpa `test_human_locked/test.csv` yang sudah ada
    kecuali `izinkan_timpa=True`; menulis `checksum.sha256` untuk berkas terkunci.
    """
    base = Path(data_primary) if data_primary else DATA_PRIMARY
    base.mkdir(parents=True, exist_ok=True)
    terkunci = Path(test_human_locked) if test_human_locked else DATA_TEST_HUMAN
    terkunci.mkdir(parents=True, exist_ok=True)

    path_train = base / "train.csv"
    path_val = base / "val.csv"
    path_test = terkunci / "test.csv"

    if path_test.exists() and not izinkan_timpa:
        raise SplitGagal(
            f"{path_test} sudah ada. Menimpa berkas test terkunci butuh "
            "`izinkan_timpa=True` eksplisit (Aturan Wajib #1)."
        )

    assert_bukan_data_terkunci(path_test, final=True)  # hanya menulis folder terkunci
    dfs["train"].to_csv(path_train, index=False)
    dfs["val"].to_csv(path_val, index=False)
    dfs["test"].to_csv(path_test, index=False)

    checksum = terkunci / "checksum.sha256"
    checksum.write_text(f"{sha256_berkas(path_test)}  test.csv\n", encoding="utf-8")

    ringkas = ringkas_split(dfs)
    ringkas["checksum_sha256"] = checksum.read_text(encoding="utf-8").strip().split()[0]
    ringkas["berkas"] = {
        "train": str(path_train),
        "val": str(path_val),
        "test": str(path_test),
        "checksum": str(checksum),
    }
    path_ringkas = (
        Path(ringkasan_out)
        if ringkasan_out
        else RESEARCH_OUT / "primary_split_summary.json"
    )
    simpan_json(ringkas, path_ringkas.name, out_dir=path_ringkas.parent)
    return {
        "train": path_train,
        "val": path_val,
        "test": path_test,
        "checksum": checksum,
        "ringkasan": path_ringkas,
    }


def simpan_persiapan(
    hasil: pd.DataFrame,
    ringkasan: dict[str, Any],
    tujuan: Path,
    ringkasan_out: Path | None = None,
) -> Path:
    """Tulis CSV teranotasi (zero PII) + ringkasan persiapan.

    `ringkasan_out` default: di samping berkas keluaran (`<tujuan>/../ringkasan`),
    sehingga pemanggilan dari tes tidak menulis apa pun ke folder repo.
    CLI produksi meneruskan `experiments/results/research/primary_prepare_summary.json`.
    """
    tujuan = Path(tujuan)
    tujuan.parent.mkdir(parents=True, exist_ok=True)
    hasil.to_csv(tujuan, index=False)
    ringkasan = {
        **ringkasan,
        "berkas_output": str(tujuan),
        "checksum_output": sha256_berkas(tujuan),
    }
    path_ringkasan = (
        Path(ringkasan_out)
        if ringkasan_out
        else tujuan.parent / "primary_prepare_summary.json"
    )
    path_ringkasan.parent.mkdir(parents=True, exist_ok=True)
    simpan_json(ringkasan, path_ringkasan.name, out_dir=path_ringkasan.parent)
    return tujuan
