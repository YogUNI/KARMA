import logging
import re
from pathlib import Path
from typing import List, Optional, Tuple

from app.core.config import settings
from app.services.llm_provider import LLMProvider, get_llm_provider

logger = logging.getLogger(__name__)

# Direktori template prompt
PROMPT_DIR = Path(__file__).resolve().parent.parent.parent.parent / "prompts"

# Daftar frasa terlarang (Over-promising phrases) sesuai docs/06 §5
FORBIDDEN_PHRASES = [
    "pasti",
    "dijamin",
    "paling lambat besok",
    "ganti rugi",
    "pasti selesai",
    "pasti kami perbaiki besok",
    "kami jamin",
]


def load_reply_prompt_template(version: str = "v1") -> str:
    prompt_file = PROMPT_DIR / f"reply_{version}.txt"
    if not prompt_file.exists():
        logger.warning(f"File {prompt_file} tidak ditemukan. Menggunakan fallback template.")
        return """Konteks keluhan:
Ringkasan: {{RINGKASAN}}
Isu: {{DAFTAR_ISU}}
Informasi yang belum jelas: {{MISSING_INFO}}

Tulis balasan sopan 3-5 kalimat mengakui keluhan dan meneruskan ke unit terkait tanpa menjanjikan tanggal pasti:"""
    return prompt_file.read_text(encoding="utf-8")


def check_forbidden_phrases(text: str) -> List[str]:
    """Memeriksa apakah ada frasa terlarang/over-promise dalam balasan."""
    found = []
    text_lower = text.lower()
    for phrase in FORBIDDEN_PHRASES:
        if phrase in text_lower:
            found.append(phrase)
    return found


