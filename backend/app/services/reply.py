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

    # 1. Retrieval SOP relevan via RAG Service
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

    return draft, err, retrieved_chunks

