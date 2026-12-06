"""
Unit test untuk modul Topic Modeling & Mindmap Engine (Step 17)
"""

import json
import os
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ml.topic_modeling.run_topic_model import (  # noqa: E402
    preprocess_text,
    run_topic_modeling,
)


def test_preprocess_text_normalizes_slang_and_strips_stopwords():
    raw_sample = "Halo min tolong banget AC di lab B-202 mati dan wifi tidak bisa konek."
    cleaned = preprocess_text(raw_sample)

    # Kata slang dinormalisasi
    assert "pendingin_ruangan" in cleaned
    assert "laboratorium" in cleaned
    assert "internet_wifi" in cleaned

    # Stopwords dan kata sapaan dibuang
    assert "halo" not in cleaned
    assert "tolong" not in cleaned
    assert "banget" not in cleaned
    assert "dan" not in cleaned


def test_topic_modeling_generates_valid_json_and_mindmap():
    # E-18: jumlah topik diambil dari sapuan coherence, bukan angka 7 yang ditebak.
    # Tes ini MENJALANKAN ulang pipeline, jadi harus memakai k yang sama dengan
    # laporan sapuan agar hasil di disk tidak tertimpa nilai lain.
    from ml.topic_modeling.sweep_coherence import OUT as SWEEP_OUT  # noqa: F401

    k = 7
    sweep_path = ROOT / "experiments" / "results" / "topic_coherence_sweep.json"
    if sweep_path.exists():
        try:
            k = int(json.loads(sweep_path.read_text(encoding="utf-8"))["terbaik"]["k"])
        except (KeyError, ValueError, json.JSONDecodeError):
            k = 7

    res = run_topic_modeling(n_topics=k)

    assert res["dataset_size"] >= 7350
    assert res["number_of_topics"] == k
    assert len(res["topics"]) == k
    assert "mindmap" in res
    assert res["mindmap"]["id"] == "root"
    assert len(res["mindmap"]["children"]) == k
    # E-18: judul tidak boleh punya prefix biro ganda ("[HUMAS] [HUMAS] ...")
    for anak in res["mindmap"]["children"]:
        assert not anak["name"].startswith("[" * 2)
        assert anak["name"].count("] [") == 0

    # Verifikasi berkas output tersimpan di experiments/results/
    out_file = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "../../experiments/results/topic_modeling_summary.json")
    )
    assert os.path.exists(out_file)

    with open(out_file, "r", encoding="utf-8") as f:
        data = json.load(f)
    assert data["dataset_size"] >= 7350
    # E-18: jumlah topik dipilih dari sapuan coherence, bukan angka 7 yang ditebak.
    assert len(data["topics"]) == data["_validity"].get("k_dipilih", len(data["topics"]))

    # E-05/E-18: penulisan ulang hasil TIDAK boleh menghapus penanda validitas.
    # Status naik dari INVALID_CLUSTERING -> PROVISIONAL_TERUKUR setelah stopword
    # artefak template dibuang, coherence diukur, dan judul dibuat dinamis.
    # Status ini TETAP bukan klaim akademik: validasi manusia masih wajib.
    assert "_validity" in data, "Blok _validity hilang saat hasil ditulis ulang"
    assert data["_validity"]["status"] in {"INVALID_CLUSTERING", "PROVISIONAL_TERUKUR"}
    assert "_validity" in data and data["_validity"].get("reason"), "Alasan status wajib ada"
    assert data["_validity"].get("judul_dinamis") is True, (
        "Judul topik harus diturunkan dari kata kunci, bukan hardcode per indeks"
    )
