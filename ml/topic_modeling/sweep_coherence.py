"""E-18: pilih jumlah topik topic modeling berdasarkan coherence c_v (terukur).

Menjawab temuan audit: jumlah topik 7 dipilih tanpa dasar, explained variance
hanya 6,99%, dan kata kunci didominasi artefak template (satgas_ppks, tlg, umb).

Skrip ini menyapu k = 3..10 pada korpus (setelah stopword template dibuang),
menghitung coherence c_v, dan memilih k terbaik. Hasilnya ditulis ke
experiments/results/topic_coherence_sweep.json.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "ml" / "topic_modeling"))

from run_topic_model import DATA_DIR, load_corpus_tokens, pilih_jumlah_topik  # noqa: E402

OUT = ROOT / "experiments" / "results" / "topic_coherence_sweep.json"


def main() -> int:
    ap = argparse.ArgumentParser(description="Sapuan coherence topic modeling (E-18)")
    ap.add_argument("--kandidat", default="3,4,5,6,7,8,9,10")
    ap.add_argument("--sample", type=int, default=None, help="Batasi jumlah dokumen (uji cepat)")
    ap.add_argument("--json-out", default=str(OUT))
    args = ap.parse_args()

    kandidat = [int(x) for x in args.kandidat.split(",") if x.strip()]
    print(f"[1/3] Muat korpus dari {DATA_DIR}")
    docs = load_corpus_tokens(sample=args.sample)
    print(f"    {len(docs)} dokumen")

    print(f"[2/3] Sapu k = {kandidat} (coherence c_v)")
    hasil = pilih_jumlah_topik(docs, kandidat)

    print(f"    {'k':>3} {'coherence':>11} {'explained_var':>14}")
    for r in hasil["sapuan"]:
        tanda = " <- terbaik" if r["k"] == hasil["terbaik"]["k"] else ""
        print(f"    {r['k']:>3} {r['coherence_c_v']:>11.4f} {r['explained_variance']:>14.4f}{tanda}")

    report = {
        "_provenance": {
            "status": "TERUKUR",
            "metode": "TF-IDF (1-2 gram) + TruncatedSVD + KMeans; coherence c_v = rata-rata NPMI 10 kata teratas",
            "stopword_template_dibuang": True,
            "diukur": "2026-12-06",
            "catatan": (
                "Coherence memilih k secara terukur, tetapi validasi manusia tetap "
                "wajib sebelum topik dipakai sebagai klaim akademik."
            ),
        },
        "n_dokumen": len(docs),
        **hasil,
    }
    out = Path(args.json_out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"\n[3/3] k terbaik = {hasil['terbaik']['k']} (coherence {hasil['terbaik']['coherence_c_v']:.4f})")
    print(f"Ditulis: {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
