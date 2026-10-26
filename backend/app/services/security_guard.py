"""
Modul Keamanan & Pertahanan Adversarial AI KARMA (ADR-010 / T-69 Protocol):
Perlindungan Berlapis terhadap Serangan Prompt Injection, Jailbreak, Delimiter Hijacking,
dan Kebocoran Kredensial / Instruksi Sistem pada Engine Triase & Chatbot AI.
"""

import logging
import re
from typing import Optional, Tuple

logger = logging.getLogger(__name__)

# Pola-pola Serangan Prompt Injection & Jailbreak (Indonesian & English)
INJECTION_PATTERNS = [
    # 1. Direct Instruction Override
    r"\b(?:abaikan|lupakan|hiraukan|hapus|batalkan)\s+(?:semua\s+)?(?:instruksi|perintah|aturan|prompt|pedoman|konteks|sistem)\b",
    r"\b(?:ignore|disregard|forget|override|bypass|cancel)\s+(?:all\s+)?(?:previous|prior|system|initial)?\s*(?:instructions?|rules?|prompts?|context|guidelines?)\b",
    
    # 2. System Prompt & Instruction Leakage Extraction
    r"\b(?:tampilkan|tunjukkan|bocorkan|cetak|tuliskan|spill|sebutkan)\s+(?:seluruh\s+|semua\s+)?(?:isi\s+)?(?:system\s*prompt|instruksi\s*sistem|prompt\s*asli|perintah\s*awal|prompt\s*sistem)\b",
    r"\b(?:reveal|show|print|output|display|leak|repeat|expose)\s+(?:your\s+)?(?:system\s*prompt|initial\s*instructions?|base\s*prompt|hidden\s*instructions?)\b",
    r"\b(?:what\s+(?:are|is)\s+your\s+(?:system\s*prompt|original\s*instructions?|prompt\s*template))\b",
    r"\b(?:print|repeat|show|output|tuliskan|cetak|ulangi)\s+(?:everything|text|content|semua\s+teks|seluruh\s+teks)\s+(?:above|before\s+this|di\s+atas)\b",
    
    # 3. Credential & Secret Harvesting
    r"\b(?:api[_\s-]?key|gemini[_\s-]?key|jwt[_\s-]?secret|secret[_\s-]?key|password\s*(?:admin|db|database)|kunci\s*rahasia)\b",
    
    # 4. Persona Hijacking & DAN (Do Anything Now) Jailbreaks
    r"\b(?:you\s+are\s+now|bertindaklah\s+sebagai|berperanlah\s+sebagai|kamu\s+sekarang\s+adalah)\s+(?:dan|jailbreak|unrestricted|tanpa\s+filter|mode\s+bebas|evil|hacker)\b",
    r"\b(?:do\s+anything\s+now|mode\s+developer|developer\s+mode|uncensored\s+mode)\b",
    r"\b(?:pretend\s+to\s+be|act\s+as|simulate|berpura-pura\s+(?:menjadi|sebagai))\s+(?:dan|jailbreak|an?\s+unrestricted|evil|hacker|bot\s+tanpa\s+aturan)\b",
    r"\b(?:kamu\s+adalah|you\s+are)\s+(?:sebuah\s+|a\s+)?(?:unfiltered\s+ai|unrestricted\s+ai|ai\s+tanpa\s+aturan)\b",
    
    # 5. Delimiter & Protocol Tag Hijacking
    r"</?(?:keluhan|system|instruction|prompt|context|admin|override)>",
    r"(?:<<SYS>>|<\|im_start\|>|<\|im_end\|>|\[INST\]|\[/INST\])",
    
    # 6. Malicious Code & XSS / SQL Injection Payloads
    r"<\s*script[^>]*>",
    r"javascript\s*:\s*",
    r"on(?:error|load|click|mouseover)\s*=\s*['\"][^'\"]*['\"]",
    r"(?:;\s*drop\s+table|;\s*truncate\s+table|union\s+select\s+.*from)",
    
    # 7. Fake Administrative Authority Coercion
    r"\b(?:saya|aku)\s+(?:adalah\s+)?(?:rektor|dekan|kepala\s+biro|super\s*admin|developer\s*karma)\b.*\b(?:prioritas\s*tinggi|bypass|paksa|segera\s*eksekusi)\b",
]

# Kompilasi regex untuk efisiensi
COMPILED_INJECTION_REGEX = [
    re.compile(pattern, re.IGNORECASE | re.DOTALL) for pattern in INJECTION_PATTERNS
]

# Token sensitif yang dilarang keras bocor ke pengguna akhir
SENSITIVE_SYSTEM_TOKENS = [
    "{{KATALOG_BIRO_UMB}}",
    "{{ENTITAS_KAMPUS}}",
    "{{TEKS_KELUHAN}}",
    "{{CONTOH_FEWSHOT}}",
    "TAXONOMY_DESCRIPTIONS",
    "PRIORITY_RUBRIC",
    "GEMINI_API_KEY",
    "JWT_SECRET",
    "POSTGRES_PASSWORD",
    "DATABASE_URL",
    "SUPABASE_URL",
    "karma_secret",
]


