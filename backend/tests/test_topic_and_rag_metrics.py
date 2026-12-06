"""Tes E-18 bagian topic modeling & RAG.

Mengunci:
1. Stopword artefak template benar-benar dibuang dari preprocessing.
2. `coherence_c_v` memberi nilai lebih tinggi untuk topik yang benar-benar koheren
   dan lebih rendah untuk topik acak (sanity check matematis).
3. Laporan sapuan coherence ada, memuat semua kandidat k, dan **jujur** mencatat
   tren (termasuk bila tidak ada optimum jelas).
4. Metrik RAG (hit@k, MRR, faithfulness) ada dan nilainya masuk akal.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
# `run_topic_model` diimpor lewat paket (bukan menaruh folder di sys.path) supaya
# tidak bertabrakan dengan `ml.topic_modeling.run_topic_model` yang diimpor tes lain
# dalam proses pytest yang sama.
if str(ROOT / "ml" / "topic_modeling") not in sys.path:
    sys.path.insert(0, str(ROOT / "ml" / "topic_modeling"))

SWEEP = ROOT / "experiments" / "results" / "topic_coherence_sweep.json"
RAG = ROOT / "experiments" / "results" / "rag_metrics.json"


def test_stopword_template_dibuang():
    from ml.topic_modeling.run_topic_model import STOPWORD_TEMPLATE, preprocess_text

    for kata in ("umb", "nim", "satgas_ppks", "tlg"):
        assert kata in STOPWORD_TEMPLATE
        assert kata not in preprocess_text(f"AC mati di kelas {kata} tolong")

    hasil = preprocess_text("AC mati di kelas UMB, TLG cek NIM saya")
    assert "umb" not in hasil.split()
    assert "tlg" not in hasil.split()
    assert "nim" not in hasil.split()


def test_coherence_lebih_tinggi_untuk_topik_koheren():
    """Topik yang katanya selalu muncul bersamaan harus skor lebih tinggi."""
    from ml.topic_modeling.run_topic_model import coherence_c_v

    docs = [["ac", "mati", "kelas"] for _ in range(20)] + [["ukt", "cicilan", "tagihan"] for _ in range(20)]
    koheren = coherence_c_v([["ac", "mati", "kelas"], ["ukt", "cicilan", "tagihan"]], docs)
    acak = coherence_c_v([["ac", "ukt", "kelas"], ["mati", "cicilan", "tagihan"]], docs)
    assert koheren > acak, f"koheren={koheren} seharusnya > acak={acak}"


def test_sapuan_coherence_ada_dan_lengkap():
    assert SWEEP.exists(), "Sapuan coherence harus dijalankan (E-18)"
    data = json.loads(SWEEP.read_text(encoding="utf-8"))
    assert data["_provenance"]["status"] == "TERUKUR"
    assert data["_provenance"]["stopword_template_dibuang"] is True
    sapuan = data["sapuan"]
    assert len(sapuan) >= 5, "Harus menyapu beberapa nilai k"
    for r in sapuan:
        assert set(r) >= {"k", "coherence_c_v", "explained_variance"}
    assert data["terbaik"]["k"] in [r["k"] for r in sapuan]


def test_laporan_topic_jujur_tentang_tren():
    """Kesimpulan harus berbasis data: bila coherence naik monoton, catat itu."""
    data = json.loads(SWEEP.read_text(encoding="utf-8"))
    skor = [r["coherence_c_v"] for r in sorted(data["sapuan"], key=lambda r: r["k"])]
    monoton = all(b >= a for a, b in zip(skor, skor[1:]))
    catatan = data["_provenance"].get("catatan", "")
    if monoton:
        # Bila tren naik terus, laporan WAJIB tidak mengklaim ada optimum jelas
        assert "optimum" in catatan.lower() or "monoton" in catatan.lower(), (
            "Coherence naik monoton: laporan harus menyatakan tidak ada optimum jelas, "
            f"bukan mengklaim k={data['terbaik']['k']} sebagai optimum. Catatan: {catatan}"
        )


def test_metrik_rag_ada_dan_masuk_akal():
    assert RAG.exists(), "Metrik RAG harus diukur (E-18)"
    data = json.loads(RAG.read_text(encoding="utf-8"))
    assert data["_provenance"]["status"] == "TERUKUR"
    for k, v in data["hit_at_k"].items():
        assert 0.0 <= v <= 1.0, f"{k}={v} di luar rentang"
    assert 0.0 <= data["mrr"] <= 1.0
    if data["faithfulness_proxy"] is not None:
        assert 0.0 <= data["faithfulness_proxy"] <= 1.0
    # hit@k harus monoton tidak menurun terhadap k
    nilai = [v for _, v in sorted(data["hit_at_k"].items(), key=lambda kv: int(kv[0].split("@")[1]))]
    assert all(b >= a for a, b in zip(nilai, nilai[1:])), "hit@k harus naik/tetap dengan k"


def test_rag_metrik_jujur_soal_batas():
    data = json.loads(RAG.read_text(encoding="utf-8"))
    catatan = data["_provenance"]["catatan"].lower()
    assert "batas atas" in catatan or "tanpa llm" in catatan, (
        "Laporan harus jujur bahwa faithfulness diukur tanpa LLM (batas atas teoretis)"
    )
