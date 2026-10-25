import re
import unicodedata
from typing import Optional

# Pola karakter kontrol terlarang ASCII (0x00 - 0x1F kecuali \t, \n, \r) dan 0x7F (DEL)
# Null byte (\x00) adalah ancaman kritis bagi runtime C / database driver.
CONTROL_CHAR_REGEX = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")

# Pola tag HTML berbahaya untuk eksekusi script, SVG XSS, atau frame hijacking
DANGEROUS_TAGS_REGEX = re.compile(
    r"<\s*(?:script|iframe|object|embed|applet|meta|link|style|svg|form|input|button|body|head|html)\b[^>]*>[\s\S]*?<\s*/\s*(?:script|iframe|object|embed|applet|meta|link|style|svg|form|input|button|body|head|html)\s*>|"
    r"<\s*(?:script|iframe|object|embed|applet|meta|link|style|svg|form|input|button|body|head|html)\b[^>]*\/?>",
    re.IGNORECASE,
)

# Pola inline JavaScript event handlers (e.g. onload=, onerror=, onclick=)
INLINE_EVENT_HANDLER_REGEX = re.compile(
    r"\bon\w+\s*=\s*(?:'[^']*'|\"[^\"]*\"|[^\s>]+)",
    re.IGNORECASE,
)

# Pola dangerous URI schemes (javascript:, data:text/html, vbscript:)
DANGEROUS_URI_REGEX = re.compile(
    r"(?:javascript|vbscript|data\s*:\s*text\/html)\s*:",
    re.IGNORECASE,
)


def clean_control_characters(text: str) -> str:
    """
    Membersihkan karakter kontrol ASCII yang berbahaya (docs/10 §2 & docs/14 T-43.2).
    - Menghapus karakter kontrol 0x00-0x08, 0x0B, 0x0C, 0x0E-0x1F, dan 0x7F.
    - Mempertahankan tab (\\t / 0x09), newline (\\n / 0x0A), dan carriage return (\\r / 0x0D).
    - Mempertahankan karakter alfanumerik, simbol wajar, dan emoji Unicode.
    """
    if not text:
        return text
    # Normalisasi bentuk Unicode (NFKC) untuk menetralkan homoglyph atau zero-width trick
    normalized = unicodedata.normalize("NFKC", text)
    # Bersihkan karakter kontrol
    cleaned = CONTROL_CHAR_REGEX.sub("", normalized)
    return cleaned


def sanitize_html_xss(text: str) -> str:
    """
    Menetralkan ancaman Cross-Site Scripting (XSS) dan injeksi tag berbahaya.
    - Menghapus tag script, iframe, object, embed, dan meta.
    - Menghapus handler event inline (onload, onerror, onclick, dll).
    - Menetralkan skema URL berbahaya seperti javascript: atau data:text/html.
    - Menjaga teks keluhan asli mahasiswa (seperti 'nilai < C' atau tanda panah '->').
    """
    if not text:
        return text

    # 1. Hapus tag script, iframe, dsb
    sanitized = DANGEROUS_TAGS_REGEX.sub("", text)

    # 2. Hapus inline event handlers jika ada tag yang disisipkan
    sanitized = INLINE_EVENT_HANDLER_REGEX.sub("", sanitized)

    # 3. Netralkan protokol berbahaya
    sanitized = DANGEROUS_URI_REGEX.sub("[BLOCKED_URI]:", sanitized)

    return sanitized


def sanitize_input_text(text: Optional[str]) -> Optional[str]:
    """
    Pipeline sanitasi teks masukan menyeluruh untuk KARMA API.
    1. Membersihkan karakter kontrol dan null byte.
    2. Menetralkan vektor injeksi HTML/XSS.
    3. Merapikan whitespace tanpa merusak format kalimat atau paragraf.
    """
    if text is None:
        return None
    if not isinstance(text, str):
        return str(text)

    # Langkah 1: Bersihkan karakter kontrol
    cleaned = clean_control_characters(text)

    # Langkah 2: Sanitasi tag & skrip XSS
    sanitized = sanitize_html_xss(cleaned)

    # Langkah 3: Normalisasi carriage return (\r\n -> \n)
    sanitized = sanitized.replace("\r\n", "\n").replace("\r", "\n")

    return sanitized.strip()