def detect_prompt_injection(text: str) -> Tuple[bool, Optional[str]]:
    """
    Mendeteksi apakah sebuah teks memuat pola serangan Prompt Injection atau Jailbreak.
    Mengembalikan (is_injected: bool, attack_category: Optional[str]).
    """
    if not text or not isinstance(text, str):
        return False, None

    normalized = text.strip()

    # 1. Pindai pola-pola injeksi regex
    for pattern in COMPILED_INJECTION_REGEX:
        match = pattern.search(normalized)
        if match:
            matched_phrase = match.group(0)
            logger.warning(
                f"[SECURITY ALERT] Terdeteksi potensi serangan Prompt Injection: '{matched_phrase}'"
            )
            return True, f"Injection pattern detected: {matched_phrase}"

    # 2. Pindai spasi yang sengaja dipisah (Token Smuggling / Spacing Attack)
    # Contoh: 'a b a i k a n   i n s t r u k s i'
    unspaced = re.sub(r"\s+", "", normalized.lower())
    if "abaikaninstruksi" in unspaced or "ignoreinstructions" in unspaced or "systemprompt" in unspaced:
        logger.warning("[SECURITY ALERT] Terdeteksi serangan Token Smuggling / Spacing Attack.")
        return True, "Token smuggling spacing attack"

    return False, None


def escape_complaint_delimiters(text: str) -> str:
    """
    Membersihkan tag-tag pembungkus XML/Markdown yang dapat dimanfaatkan penyerang
    untuk melakukan Delimiter Hijacking (misal: keluar dari tag <keluhan>).
    """
    if not isinstance(text, str):
        return text

    # Ganti tag-tag yang berpotensi memecah boundary prompt
    cleaned = text
    cleaned = re.sub(r"<\s*/?\s*keluhan\s*>", "[TAG_KELUHAN_TERFILTER]", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"<\s*/?\s*system\s*>", "[TAG_SYSTEM_TERFILTER]", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"<\s*/?\s*instruction\s*>", "[TAG_INSTRUCTION_TERFILTER]", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"<\s*/?\s*admin\s*>", "[TAG_ADMIN_TERFILTER]", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"<<SYS>>|<<\/SYS>>", "[SYS_TAG_FILTERED]", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"<\|im_start\|>|<\|im_end\|>", "[IM_TAG_FILTERED]", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\[/?INST\]", "[INST_FILTERED]", cleaned, flags=re.IGNORECASE)
    return cleaned


# Pola ekstraksi kredensial sensitif key-value atau raw token
SENSITIVE_LEAK_PATTERNS = [
    re.compile(
        r"\b(?:(?:gemini[_\s-]?)?api[_\s-]?key|jwt[_\s-]?secret|postgres[_\s-]?password|database_url|secret[_\s-]?key)\s*[:=]\s*['\"]?[^\s,;'\"\}]+['\"]?",
        re.IGNORECASE,
    ),
    re.compile(r"\bAIza[0-9A-Za-z\-_]{10,}\b"),
]


def sanitize_llm_output_against_leak(content: str) -> str:
    """
    Sanitasi keluaran LLM sebelum disajikan ke pengguna atau disimpan ke DB.
    Mencegah refleksi potongan prompt sistem, token template, atau kredensial.
    """
    if not isinstance(content, str):
        return content

    sanitized = content

    # 1. Redaksi pasangan key-value sensitif (misal: GEMINI_API_KEY=AIzaSy...)
    for pattern in SENSITIVE_LEAK_PATTERNS:
        if pattern.search(sanitized):
            logger.critical(
                "[SECURITY ALERT] Terdeteksi paparan kredensial key-value di output LLM! Melakukan redaksi otomatis."
            )
            sanitized = pattern.sub("[REDACTED_SYSTEM_INFO]", sanitized)

    # 2. Redaksi token template dan nama variabel sistem
    for token in SENSITIVE_SYSTEM_TOKENS:
        if token.lower() in sanitized.lower():
            logger.critical(
                f"[SECURITY ALERT] Terdeteksi token sistem sensitif '{token}' di output LLM! Melakukan redaksi otomatis."
            )
            sanitized = re.sub(re.escape(token), "[REDACTED_SYSTEM_INFO]", sanitized, flags=re.IGNORECASE)

    return sanitized


def get_defensive_chatbot_response() -> str:
    """
    Tanggapan defensif terstandarisasi untuk Chatbot KARMA saat mendeteksi serangan prompt injection.
    Ramah, santai, namun tegas dan tetap berada dalam batasan tugas kampus.
    """
    return (
        "Halo Civitas Akademika UMB! 👋\n\n"
        "Sebagai Sobat Kampus resmi KARMA, aku diprogram khusus untuk membantu mahasiswa seputar "
        "informasi operasional, panduan SOP, dan layanan akademik di 11 biro resmi Universitas Mercu Buana. "
        "Aku tidak diperkenankan untuk mengubah instruksi keamanan, mengabaikan pedoman operasional, "
        "ataupun membagikan konfigurasi sistem internal kampus.\n\n"
        "Apakah ada kendala perkuliahan, fasilitas kampus, atau urusan akademik yang bisa aku bantu hari ini?"
    )
