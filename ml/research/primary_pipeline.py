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

from pathlib import Path
from typing import Any, Sequence

import numpy as np
import pandas as pd

from ml.research.common import (
    RESEARCH_OUT,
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
    ),
    "prodi": ("prodi", "program_studi", "jurusan"),
    "angkatan": ("angkatan", "tahun_angkatan", "tahun_masuk"),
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

KOLOM_MINIMUM = ("teks", "consent")

YA = {"ya", "y", "yes", "true", "1", "setuju", "yes i agree", "saya setuju"}
TIDAK = {"tidak", "n", "no", "false", "0", "tolak", "tidak setuju"}


# ------------------------------------------------------------------ helpers
class GalatSkema(ValueError):
    """Dilempar bila ekspor kuesioner tidak punya kolom minimum."""


def _deteksi_alias(kolom_ada: list[str]) -> dict[str, str]:
    """Petakan kolom kanonik -> nama kolom yang benar-benar ada (case-insensitive)."""
    peta: dict[str, str] = {}
    for kanonik, kandidat in ALIAS_KOLOM.items():
        for nama in kolom_ada:
            if nama.lower().strip() in kandidat:
                peta[kanonik] = nama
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

    Mengembalikan (DataFrame hasil, ringkasan pembersihan).

    Keluaran default ZERO PII: kolom identitas mentah dibuang, `text_raw` TIDAK
    ditulis (hanya `text_masked`), identitas diganti `respondent_id` hash.
    `simpan_teks_mentah=True` menambahkan `text_raw` (untuk alur verifikasi
    manual PII) — gunakan hanya pada berkas yang di-gitignore.
    """
    masker = masker or samarkan
    kolom_ada = [str(c) for c in df.columns]
    peta = _deteksi_alias(kolom_ada)

    for wajib in KOLOM_MINIMUM:
        if wajib not in peta:
            raise GalatSkema(
                f"Kolom '{wajib}' tidak ditemukan di ekspor. Kolom tersedia: {kolom_ada}. "
                f"Alias yang dicari: {ALIAS_KOLOM[wajib]}"
            )

    n_mentah = len(df)
    d = df.copy()

    # 1. Consent (Q11).
    consent = d[peta["consent"]].astype(str).map(lambda v: v.strip().lower())
    mask_consent = consent.isin(YA)
    n_consent_ok = int(mask_consent.sum())
    n_non_consent = n_mentah - n_consent_ok
    d = d[mask_consent].copy()

    # 2. Teks kosong.
    teks = d[peta["teks"]].astype(str).map(lambda v: v.strip())
    mask_ada_teks = teks.map(lambda v: len(v) > 0)
    n_kosong = int((~mask_ada_teks).sum())
    d = d[mask_ada_teks].copy()
    teks = teks[mask_ada_teks]

    # 3. Penyamaran PII (masking kanonik backend).
    masked_list = [masker(t) for t in teks.tolist()]

    # 4. Duplikat (teks tersamar ternormalisasi).
    kunci = pd.Series(masked_list, index=d.index).map(normalisasi_teks)
    mask_unik = ~kunci.duplicated(keep="first")
    n_duplikat_dibuang = int((~mask_unik).sum())
    d = d[mask_unik].copy()
    # Sejajarkan posisional: masked_list dan mask_unik sama-sama mengikuti urutan
    # baris yang lolos filter di atas (bukan indeks asli DataFrame).
    mask_kekalan = mask_unik.to_numpy()
    masked_list = [m for m, keep in zip(masked_list, mask_kekalan) if keep]

    n_setelah_bersih = len(d)

    # 5. Label & agreement pra-adjudikasi (diinisialisasi lebih dulu supaya
    #    ringkasan tetap bisa dibuat walau kolom anotasi tidak ada).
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

    # 6. Hash identitas responden (zero PII di keluaran).
    mentah_id = (
        d[peta["identitas"]].astype(str).tolist() if "identitas" in peta else [""] * len(d)
    )
    respondent_id = [
        buat_respondent_id(ident, cadangan=f"anon|{i}|{teks_masked}")
        for i, (ident, teks_masked) in enumerate(zip(mentah_id, masked_list))
    ]

    # 7. Kolom keluaran (tanpa PII mentah; identitas diganti hash).
    def _kol(kunci: str) -> pd.Series:
        if kunci in peta:
            return d[peta[kunci]].astype(str)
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
            d[peta["manual_pii_checked"]]
            .astype(str)
            .map(lambda v: v.strip().lower())
            .isin(YA)
            .values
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
        "n_konsent_ok": n_consent_ok,
        "n_non_consent_dibuang": n_non_consent,
        "n_kosong_dibuang": n_kosong,
        "n_duplikat_dibuang": n_duplikat_dibuang,
        "n_sah_setelah_bersih": n_setelah_bersih,
        "kappa_anotasi": kappa,
        "kesepakatan_mentah_persen": round(agreement * 100, 4) if agreement is not None else None,
        "n_dinilai_kappa": n_dinilai_kappa,
        "manual_pii_checked": int(hasil["manual_pii_checked"].astype(bool).sum()),
        "belum_verifikasi": belum,
        "profil_source": profil_dataset(hasil["source"]),
        "zero_pii": "text_raw" not in hasil.columns,
        "kolom_keluaran": [str(c) for c in hasil.columns],
    }
    if belum:
        ringkasan["_peringatan"] = (
            f"{belum} baris belum `manual_pii_checked`; split final ditolak sampai "
            "verifikasi manual selesai (kecuali flag uji `izinkan_belum_verifikasi`)."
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


def split_per_responden(
    df: pd.DataFrame,
    test_frac: float = 0.15,
    val_frac: float = 0.15,
    seed: int = 42,
    izinkan_belum_verifikasi: bool = False,
) -> dict[str, pd.DataFrame]:
    """Split train/val/test_human_locked berbasis `respondent_id`.

    Memakai `GroupShuffleSplit` dua tahap (test vs sisa, lalu val vs train)
    sehingga tidak ada `respondent_id` di lebih dari satu split.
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



def ringkas_split(dfs: dict[str, pd.DataFrame]) -> dict[str, Any]:
    """Ringkasan distribusi (tanpa teks) untuk ketiga split."""
    ringkas: dict[str, Any] = {"_catatan": "Tanpa teks keluhan; hanya hitungan & distribusi."}
    for nama, df in dfs.items():
        dist = df["target_biro"].value_counts().to_dict() if len(df) else {}
        ringkas[nama] = {
            "n": int(len(df)),
            "n_responden": int(df["respondent_id"].nunique()),
            "distribusi_kelas": {str(k): int(v) for k, v in dist.items()},
        }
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
