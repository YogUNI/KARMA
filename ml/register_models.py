"""Registri artefak model (E-16) — hash + versi + metrik penentu promosi.

Kenapa perlu: tanpa registri, tidak ada cara membuktikan bobot mana yang benar-benar
di-deploy, dari data apa ia dilatih, dan dengan metrik apa ia dipilih. Ini juga
mencegah "promosi diam-diam" bobot yang kalah pada uji bahasa manusia.

Isi tiap entri:
    id, jalur, sha256, ukuran_byte, dilatih_pada, metrik, status (production|candidate|rejected),
    alasan_status, tanggal_daftar

Pemakaian:
    python ml/register_models.py               # daftar ulang semua artefak yang ada
    python ml/register_models.py --check       # VERIFIKASI hash entri yang sudah ada
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REGISTRY = ROOT / "ml" / "registry.json"
RESULTS = ROOT / "experiments" / "results"

# Artefak yang didaftarkan beserta status & alasan (diambil dari eksperimen nyata).
ARTEFAK = [
    {
        "id": "indobert-best-model",
        "jalur": "ml/indobert/weights/best_model",
        "status": "production",
        "alasan_status": (
            "Model yang benar-benar dipakai backend. Dipilih karena performa pada teks "
            "manusia lebih baik (72% holdout) dibanding model retraining grouped (64%)."
        ),
        "dilatih_pada": "split lama (train/val), sebelum E-14",
        "sumber_metrik": "experiments/results/indobert_retraining_decision.json",
        "metrik": {"template_test": 0.9999, "manusia_holdout": 0.72, "manusia_tuning": 0.817},
    },
    {
        "id": "indobert-grouped-v1",
        "jalur": "ml/indobert/weights/grouped_v1",
        "status": "rejected",
        "alasan_status": (
            "Retraining pada split bebas-bocor (E-16). Skor template 99,99% tetapi turun ke "
            "64% pada holdout bahasa manusia (dari 72%). TIDAK dipromosikan."
        ),
        "dilatih_pada": "data/splits/grouped (E-14, keluarga template)",
        "sumber_metrik": "experiments/results/indobert_retraining_decision.json",
        "metrik": {"template_test": 0.9999, "manusia_holdout": 0.64, "manusia_tuning": 0.717},
    },
    {
        "id": "baseline-tfidf",
        "jalur": "ml/baseline/saved_models",
        "status": "production",
        "alasan_status": "Baseline pembanding TF-IDF; dipakai untuk perbandingan ilmiah.",
        "dilatih_pada": "split lama",
        "sumber_metrik": "experiments/results/baseline_val.json",
        "metrik": {"catatan": "lihat berkas; status INFLATED_IN_DISTRIBUTION (E-05)"},
    },
]


def sha256_path(path: Path) -> tuple[str, int]:
    """SHA-256 isi direktori (gabungan nama+isi berkas) atau satu berkas."""
    h = hashlib.sha256()
    total = 0
    if path.is_file():
        with path.open("rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
                total += len(chunk)
        return h.hexdigest(), total

    for berkas in sorted(p for p in path.rglob("*") if p.is_file()):
        nama = str(berkas.relative_to(path)).replace("\\", "/")
        h.update(nama.encode("utf-8"))
        with berkas.open("rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
                total += len(chunk)
    return h.hexdigest(), total


def bangun_registry() -> dict:
    entri = []
    for a in ARTEFAK:
        path = ROOT / a["jalur"]
        if not path.exists():
            entri.append({**a, "sha256": None, "ukuran_byte": None, "catatan": "artefak tidak ditemukan di disk"})
            continue
        digest, ukuran = sha256_path(path)
        entri.append(
            {
                **a,
                "sha256": digest,
                "ukuran_byte": ukuran,
                "tanggal_daftar": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
            }
        )
    return {
        "_provenance": {
            "status": "VALID",
            "metode": "sha256 atas (nama berkas + isi) setiap berkas dalam direktori artefak",
            "catatan": (
                "Registri ini adalah satu-satunya sumber kebenaran tentang bobot mana yang "
                "di-deploy. Model 'rejected' disimpan untuk reproduksibilitas, bukan dipakai."
            ),
            "dibuat": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        },
        "model": entri,
    }


def periksa(registry: dict) -> list[str]:
    """Verifikasi hash entri terdaftar masih cocok dengan disk."""
    masalah = []
    for e in registry.get("model", []):
        path = ROOT / e["jalur"]
        if not path.exists():
            masalah.append(f"{e['id']}: artefak tidak ada di {e['jalur']}")
            continue
        if not e.get("sha256"):
            continue
        digest, _ = sha256_path(path)
        if digest != e["sha256"]:
            masalah.append(f"{e['id']}: HASH BERUBAH (terdaftar {e['sha256'][:12]}…, disk {digest[:12]}…)")
    return masalah


def main() -> int:
    ap = argparse.ArgumentParser(description="Registri artefak model KARMA (E-16)")
    ap.add_argument("--check", action="store_true", help="Verifikasi hash, jangan tulis ulang")
    ap.add_argument("--json-out", default=str(REGISTRY))
    args = ap.parse_args()

    if args.check:
        if not REGISTRY.exists():
            print("[GAGAL] ml/registry.json belum ada. Jalankan tanpa --check.")
            return 1
        data = json.loads(REGISTRY.read_text(encoding="utf-8"))
        masalah = periksa(data)
        if masalah:
            print("Registri TIDAK cocok dengan disk:")
            for m in masalah:
                print(f"  - {m}")
            return 1
        print(f"OK: {len(data['model'])} entri terverifikasi (hash cocok).")
        return 0

    data = bangun_registry()
    out = Path(args.json_out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"{'ID':24} {'STATUS':12} {'UKURAN':>10}  SHA256")
    for e in data["model"]:
        sha = (e["sha256"] or "-")[:16]
        ukuran = f"{e['ukuran_byte']:,}" if e.get("ukuran_byte") else "-"
        print(f"{e['id']:24} {e['status']:12} {ukuran:>10}  {sha}")
    print(f"\nDitulis: {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
