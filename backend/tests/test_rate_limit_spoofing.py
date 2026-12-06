"""Tes E-29: rate limiter tidak boleh bisa dilewati dengan X-Forwarded-For palsu.

Temuan audit 2026-11-30: `get_client_ip` memakai entri PERTAMA `X-Forwarded-For`
tanpa daftar proxy tepercaya. Uji live: 8 login dengan XFF berbeda semuanya 401
(tidak satu pun 429) — artinya batas brute-force tidak berfungsi.

Yang dikunci：
1. Tanpa `TRUSTED_PROXIES`, header XFF/X-Real-IP diabaikan sepenuhnya.
2. Dengan proxy tepercaya, yang dipakai entri ke-`TRUSTED_PROXY_HOPS` dari KANAN.
3. Nilai header yang bukan IP valid diabaikan.
4. Kuota login per AKUN tetap berlaku walau IP diganti-ganti.
"""
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from starlette.requests import Request

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.core.rate_limiter import (  # noqa: E402
    InMemoryRateLimiter,
    get_client_ip,
    rate_limit_login,
    rate_limit_login_account,
)


def _request(headers=None, peer="203.0.113.9") -> Request:
    """Bangun Request Starlette minimal dengan header & peer tertentu."""
    raw = [(k.lower().encode(), v.encode()) for k, v in (headers or {}).items()]
    scope = {
        "type": "http",
        "method": "GET",
        "path": "/",
        "headers": raw,
        "client": (peer, 12345),
        "query_string": b"",
        "server": ("testserver", 80),
        "scheme": "http",
    }
    return Request(scope)


@pytest.fixture(autouse=True)
def _bersihkan_limiter():
    rate_limit_login.reset()
    rate_limit_login_account.reset()
    yield
    rate_limit_login.reset()
    rate_limit_login_account.reset()


def test_xff_palsu_diabaikan_tanpa_proxy_tepercaya(monkeypatch):
    from app.core.config import settings

    monkeypatch.setattr(settings, "TRUSTED_PROXIES", [])
    ip1 = get_client_ip(_request({"X-Forwarded-For": "1.2.3.4"}))
    ip2 = get_client_ip(_request({"X-Forwarded-For": "9.9.9.9"}))
    assert ip1 == ip2 == "203.0.113.9", "XFF palsu tidak boleh mengubah identitas klien"


def test_x_real_ip_juga_diabaikan(monkeypatch):
    from app.core.config import settings

    monkeypatch.setattr(settings, "TRUSTED_PROXIES", [])
    assert get_client_ip(_request({"X-Real-IP": "8.8.8.8"})) == "203.0.113.9"


def test_xff_dipercaya_hanya_dari_proxy(monkeypatch):
    from app.core.config import settings

    monkeypatch.setattr(settings, "TRUSTED_PROXIES", ["10.0.0.5"])
    monkeypatch.setattr(settings, "TRUSTED_PROXY_HOPS", 1)

    # Peer BUKAN proxy -> header diabaikan
    assert get_client_ip(_request({"X-Forwarded-For": "1.2.3.4"}, peer="203.0.113.9")) == "203.0.113.9"

    # Peer = proxy tepercaya -> entri paling kanan dipakai
    assert get_client_ip(_request({"X-Forwarded-For": "1.2.3.4"}, peer="10.0.0.5")) == "1.2.3.4"


def test_entri_paling_kanan_dipakai_untuk_rantai_proxy(monkeypatch):
    from app.core.config import settings

    monkeypatch.setattr(settings, "TRUSTED_PROXIES", ["10.0.0.5"])
    monkeypatch.setattr(settings, "TRUSTED_PROXY_HOPS", 1)
    # Klien menulis "1.2.3.4" (palsu), proxy menambahkan "198.51.100.7" di kanan.
    req = _request({"X-Forwarded-For": "1.2.3.4, 198.51.100.7"}, peer="10.0.0.5")
    assert get_client_ip(req) == "198.51.100.7", "Entri kiri ditulis klien, tidak boleh dipercaya"


def test_header_bukan_ip_diabaikan(monkeypatch):
    from app.core.config import settings

    monkeypatch.setattr(settings, "TRUSTED_PROXIES", ["10.0.0.5"])
    req = _request({"X-Forwarded-For": "bukan-ip"}, peer="10.0.0.5")
    assert get_client_ip(req) == "10.0.0.5"


def test_limiter_tidak_bisa_dilewati_dengan_xff_berbeda(monkeypatch):
    """Inti temuan audit: 8 XFF berbeda tidak boleh memberi 8 kuota baru."""
    from app.core.config import settings

    monkeypatch.setattr(settings, "TRUSTED_PROXIES", [])
    limiter = InMemoryRateLimiter(name="uji", max_requests=3, window_seconds=60)

    hasil = []
    for i in range(8):
        ip = get_client_ip(_request({"X-Forwarded-For": f"1.2.3.{i}"}))
        allowed, _, _ = limiter.check(ip)
        hasil.append(allowed)

    assert hasil.count(True) == 3, f"Harus tepat 3 permintaan lolos, dapat {hasil.count(True)}"
    assert hasil[3:] == [False] * 5


def test_kuota_login_per_akun_berlaku_lintas_ip(monkeypatch):
    """Brute-force akun yang sama tidak lolos hanya karena berganti IP."""
    from app.core.rate_limiter import rate_limit_login_account as akun

    kunci = "login:abc123"
    hasil = [akun.check_key(kunci)[0] for _ in range(10)]
    assert hasil.count(True) == akun.max_requests
    assert hasil[-1] is False


def test_login_api_menolak_setelah_batas_akun(monkeypatch):
    """/api/auth/login mengembalikan 429 walau IP berbeda-beda."""
    from app.api import auth as auth_module
    from app.main import app

    monkeypatch.setattr(auth_module.rate_limit_login_account, "max_requests", 2)

    with TestClient(app) as c:
        kode = []
        for i in range(4):
            r = c.post(
                "/api/auth/login",
                json={"email": "target@karma.ac.id", "password": "salah-terus"},
                headers={"X-Forwarded-For": f"9.9.9.{i}"},
            )
            kode.append(r.status_code)
    assert 429 in kode, f"Harus ada 429 setelah batas akun, dapat {kode}"
