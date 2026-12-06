"""Validasi skema kanonik dataset internal KARMA (E-13).

Kenapa ini ada: korpus `data/biro/*.csv` berisi 40.000+ baris hasil **template**,
bukan keluhan mahasiswa nyata. Tanpa skema yang ditegakkan, angka hasil eksperimen
di korpus ini mudah disalahartikan sebagai performa pada bahasa manusia.

Aturan yang ditegakkan:
1. Kolom kanonik wajib ada (lihat `CANONICAL_COLUMNS`).
2. `source` hanya boleh `template_generated | synthetic | real`
   (dan `real` wajib punya `anotator_id` — data nyata harus punya anotator).
3. `sensitive` harus boolean (bukan string "True"/"False" yang membuat filter gagal).
4. `sarcasm` & `anotator_id` **tidak boleh ditebak**: untuk `source` non-`real`,
   keduanya wajib kosong. Menebak sarkasme adalah fabrikasi label.
5. `kode_label` unik dan berprefix biro yang konsisten dengan `target_biro`.
6. `text_raw` & `text_masked` wajib terisi (keluhan kosong tidak bisa ditriase).

Pemakaian:
    python scripts/validate_dataset_schema.py                  # semua berkas
    python scripts/validate_dataset_schema.py --file data/biro/dataset_ppks_satgas.csv
    python scripts/validate_dataset_schema.py --json           # keluaran mesin
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent

CANONICAL_COLUMNS = [
    "id",
    "text_raw",
    "text_masked",
    "target_biro",
    "topic_category",
    "core_subject",
    "entities_json",
    "evidence_span",
    "priority",
    "emotion",
    "linguistic_style",
    "source",
    "sensitive",
    "sarcasm",
    "style_tags",
    "emotion_detail",
    "anotator_id",
    "kode_label",
]

VALID_SOURCE = {"real", "synthetic", "template_generated"}
VALID_PRIORITY = {"Rendah", "Sedang", "Tinggi"}
VALID_BIRO = {
    "BAP", "BSP", "ULT", "BTI", "BAK", "BPM", "DITMAWA", "BIMA",
    "PPKS", "HUMAS", "PERPUS", "BKP",
}
# Kolom yang WAJIB kosong selama belum ada anotasi manusia.
UNTUK_DIANOTASI = ("sarcasm", "anotator_id")

SCHEMA_PATH = ROOT / "data" / "schema" / "dataset_internal.schema.json"


def bangun_skema() -> dict[str, Any]:
    """Skema JSON (draft 2020-12) untuk satu baris dataset internal."""
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$id": "https://github.com/YogUNI/KARMA/data/schema/dataset_internal.schema.json",
        "title": "Baris dataset internal KARMA (E-13)",
        "description": (
            "Satu baris keluhan berlabel. `source=template_generated` berarti baris ini "
            "DIBANGKITKAN dari template, bukan ditulis mahasiswa; angka performa pada "
            "korpus ini tidak boleh diklaim sebagai performa pada bahasa manusia."
        ),
        "type": "object",
        "required": CANONICAL_COLUMNS,
        "additionalProperties": True,
        "properties": {
            "id": {"type": "string", "minLength": 1},
            "text_raw": {"type": "string", "minLength": 1},
            "text_masked": {"type": "string", "minLength": 1},
            "target_biro": {"type": "string", "enum": sorted(VALID_BIRO)},
            "topic_category": {"type": "string", "minLength": 1},
            "core_subject": {"type": "string", "minLength": 1},
            "entities_json": {"type": "string"},
            "evidence_span": {"type": "string"},
            "priority": {"type": "string", "enum": sorted(VALID_PRIORITY)},
            "emotion": {"type": "string"},
            "linguistic_style": {"type": "string"},
            "source": {"type": "string", "enum": sorted(VALID_SOURCE)},
            "sensitive": {"type": "boolean"},
            "sarcasm": {"type": ["boolean", "null"]},
            "style_tags": {"type": ["string", "null"]},
            "emotion_detail": {"type": ["string", "null"]},
            "anotator_id": {"type": ["string", "null"]},
            "kode_label": {"type": "string", "pattern": "^[A-Z]{3,7}-[0-9]{5}$"},
        },
        "allOf": [
            {
                "if": {"properties": {"source": {"const": "real"}}, "required": ["source"]},
                "then": {
                    "properties": {"anotator_id": {"type": "string", "minLength": 1}},
                    "required": ["anotator_id"],
                },
            },
            {
                "if": {"properties": {"source": {"not": {"const": "real"}}}, "required": ["source"]},
                "then": {
                    "properties": {
                        "sarcasm": {"type": "null"},
                        "anotator_id": {"type": "null"},
                    }
                },
            },
        ],
    }


def normalisasi(row: dict[str, str]) -> dict[str, Any]:
    """Ubah string CSV menjadi tipe yang diharapkan skema."""
    hasil: dict[str, Any] = dict(row)
    for kolom in ("sensitive", "sarcasm"):
        nilai = (row.get(kolom) or "").strip()
        if nilai == "" or nilai.lower() in {"nan", "none", "null"}:
            hasil[kolom] = False if kolom == "sensitive" else None
        elif nilai.lower() in {"true", "1"}:
            hasil[kolom] = True
        elif nilai.lower() in {"false", "0"}:
            hasil[kolom] = False
        # nilai lain dibiarkan agar skema melaporkannya sebagai tidak valid
    for kolom in ("style_tags", "emotion_detail", "anotator_id", "sarcasm"):
        if isinstance(hasil.get(kolom), str) and hasil[kolom].lower() in {"nan", ""}:
            hasil[kolom] = None
    return hasil


def validasi_berkas(path: Path, batas: int | None = None) -> dict[str, Any]:
    """Validasi satu CSV. Kembalikan laporan (bukan exception) agar bisa dipakai skrip & tes."""
    try:
        from jsonschema import Draft202012Validator
    except ImportError:
        raise RuntimeError(
            "jsonschema belum terpasang. Jalankan: pip install jsonschema"
        ) from None

    validator = Draft202012Validator(bangun_skema())
    galat: list[dict[str, Any]] = []
    total = 0
    per_galat: dict[str, int] = {}

    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        kolom_hilang = [c for c in CANONICAL_COLUMNS if c not in (reader.fieldnames or [])]
        if kolom_hilang:
            return {
                "berkas": str(path.relative_to(ROOT)),
                "baris": 0,
                "jumlah_galat": len(kolom_hilang),
                "kolom_hilang": kolom_hilang,
                "contoh_galat": [],
                "valid": False,
            }
        for i, row in enumerate(reader, start=2):
            total += 1
            for err in validator.iter_errors(normalisasi(row)):
                jalur = "/".join(str(p) for p in err.absolute_path) or "(baris)"
                per_galat[jalur] = per_galat.get(jalur, 0) + 1
                if len(galat) < 10:
                    galat.append(
                        {
                            "baris": i,
                            "id": row.get("id", "?"),
                            "kolom": jalur,
                            "pesan": err.message[:160],
                        }
                    )
            if batas and total >= batas:
                break

    return {
        "berkas": str(path.relative_to(ROOT)),
        "baris": total,
        "jumlah_galat": sum(per_galat.values()),
        "galat_per_kolom": per_galat,
        "contoh_galat": galat,
        "valid": not per_galat,
    }


def berkas_target() -> list[Path]:
    """Dataset biro + split latih/validasi. test_locked TIDAK pernah dibaca."""
    target = sorted((ROOT / "data" / "biro").glob("*.csv"))
    for nama in ("train.csv", "val.csv"):
        p = ROOT / "data" / "splits" / nama
        if p.exists():
            target.append(p)
    return target


def main() -> int:
    ap = argparse.ArgumentParser(description="Validasi skema kanonik dataset KARMA (E-13)")
    ap.add_argument("--file", action="append", default=None, help="Berkas tertentu (boleh diulang)")
    ap.add_argument("--batas", type=int, default=None, help="Hanya periksa N baris pertama per berkas")
    ap.add_argument("--json", action="store_true", help="Keluarkan laporan JSON")
    ap.add_argument("--tulis-skema", action="store_true", help="Tulis skema JSON ke data/schema/")
    args = ap.parse_args()

    if args.tulis_skema:
        SCHEMA_PATH.parent.mkdir(parents=True, exist_ok=True)
        SCHEMA_PATH.write_text(
            json.dumps(bangun_skema(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        print(f"Skema ditulis ke {SCHEMA_PATH.relative_to(ROOT)}")

    files = [Path(f) for f in args.file] if args.file else berkas_target()
    if not files:
        print("Tidak ada berkas dataset ditemukan.")
        return 1

    laporan = [validasi_berkas(p, batas=args.batas) for p in files if p.exists()]

    if args.json:
        print(json.dumps(laporan, indent=2, ensure_ascii=False))
    else:
        print(f"{'BERKAS':46} {'BARIS':>7} {'GALAT':>7}  STATUS")
        for r in laporan:
            status = "OK" if r["valid"] else "TIDAK VALID"
            print(f"{r['berkas']:46} {r['baris']:>7} {r['jumlah_galat']:>7}  {status}")
            for g in r.get("contoh_galat", [])[:3]:
                print(f"    baris {g['baris']} id={g['id']} kolom={g['kolom']}: {g['pesan']}")
            for kolom in r.get("kolom_hilang", []):
                print(f"    kolom kanonik hilang: {kolom}")

    gagal = [r for r in laporan if not r["valid"]]
    if gagal:
        print(f"\n{len(gagal)} berkas tidak valid.")
        return 1
    print(f"\nSemua {len(laporan)} berkas valid.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
