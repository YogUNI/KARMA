"""
Unit test untuk modul Topic Modeling & Mindmap Engine (Step 17)
"""

import os
import json
import pytest

from ml.topic_modeling.run_topic_model import (
    preprocess_text,
    run_topic_modeling,
    INDONESIAN_STOPWORDS,
    SLANG_MAP,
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
    # Jalankan topic modeling dengan 7 topik
    res = run_topic_modeling(n_topics=7)

    assert res["dataset_size"] >= 7350
    assert res["number_of_topics"] == 7
    assert len(res["topics"]) == 7
    assert "mindmap" in res
    assert res["mindmap"]["id"] == "root"
    assert len(res["mindmap"]["children"]) == 7

    # Verifikasi berkas output tersimpan di experiments/results/
    out_file = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "../../experiments/results/topic_modeling_summary.json")
    )
    assert os.path.exists(out_file)

    with open(out_file, "r", encoding="utf-8") as f:
        data = json.load(f)
    assert data["dataset_size"] >= 7350
    assert len(data["topics"]) == 7

    # E-05: penulisan ulang hasil TIDAK boleh menghapus penanda validitas.
    # Clustering ini berstatus INVALID_CLUSTERING sampai diperbaiki (E-18).
    assert "_validity" in data, "Blok _validity hilang saat hasil ditulis ulang"
    assert data["_validity"]["status"] == "INVALID_CLUSTERING"