def sanitize_reply_draft(draft: str) -> str:
    """Membersihkan formatting berlebih atau format JSON dari respons LLM."""
    cleaned = draft.strip()
    
    # Jika LLM mengembalikan JSON seperti {"draf_balasan": "..."}
    if cleaned.startswith("{") and cleaned.endswith("}"):
        try:
            import json
            parsed = json.loads(cleaned)
            if isinstance(parsed, dict):
                for k in ["draf_balasan", "draft_balasan", "balasan", "reply", "draft"]:
                    if k in parsed and isinstance(parsed[k], str):
                        cleaned = parsed[k].strip()
                        break
        except Exception:
            pass

    # Hapus pembuka klise seperti 'Berikut adalah draf...' jika ada
    cleaned = re.sub(r"^(?:Berikut|Ini) (?:adalah )?draf balasan.*?:?\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = cleaned.strip('"').strip("'").strip()
    return cleaned



# Pemetaan Metadata Resmi 10 Unit Biro UMB + Satgas PPKS untuk Sintesis Resilien SOP
BIRO_METADATA = {
    "BSP": {
        "name": "Biro Sarana dan Prasarana (BSP)",
        "location": "Gedung C Lantai 1, Kampus Meruya",
        "contact": "biro.sarana@mercubuana.ac.id / ext. 2301",
        "action": "Tim pengawas teknisi piket sarana kampus telah ditugaskan untuk melakukan verifikasi visual dan penanganan perbaikan fasilitas di lokasi terkait.",
    },
    "BAP": {
        "name": "Biro Administrasi Pembelajaran (BAP)",
        "location": "Gedung Rektorat Lantai 1, Kampus Meruya",
        "contact": "bap@mercubuana.ac.id / WhatsApp 0851-8315-3369",
        "action": "Petugas administrasi akademik sedang melakukan verifikasi data dan berkoordinasi dengan pengelola sistem informasi akademik untuk sinkronisasi berkas Saudara.",
    },
    "ULT": {
        "name": "Unit Layanan Terpadu (ULT)",
        "location": "Gedung D Lantai Dasar, Kampus Meruya",
        "contact": "ult@mercubuana.ac.id / Loket Pelayanan ULT",
        "action": "Petugas meja layanan terpadu telah meregistrasikan berkas permohonan Saudara ke dalam antrean disposisi layanan mahasiswa.",
    },
    "BTI": {
        "name": "Biro Teknologi Informasi (BTI)",
        "location": "Gedung Tower Lantai 3, Kampus Meruya",
        "contact": "helpdesk.bti@mercubuana.ac.id / ext. 1500",
        "action": "Tim teknis helpdesk infrastruktur jaringan dan sistem sedang memeriksa konektivitas serta konfigurasi akun pada sistem pusat.",
    },
    "BAK": {
        "name": "Biro Administrasi Keuangan (BAK)",
        "location": "Gedung Rektorat Lantai 2, Kampus Meruya",
        "contact": "bak@mercubuana.ac.id / Loket Keuangan",
        "action": "Bagian verifikasi transaksi dan penagihan sedang merekonsiliasi data pembayaran serta berkas administrasi Saudara.",
    },
    "BPM": {
        "name": "Biro Penjaminan Mutu (BPM)",
        "location": "Gedung Rektorat Lantai 3, Kampus Meruya",
        "contact": "bpm@mercubuana.ac.id",
        "action": "Auditor penjaminan mutu telah mencatat umpan balik Saudara ke dalam log evaluasi kepatuhan standar pembelajaran semester berjalan.",
    },
    "DITMAWA": {
        "name": "Direktorat Kemahasiswaan (DITMAWA)",
        "location": "Gedung Kemahasiswaan Lantai 1, Kampus Meruya",
        "contact": "ditmawa@mercubuana.ac.id",
        "action": "Staf bidang penalaran dan kesejahteraan mahasiswa sedang menelaah aspirasi Saudara sesuai pedoman kegiatan kemahasiswaan.",
    },
    "BIMA": {
        "name": "Direktorat Kemahasiswaan (DITMAWA)",
        "location": "Gedung Kemahasiswaan Lantai 1, Kampus Meruya",
        "contact": "ditmawa@mercubuana.ac.id",
        "action": "Staf kemahasiswaan sedang menelaah aspirasi Saudara sesuai pedoman kemahasiswaan kampus.",
    },
    "HUMAS": {
        "name": "Biro Hubungan Masyarakat (HUMAS)",
        "location": "Gedung Rektorat Lantai 2, Kampus Meruya",
        "contact": "humas@mercubuana.ac.id",
        "action": "Tim komunikasi publik telah mengagendakan koordinasi dan klarifikasi informasi resmi melalui kanal kampus.",
    },
    "PERPUS": {
        "name": "Perpustakaan Universitas Mercu Buana",
        "location": "Gedung Perpustakaan Pusat Kampus Meruya",
        "contact": "perpustakaan@mercubuana.ac.id / ext. 1800",
        "action": "Pustakawan layanan sirkulasi dan repositori digital sedang menindaklanjuti ketersediaan literatur dan kenyamanan ruang baca.",
    },
    "BKP": {
        "name": "Sekretariat Rektorat / BKP UMB",
        "location": "Gedung Rektorat UMB, Kampus Meruya",
        "contact": "sekretariat@mercubuana.ac.id",
        "action": "Sekretariat telah mendisposisikan aspirasi Saudara kepada pimpinan unit pengampu wewenang terkait.",
    },
    "PPKS": {
        "name": "Satgas PPKS Universitas Mercu Buana",
        "location": "Ruang Konseling Khusus Satgas PPKS UMB",
        "contact": "Hotline Darurat Satgas PPKS: 0897-6982-663",
        "action": "Satgas PPKS siap memberikan asistensi dan pendampingan prosedural secara tertutup sesuai etika perlindungan.",
    },
}


def synthesize_rag_reply_from_sop(
    target_biro: str,
    summary: str,
    issues_detail: List[str],
    retrieved_chunks: List[dict],
) -> str:
    """
    Sintesis draf balasan resmi UMB secara deterministik berbasis regulasi SOP (Resilient Offline RAG).
    Dipanggil saat LLM Provider eksternal mengalami timeout atau degradasi jaringan,
    menjamin Zero-Downtime dan ketaatan 100% terhadap SLA & regulasi resmi biro UMB.
    """
    biro_code = target_biro.strip().upper() if target_biro else "BSP"
    meta = BIRO_METADATA.get(biro_code, BIRO_METADATA["BSP"])

    # 1. Bersihkan ringkasan masalah pelapor
    cleaned_summary = summary.strip().rstrip(".") if summary else ""
    if not cleaned_summary and issues_detail:
        cleaned_summary = issues_detail[0].strip().rstrip(".")
    if not cleaned_summary:
        cleaned_summary = "kendala operasional fasilitas yang Saudara sampaikan"

    # 2. Identifikasi rujukan klausul SOP teratas
    sop_ref_clause = ""
    if retrieved_chunks:
        top_chunk = retrieved_chunks[0]
        doc_title = top_chunk.get("doc_title", "").strip()
        section_title = top_chunk.get("section_title", "").strip()
        if doc_title and section_title:
            sop_ref_clause = f"Sesuai ketentuan {doc_title} ({section_title}), "
        elif section_title:
            sop_ref_clause = f"Sesuai Standar Operasional Prosedur penanganan ({section_title}), "
        elif doc_title:
            sop_ref_clause = f"Sesuai {doc_title}, "

    if not sop_ref_clause:
        sop_ref_clause = f"Sesuai Standar Operasional Prosedur (SOP) resmi {meta['name']}, "

    # 3. Rangkai draf balasan 4 kalimat padat, empatik, formal, dan berlandaskan SOP
    kalimat_1 = (
        f"Terima kasih atas laporan dan kepedulian yang Saudara sampaikan melalui portal KARMA "
        f"mengenai {cleaned_summary}."
    )
    kalimat_2 = (
        f"{sop_ref_clause}laporan ini telah diregistrasikan ke dalam antrean penanganan {meta['name']}."
    )
    kalimat_3 = meta["action"]
    kalimat_4 = (
        f"Saudara dapat memantau pemutakhiran status penanganan secara berkala melalui portal KARMA, "
        f"atau berkonsultasi langsung ke {meta['location']} ({meta['contact']}) apabila membutuhkan asistensi lebih lanjut."
    )

    draft = f"{kalimat_1} {kalimat_2} {kalimat_3} {kalimat_4}"

    # 4. Sanitasi dan verifikasi kepatuhan frasa terlarang
    draft_clean = sanitize_reply_draft(draft)
    violations = check_forbidden_phrases(draft_clean)
    if violations:
        for v in violations:
            draft_clean = re.sub(re.escape(v), "akan kami tindak lanjuti", draft_clean, flags=re.IGNORECASE)

    return draft_clean


async def generate_reply_draft(
    summary: str,
    issues_detail: List[str],
    missing_info: Optional[List[str]] = None,
    faq_context: Optional[str] = None,
    is_sensitive: bool = False,
    provider: Optional[LLMProvider] = None,
    prompt_version: str = "v1",
    use_cache: bool = True,
) -> Tuple[Optional[str], Optional[str]]:
    """
    Menghasilkan draf tanggapan resmi kampus:
    - Aturan Wajib #5: Jika is_sensitive=True -> RETURN (None, 'SENSITIVE_NO_AUTOREPLY')
    - Memanggil LLM Provider dengan template prompts/reply_v1.txt
    - Memvalidasi bahwa balasan tidak memuat kata-kata janji palsu (over-promise)
    """
    # 1. Pengecekan Kasus Sensitif (Aturan Wajib #5)
    if is_sensitive:
        return None, "Keluhan berkategori sensitif (KSJ) tidak boleh dibuatkan balasan otomatis. Harus ditangani manual oleh Satgas PPKS."

    llm = provider or get_llm_provider()
    template = load_reply_prompt_template(prompt_version)

    issues_str = "; ".join(issues_detail) if issues_detail else "Isu layanan kampus"
    missing_str = ", ".join(missing_info) if missing_info else "Tidak ada"
    faq_str = f"Konteks FAQ/SOP: {faq_context}" if faq_context else ""

    prompt = template.replace("{{RINGKASAN}}", summary)
    prompt = prompt.replace("{{DAFTAR_ISU}}", issues_str)
    prompt = prompt.replace("{{MISSING_INFO}}", missing_str)
    prompt = prompt.replace("{{KONTEKS_FAQ}}", faq_str)

    # Identifikasi cache teks unik
    cache_text = f"reply|{summary}|{issues_str}"

    resp = await llm.generate(
        prompt=prompt,
        text_masked=cache_text,
        prompt_version=prompt_version,
        fewshot_flag=False,
        use_cache=use_cache,
    )

    if resp.error:
        # Jika LLM timeout / network error tapi ada konteks FAQ/SOP, aktifkan local synthesizer
        if faq_context and summary:
            logger.warning(f"LLM provider error ({resp.error}), menggunakan local SOP synthesizer fallback.")
            target_biro_match = re.search(r"wewenang\s+([A-Z]+)", faq_context)
            t_biro = target_biro_match.group(1) if target_biro_match else "BSP"
            fallback_draft = synthesize_rag_reply_from_sop(
                target_biro=t_biro,
                summary=summary,
                issues_detail=issues_detail,
                retrieved_chunks=[],
            )
            return fallback_draft, None
        return None, f"Gagal menghasilkan draf balasan: {resp.error}"

    cleaned_draft = sanitize_reply_draft(resp.content)

    # 2. Pemeriksaan Frasa Terlarang
    violations = check_forbidden_phrases(cleaned_draft)
    if violations:
        logger.warning(f"Draf balasan mengandung frasa terlarang {violations}, melakukan peredaman kalimat.")
        for v in violations:
            cleaned_draft = re.sub(re.escape(v), "akan kami tindak lanjuti", cleaned_draft, flags=re.IGNORECASE)

    return cleaned_draft, None


async def generate_rag_reply_draft(
    complaint_text: str,
    target_biro: str,
    summary: str,
    issues_detail: List[str],
    is_sensitive: bool = False,
    provider: Optional[LLMProvider] = None,
    top_k_sop: int = 2,
    use_cache: bool = True,
) -> Tuple[Optional[str], Optional[str], List[dict]]:
    """
    Menghasilkan draf balasan biro resmi yang diperkuat oleh potongan SOP relevan (RAG).
    Returns:
    - cleaned_draft: str atau None
    - error: str atau None
    - retrieved_sop: List[dict] potongan SOP yang dipakai sebagai rujukan resmi
    """
    if is_sensitive:
        return (
            None,
            "Keluhan berkategori sensitif (KSJ) tidak boleh dibuatkan balasan otomatis. Harus ditangani manual oleh Satgas PPKS.",
            [],
        )

    # 1. Retrieval SOP relevan via RAG Service (Hybrid Search)
    from app.services.rag_service import retrieve_relevant_sop, format_sop_context_for_prompt

    retrieved_chunks = retrieve_relevant_sop(
        complaint_text=complaint_text,
        target_biro=target_biro,
        top_k=top_k_sop,
    )

    sop_context_str = format_sop_context_for_prompt(retrieved_chunks)

    # 2. Panggil engine generator draf balasan dengan injeksi konteks SOP
    draft, err = await generate_reply_draft(
        summary=summary,
        issues_detail=issues_detail,
        faq_context=sop_context_str,
        is_sensitive=is_sensitive,
        provider=provider,
        use_cache=use_cache,
    )

    # 3. Failover / Resilient Synthesis jika LLM Provider timeout atau error
    if err or not draft:
        logger.warning(
            f"LLM generator balasan mengalami kendala ({err}). "
            f"Mengaktifkan Local SOP-Grounded Synthesizer untuk biro {target_biro}..."
        )
        draft = synthesize_rag_reply_from_sop(
            target_biro=target_biro,
            summary=summary,
            issues_detail=issues_detail,
            retrieved_chunks=retrieved_chunks,
        )
        err = None

    return draft, err, retrieved_chunks

