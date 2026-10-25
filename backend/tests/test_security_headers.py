"""
Test Suite Komprehensif untuk T-43.2: CORS, Header Keamanan, Validasi dan Sanitasi Input
(backend/tests/test_security_headers.py)

Memvalidasi:
1. OWASP Hardened Security Headers (nosniff, DENY frame, XSS protection, HSTS, CSP, Permissions-Policy)
2. Penghapusan banner header Server untuk mencegah fingerprinting
3. Strict CORS Whitelist enforcement (izinkan domain sah, tolak origin jahat / unauthorized)
4. Larangan keras wildcard '*' pada konfigurasi CORS
5. Batas ukuran payload request body (Anti-DoS HTTP 413 Payload Too Large)
6. Sanitasi karakter kontrol (menghapus null byte \\x00, DEL, dsb; menjaga \\t, \\n, \\r)
7. Netralisasi serangan XSS / HTML Injection (<script>, <iframe>, event handler inline)
8. Integrasi sanitasi otomatis pada Pydantic schemas (Complaint, Chat, Admin Reply)
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.core.config import Settings
from app.core.sanitizer import (
    clean_control_characters,
    sanitize_html_xss,
    sanitize_input_text,
)
from app.schemas.complaint import ComplaintCreateRequest
from app.schemas.chat import ChatRequest, ChatMessage
from app.schemas.admin import ReplyApprovalRequest


@pytest.fixture
def client():
    return TestClient(app)


def test_owasp_security_headers_present_on_responses(client):
    """
    Menguji bahwa seluruh 7 header keamanan OWASP diinjeksikan secara konsisten (docs/10 §2).
    """
    response = client.get("/api/health")
    assert response.status_code == 200

    headers = response.headers
    # 1. Anti MIME-sniffing
    assert headers.get("x-content-type-options") == "nosniff"
    # 2. Anti Clickjacking / Frame-jacking
    assert headers.get("x-frame-options") == "DENY"
    # 3. Filter XSS legacy
    assert headers.get("x-xss-protection") == "1; mode=block"
    # 4. HSTS (Strict-Transport-Security)
    assert "max-age=31536000" in headers.get("strict-transport-security", "")
    # 5. Referrer Policy
    assert headers.get("referrer-policy") == "strict-origin-when-cross-origin"
    # 6. Content Security Policy
    csp = headers.get("content-security-policy", "")
    assert "frame-ancestors 'none'" in csp
    assert "default-src 'self'" in csp
    # 7. Permissions Policy
    perm_policy = headers.get("permissions-policy", "")
    assert "camera=()" in perm_policy
    assert "microphone=()" in perm_policy


def test_server_header_is_stripped_to_prevent_fingerprinting(client):
    """
    Menguji bahwa banner 'server' atau 'x-powered-by' dibersihkan dari response
    agar penyerang tidak dapat melakukan profiling versi runtime server.
    """
    response = client.get("/")
    assert "server" not in response.headers or response.headers["server"] == ""
    assert "x-powered-by" not in response.headers


def test_cors_allows_whitelisted_origin(client):
    """
    Menguji bahwa domain frontend kampus yang sah (e.g. localhost:5173) diizinkan CORS.
    """
    response = client.get(
        "/api/health",
        headers={"Origin": "http://localhost:5173"},
    )
    assert response.status_code == 200
    assert response.headers.get("access-control-allow-origin") == "http://localhost:5173"
    assert response.headers.get("access-control-allow-credentials") == "true"


def test_cors_rejects_unauthorized_origin(client):
    """
    Menguji bahwa origin jahat dari domain luar ditolak dari header Access-Control-Allow-Origin.
    """
    response = client.get(
        "/api/health",
        headers={"Origin": "http://evil-phishing-site.com"},
    )
    assert response.status_code == 200
    # Origin jahat tidak boleh masuk Access-Control-Allow-Origin
    assert response.headers.get("access-control-allow-origin") != "http://evil-phishing-site.com"


def test_cors_wildcard_forbidden_in_settings():
    """
    DoD T-43.2: 'Selesai jika: Tes lulus; tidak ada wildcard CORS'.
    Konfigurasi dengan wildcard '*' wajib ditolak oleh validator Settings.
    """
    with pytest.raises(ValueError, match="Wildcard '\\*' dilarang keras"):
        Settings(ALLOWED_ORIGINS=["*"])

    with pytest.raises(ValueError, match="Wildcard '\\*' dilarang keras"):
        Settings(CORS_ORIGINS=["http://localhost:5173", "*"])


def test_request_body_size_limit_rejection(client):
    """
    Menguji proteksi payload raksasa (Anti-DoS):
    Request dengan Content-Length > 1MB (1,048,576 byte) langsung ditolak dengan HTTP 413.
    """
    oversized_length = 2 * 1024 * 1024  # 2 MB
    response = client.post(
        "/api/complaints",
        headers={"Content-Length": str(oversized_length)},
        content=b"dummy payload",
    )
    assert response.status_code == 413
    data = response.json()
    assert data["error"]["code"] == "PAYLOAD_TOO_LARGE"
    assert "melebihi batas maksimum" in data["error"]["message"]


def test_clean_control_characters():
    """
    Menguji pembersihan karakter kontrol ASCII dan peniadaan null byte (\\x00).
    """
    # Null byte (\x00), backspace (\x08), unit separator (\x1f), DEL (\x7f)
    dirty_text = "Keluhan\x00mengenai\x08fasilitas\x1flab\x7fkomputer\tmasih\nbagus\r\n"
    cleaned = clean_control_characters(dirty_text)

    # Karakter kontrol terlarang wajib lenyap
    assert "\x00" not in cleaned
    assert "\x08" not in cleaned
    assert "\x1f" not in cleaned
    assert "\x7f" not in cleaned

    # Tab dan newline sah wajib dipertahankan
    assert "\t" in cleaned
    assert "\n" in cleaned
    assert "Keluhanmengenaifasilitaslabkomputer\tmasih\nbagus\r\n" == cleaned


def test_sanitize_html_xss():
    """
    Menguji netralisasi berbagai vektor serangan XSS berbasis tag dan script.
    """
    # 1. Tag script biasa
    xss_1 = "AC di kelas D202 mati total <script>alert('xss')</script> tolong diperbaiki"
    s1 = sanitize_html_xss(xss_1)
    assert "<script>" not in s1
    assert "alert('xss')" not in s1
    assert "AC di kelas D202 mati total  tolong diperbaiki" == s1

    # 2. Tag iframe tersembunyi
    xss_2 = "Mohon cek jadwal <iframe src='http://evil.com/cookie_stealer'></iframe> segera"
    s2 = sanitize_html_xss(xss_2)
    assert "<iframe" not in s2
    assert "Mohon cek jadwal  segera" == s2

    # 3. Inline event handler (onload, onerror, onclick)
    xss_3 = "Lampu padam <img src='x' onerror='stealData()'> tolong diganti"
    s3 = sanitize_html_xss(xss_3)
    assert "onerror=" not in s3

    # 4. Dangerous URI scheme (javascript:)
    xss_4 = "Klik tautan ini: javascript:alert(document.cookie)"
    s4 = sanitize_html_xss(xss_4)
    assert "javascript:" not in s4
    assert "[BLOCKED_URI]:" in s4

    # 5. Mempertahankan simbol matematika dan teks komparasi yang wajar
    legit_text = "Nilai saya < 60 dan IPK > 3.0 -> mohon klarifikasi Pak Dosen"
    s5 = sanitize_html_xss(legit_text)
    assert s5 == legit_text


def test_complaint_request_schema_auto_sanitization():
    """
    Menguji bahwa ComplaintCreateRequest secara otomatis mensterilkan teks keluhan
    dari karakter kontrol dan injeksi XSS saat instansiasi Pydantic.
    """
    raw_payload = {
        "text": "AC di ruangan D301 rusak parah \x00 dan panas sekali <script>alert(1)</script> tolong tindaklanjuti",
        "is_anonymous": True,
        "contact": "081234567890\x00<script>",
    }

    req = ComplaintCreateRequest(**raw_payload)

    # Verifikasi field 'text' tersanitasi
    assert "\x00" not in req.text
    assert "<script>" not in req.text
    assert "AC di ruangan D301 rusak parah  dan panas sekali  tolong tindaklanjuti" == req.text

    # Verifikasi field 'contact' tersanitasi
    assert "\x00" not in req.contact
    assert "<script>" not in req.contact
    assert req.contact == "081234567890"


def test_reply_approval_schema_auto_sanitization():
    """
    Menguji bahwa teks persetujuan balasan admin disanitasi dari script sebelum masuk ke database.
    """
    req = ReplyApprovalRequest(
        final_text="Terima kasih atas laporannya. <script>alert('admin')</script> Tim sarpras segera menuju lokasi."
    )
    assert "<script>" not in req.final_text
    assert "Terima kasih atas laporannya.  Tim sarpras segera menuju lokasi." == req.final_text


def test_chat_schema_auto_sanitization():
    """
    Menguji bahwa pesan interaksi chat AI disanitasi secara otomatis.
    """
    req = ChatRequest(
        session_id="session-xyz-123",
        message="Bagaimana cara lapor ke PPKS? \x00 <iframe src='hack.html'></iframe> Mohon infonya",
    )
    assert "\x00" not in req.message
    assert "<iframe" not in req.message
    assert "Bagaimana cara lapor ke PPKS?" in req.message
    assert "Mohon infonya" in req.message


def test_cors_preflight_options_for_whitelisted_origin(client):
    """
    Menguji bahwa permintaan preflight CORS OPTIONS dari domain sah menghasilkan HTTP 200
    dan memuat allow-methods serta allow-origin yang valid.
    """
    response = client.options(
        "/api/complaints",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )
    assert response.status_code == 200
    assert response.headers.get("access-control-allow-origin") == "http://localhost:5173"
    assert "POST" in response.headers.get("access-control-allow-methods", "")


def test_cors_preflight_options_rejects_unauthorized_origin(client):
    """
    Menguji bahwa permintaan preflight CORS OPTIONS dari domain jahat ditolak oleh server (HTTP 400).
    """
    response = client.options(
        "/api/complaints",
        headers={
            "Origin": "http://evil-attacker.com",
            "Access-Control-Request-Method": "POST",
        },
    )
    assert response.status_code == 400
    assert response.headers.get("access-control-allow-origin") is None


def test_owasp_security_headers_present_on_error_responses(client):
    """
    Menguji bahwa SecurityHeadersMiddleware tetap menginjeksi header keamanan OWASP
    bahkan pada HTTP error responses (404 Not Found & 422 Unprocessable Entity).
    """
    # 1. Kasus 404 Not Found
    r404 = client.get("/api/nonexistent-endpoint-test")
    assert r404.status_code == 404
    assert r404.headers.get("x-content-type-options") == "nosniff"
    assert r404.headers.get("x-frame-options") == "DENY"

    # 2. Kasus 422 Unprocessable Entity
    r422 = client.post("/api/complaints", json={})
    assert r422.status_code == 422
    assert r422.headers.get("x-content-type-options") == "nosniff"
    assert r422.headers.get("x-frame-options") == "DENY"


def test_sanitize_html_xss_svg_and_form():
    """
    Menguji netralisasi vektor serangan canggih berbasis SVG onload, form phishing, dan input injection.
    """
    # 1. SVG onload
    svg_payload = "Fasilitas AC rusak <svg/onload=alert('svg_xss')> mohon dibenarkan"
    cleaned_svg = sanitize_html_xss(svg_payload)
    assert "<svg" not in cleaned_svg
    assert "alert('svg_xss')" not in cleaned_svg
    assert "Fasilitas AC rusak  mohon dibenarkan" == cleaned_svg

    # 2. Form phishing injection
    form_payload = "Klik disini <form action='http://phishing.com/steal'><input type='password'></form>"
    cleaned_form = sanitize_html_xss(form_payload)
    assert "<form" not in cleaned_form
    assert "<input" not in cleaned_form
    assert "phishing.com" not in cleaned_form
    assert "Klik disini " == cleaned_form

