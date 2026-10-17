"""
Unit test suite komprehensif untuk Engine RAG & Knowledge Base SOP UMB (Step 34).
Memvalidasi:
1. Pemuatan dan parsing 10 file SOP Markdown menjadi chunks semantik
2. Ketepatan retrieval semantik per domain biro (BSP, BAP, ULT, BTI, BAK, PERPUS, dll.)
3. Isolasi pencarian antar-biro (Multi-Tenant isolation)
4. Kecepatan/latensi retrieval (< 50ms)
5. Format prompt context injection
6. Proteksi kasus sensitif (Aturan Wajib #5) pada draf balasan RAG
"""

import time
import pytest
from app.services.rag_service import (
    load_all_sop_chunks,
    retrieve_relevant_sop,
    format_sop_context_for_prompt,
    BIRO_SOP_FILE_MAP,
)
from app.services.reply import generate_rag_reply_draft
from app.services.llm_provider import MockProvider


def test_load_all_sop_chunks_parses_10_official_files():
    """Seluruh 10 berkas dokumen SOP UMB berhasil dimuat dan di-chunk secara semantik."""
    chunks = load_all_sop_chunks(force_reload=True)
    assert len(chunks) >= 20, "Harus menghasilkan minimal 20 chunks semantik dari 10 dokumen"

    # Periksa seluruh biro resmi terwakili di chunks
    represented_biros = {c["biro"] for c in chunks}
    expected_biros = {"BSP", "BAP", "ULT", "BTI", "BAK", "BPM", "DITMAWA", "PPKS", "HUMAS", "PERPUS"}
    for b in expected_biros:
        assert b in represented_biros, f"Biro {b} harus terwakili dalam chunks RAG"

    # Periksa struktur tiap chunk
    first = chunks[0]
    assert "chunk_id" in first
    assert "biro" in first
    assert "doc_title" in first
    assert "section_title" in first
    assert "content" in first
    assert "embedding" in first
    assert len(first["embedding"]) == 128


def test_retrieve_relevant_sop_bsp_sarpras():
    """Keluhan AC panas / lift macet mengambil SOP Biro Sarana dan Prasarana."""
    query = "AC di ruang kuliah D-302 panas banget dan bocor tolong segera dibenerin"
    results = retrieve_relevant_sop(query, target_biro="BSP", top_k=2)

    assert len(results) >= 1
    assert results[0]["biro"] == "BSP"
    assert "sop_bsp_sarana.md" in results[0]["source_file"]
    assert results[0]["similarity"] > 0.05


def test_retrieve_relevant_sop_ult_loket_gedung_d():
    """Keluhan permohonan legalisir dan surat aktif tatap muka mengambil SOP ULT Loket Gedung D."""
    query = "mau minta legalisir cap basah ijazah sama surat aktif kuliah di loket gedung d antreannya gimana min"
    results = retrieve_relevant_sop(query, target_biro="ULT", top_k=2)

    assert len(results) >= 1
    assert results[0]["biro"] == "ULT"
    assert "sop_ult_layanan.md" in results[0]["source_file"]


def test_retrieve_relevant_sop_perpustakaan_turnitin():
    """Keluhan cek plagiarisme Turnitin mengambil SOP Perpustakaan Gedung Menara Tower."""
    query = "min naskah skripsi saya mau dicek turnitin similarity indexnya syarat wisuda menara lt 3"
    results = retrieve_relevant_sop(query, target_biro="PERPUS", top_k=2)

    assert len(results) >= 1
    assert results[0]["biro"] == "PERPUS"
    assert "sop_perpustakaan_riset.md" in results[0]["source_file"]


def test_rag_retrieval_isolation_multi_tenant():
    """Pencarian dengan target_biro='BSP' tidak boleh mengambil dokumen keuangan (BAK)."""
    query = "tagihan UKT saya belum sinkron di virtual account BCA"
    results = retrieve_relevant_sop(query, target_biro="BSP", top_k=2)

    # Karena difilter ke BSP, hasil hanya boleh dari BSP
    for r in results:
        assert r["biro"] == "BSP", "Isolasi biro harus terjaga, dilarang bocor ke biro lain"


def test_rag_retrieval_latency_under_50ms():
    """Pencarian semantik harus berlangsung kilat di bawah 50 milidetik."""
    # Warm up cache
    load_all_sop_chunks()

    start_time = time.perf_counter()
    _ = retrieve_relevant_sop("wifi hotspot error password akun sso terkunci", target_biro="BTI", top_k=2)
    elapsed_ms = (time.perf_counter() - start_time) * 1000

    assert elapsed_ms < 50.0, f"Latensi retrieval RAG harus < 50ms, aktual: {elapsed_ms:.2f}ms"


def test_format_sop_context_for_prompt():
    """Format string konteks rujukan memuat judul bab, pasal, dan guardrail anti-halusinasi."""
    sample_chunks = [
        {
            "doc_title": "SOP Biro Sarana dan Prasarana (BSP)",
            "section_title": "Standar Waktu Layanan (SLA)",
            "similarity": 0.88,
            "content": "Kenyamanan Kuliah (AC panas/bocor) SLA maksimal 2-4 jam.",
        }
    ]
    context_str = format_sop_context_for_prompt(sample_chunks)
    assert "[DOKUMEN REGULASI & SOP RESMI KAMPUS UNIVERSITAS MERCU BUANA]" in context_str
    assert "Standar Waktu Layanan (SLA)" in context_str
    assert "ATURAN MUTLAK GENERATOR BALASAN BIRO:" in context_str


@pytest.mark.asyncio
async def test_generate_rag_reply_draft_sensitive_rejection():
    """Aturan Wajib #5: Kasus Sensitif KSJ ditolak membuat draf balasan otomatis."""
    draft, err, chunks = await generate_rag_reply_draft(
        complaint_text="Saya mengalami pelecehan di lorong kampus",
        target_biro="PPKS",
        summary="Dugaan pelecehan seksual",
        issues_detail=["KSJ: Pelecehan verbal"],
        is_sensitive=True,
    )
    assert draft is None
    assert "KSJ" in err
    assert len(chunks) == 0


@pytest.mark.asyncio
async def test_generate_rag_reply_draft_success_with_mock_provider():
    """Draf balasan RAG berhasil digenerasi dengan mock provider dan memuat potongan SOP."""
    mock_llm = MockProvider(
        mock_response_content="Terima kasih atas laporan Anda. Sesuai SOP BSP UMB, teknisi telah menuju ke Ruang D-302 untuk perbaikan AC."
    )
    draft, err, chunks = await generate_rag_reply_draft(
        complaint_text="AC di kelas D-302 panas dan bocor air tolong min",
        target_biro="BSP",
        summary="AC bocor di kelas D-302",
        issues_detail=["FAS: AC bocor air dan panas"],
        is_sensitive=False,
        provider=mock_llm,
        top_k_sop=2,
    )
    assert err is None
    assert draft is not None
    assert "Ruang D-302" in draft
    assert len(chunks) >= 1
    assert chunks[0]["biro"] == "BSP"
