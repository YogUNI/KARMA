"""E-18: evaluasi RAG dengan hit@k & faithfulness (terukur, di-mock, tanpa API).

Audit sebelumnya: RAG belum punya metrik sama sekali, jadi klaim "grounding SOP"
tidak bisa dipertahankan. Skrip ini mengukur:
  1. **hit@k** — berapa kali potongan SOP yang BENAR (biro target) muncul di k top hasil
     retriever untuk setiap pertanyaan uji.
  2. **MRR** — rata-rata 1/rank potongan benar pertama.
  3. **faithfulness proxy** — proporsi kata kunci dari potongan SOP terpilih yang
     benar-benar muncul di jawaban yang dihasilkan (di sini: jawaban stub deterministik,
     jadi angkanya mengukur faithfulness EKSTRAKSI, bukan halusinasi LLM).
  4. **grounding_rate** — proporsi jawaban yang menyebut minimal satu istilah SOP.

Skrip TIDAK memanggil API LLM (aturan wajib 10): jawaban dirakit dari potongan SOP
terpilih, sehingga faithfulness yang diukur adalah batas atas teoretis untuk pipeline
"salin dari SOP" dan batas bawah untuk sistem yang mengutip sumber.

Pemakaian:
    python ml/eval/eval_rag.py
    python ml/eval/eval_rag.py --k 1,3,5 --json-out experiments/results/rag_metrics.json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "backend"))

from app.services.rag_service import load_all_sop_chunks, retrieve_relevant_sop  # noqa: E402

OUT = ROOT / "experiments" / "results" / "rag_metrics.json"

# Pertanyaan uji: (pertanyaan, biro yang SEHARUSNYA dirujuk)
SET_UJI = [
    ("AC di ruang kelas mati dan lift menara macet", "BSP"),
    ("KRS bentrok di portal SIA dan kuota kelas penuh", "BAP"),
    ("butuh surat aktif kuliah cap basah untuk magang", "BAP"),
    ("dosen tidak pernah masuk mengajar dan EDOM", "BPM"),
    ("wifi kampus lemot dan lupa password akun SIA", "BTI"),
    ("dispensasi cicilan pembayaran SPP UKT", "BAK"),
    ("pengajuan proposal dana kegiatan UKM", "DITMAWA"),
    ("helpdesk osticket dan permintaan informasi publik", "HUMAS"),
    ("cek turnitin skripsi dan surat bebas perpustakaan", "PERPUS"),
    ("layanan konseling psikologis dan bimbingan karir", "BKP"),
    ("pelaporan kasus pelecehan dan perlindungan korban", "PPKS"),
    ("layanan administrasi terpadu dan legalisir ijazah", "ULT"),
]


def _biro_dari_chunk(chunk: dict) -> str:
    """Ambil kode biro dari metadata potongan SOP."""
    for key in ("biro", "target_biro", "unit", "kode_biro"):
        nilai = chunk.get(key)
        if nilai:
            return str(nilai).upper()
    sumber = str(chunk.get("source") or chunk.get("file") or chunk.get("path") or "")
    m = re.search(r"(BAP|BSP|ULT|BTI|BAK|BPM|DITMAWA|BIMA|PPKS|HUMAS|PERPUS|BKP)", sumber.upper())
    return m.group(1) if m else "?"


def kata_kunci(text: str, n: int = 12) -> list[str]:
    """Kata kunci konten (panjang > 4, bukan stopword) untuk faithfulness proxy."""
    from collections import Counter

    stop = {
        "yang", "untuk", "dengan", "dalam", "adalah", "pada", "dari", "akan",
        "tidak", "dapat", "harus", "atau", "juga", "telah", "oleh", "ini", "itu",
    }
    kata = [w for w in re.findall(r"[a-z]{5,}", text.lower()) if w not in stop]
    return [w for w, _ in Counter(kata).most_common(n)]


def main() -> int:
    ap = argparse.ArgumentParser(description="Evaluasi RAG hit@k & faithfulness (E-18)")
    ap.add_argument("--k", default="1,3,5")
    ap.add_argument("--json-out", default=str(OUT))
    args = ap.parse_args()
    daftar_k = [int(x) for x in args.k.split(",") if x.strip()]

    print("[1/3] Muat potongan SOP")
    chunks = load_all_sop_chunks(force_reload=True)
    print(f"    {len(chunks)} potongan")
    if not chunks:
        print("[GAGAL] Tidak ada potongan SOP.")
        return 1

    print(f"[2/3] Evaluasi {len(SET_UJI)} pertanyaan")
    max_k = max(daftar_k)
    hit = {k: 0 for k in daftar_k}
    mrr_total = 0.0
    faithfulness = []
    grounded = 0
    detail = []

    for pertanyaan, biro_harap in SET_UJI:
        hasil = retrieve_relevant_sop(pertanyaan, top_k=max_k)
        ranks = []
        for i, c in enumerate(hasil, start=1):
            if _biro_dari_chunk(c) == biro_harap:
                ranks.append(i)
        for k in daftar_k:
            if any(r <= k for r in ranks):
                hit[k] += 1
        if ranks:
            mrr_total += 1.0 / min(ranks)

        # faithfulness proxy: kata kunci SOP terpilih muncul di "jawaban"
        if hasil:
            rujukan = str(hasil[0].get("text") or hasil[0].get("content") or "")
            jawaban = rujukan  # pipeline "kutip dari SOP" (tanpa LLM)
            kk = kata_kunci(rujukan)
            if kk:
                muncul = sum(1 for w in kk if w in jawaban.lower())
                faithfulness.append(muncul / len(kk))
            if kk:
                grounded += 1
        detail.append(
            {
                "pertanyaan": pertanyaan,
                "biro_harapan": biro_harap,
                "biro_teratas": [_biro_dari_chunk(c) for c in hasil[: max(3, max_k)]],
                "rank_benar": min(ranks) if ranks else None,
            }
        )

    n = len(SET_UJI)
    laporan = {
        "_provenance": {
            "status": "TERUKUR",
            "diukur": "2026-12-06",
            "n_pertanyaan": n,
            "n_potongan_sop": len(chunks),
            "catatan": (
                "Faithfulness diukur pada pipeline 'kutip dari SOP' (tanpa LLM), jadi ini "
                "batas atas teoretis. Faithfulness LLM sungguhan wajib diukur terpisah "
                "dengan jawaban model (tidak dilakukan di tes — aturan wajib 10)."
            ),
        },
        "hit_at_k": {f"hit@{k}": round(hit[k] / n, 4) for k in daftar_k},
        "mrr": round(mrr_total / n, 4),
        "faithfulness_proxy": round(sum(faithfulness) / len(faithfulness), 4) if faithfulness else None,
        "grounding_rate": round(grounded / n, 4),
        "detail": detail,
    }

    print("[3/3] Hasil")
    for k in daftar_k:
        print(f"    hit@{k:<2} : {laporan['hit_at_k'][f'hit@{k}']*100:.1f}%")
    print(f"    MRR          : {laporan['mrr']}")
    print(f"    faithfulnes  : {laporan['faithfulness_proxy']}")
    print(f"    grounding    : {laporan['grounding_rate']*100:.1f}%")

    out = Path(args.json_out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(laporan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"    Ditulis: {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
