from pydantic import field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import ClassVar, List


class Settings(BaseSettings):
    PROJECT_NAME: str = "KARMA API"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api"
    ENVIRONMENT: str = "development"

    # CORS Origins (ALLOWED_ORIGINS) - Wildcard '*' dilarang keras (docs/10 §2 & docs/14 T-43.2)
    ALLOWED_ORIGINS: List[str] = [
        "http://localhost:4040",
        "http://localhost:5173",
        "http://127.0.0.1:4040",
        "http://127.0.0.1:5173",
    ]
    # Alias kompatibilitas
    CORS_ORIGINS: List[str] = [
        "http://localhost:4040",
        "http://localhost:5173",
        "http://127.0.0.1:4040",
        "http://127.0.0.1:5173",
    ]

    @field_validator("ALLOWED_ORIGINS", "CORS_ORIGINS", mode="after")
    @classmethod
    def validate_no_wildcard_cors(cls, v: List[str]) -> List[str]:
        for origin in v:
            if origin.strip() == "*":
                raise ValueError("Wildcard '*' dilarang keras pada konfigurasi CORS demi keamanan kredensial dan privasi (docs/14 T-43.2).")
        return v

    # Security Headers & Body Limit Settings (docs/14 T-43.2)
    MAX_REQUEST_BODY_BYTES: int = 1_048_576  # 1 MB batas payload anti-DoS
    SECURITY_HEADERS_ENABLED: bool = True

    # E-29: jumlah proxy tepercaya di depan aplikasi.
    # `X-Forwarded-For` dipercaya HANYA bila permintaan datang dari proxy yang
    # alamatnya ada di daftar ini. Default kosong = header diabaikan total
    # (aplikasi diakses langsung), sehingga XFF palsu tidak bisa memecah kuota.
    TRUSTED_PROXIES: List[str] = []
    # Jumlah entri paling kanan yang dilewati saat membaca XFF.
    # 1 = satu reverse proxy (nginx/traefik) di depan aplikasi.
    TRUSTED_PROXY_HOPS: int = 1

    # Database URL
    DATABASE_URL: str = "postgresql+psycopg://karma_user:karma_pass@localhost:5432/karma"
    # E-30: echo SQL ke log harus OPT-IN. Sebelumnya `ENVIRONMENT=development`
    # otomatis menyalakannya, sehingga teks keluhan (parameter query) tercetak
    # ke terminal/log — melanggar aturan privasi "teks keluhan tidak boleh masuk log".
    DB_ECHO: bool = False

    # JWT Settings
    # E-28: TIDAK ADA default di kode. Nilai wajib dari environment (.env / secrets).
    # Tanpa nilai, aplikasi menolak start (fail-fast) agar token tidak pernah
    # ditandatangani dengan kunci yang tertulis di repo publik.
    JWT_SECRET: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # LLM Settings
    LLM_PROVIDER: str = "gemini"
    LLM_MODEL: str = "gemini-3.1-flash-lite"
    LLM_FALLBACK_PROVIDER: str = "mock"
    LLM_FALLBACK_MODEL: str = "mock-model"
    GEMINI_API_KEY: str | None = None
    GEMINI_API_KEY_2: str | None = None
    OPENAI_API_KEY: str | None = None
    DEEPSEEK_API_KEY: str | None = None
    LLM_TEMPERATURE: float = 0.1
    LLM_MAX_TOKENS: int = 2048
    LLM_TIMEOUT_SECONDS: int = 30
    LLM_DAILY_LIMIT: int = 500
    LLM_CACHE_DIR: str = ".cache/llm"
    PROMPT_VERSION: str = "v2"
    FEWSHOT_VERSION: str = "v2"

    # Ensemble model lokal vs LLM (E-03)
    # "advisory" (default): model lokal hanya memberi sinyal tambahan; keputusan disposisi tetap milik LLM.
    # "override"          : model lokal boleh menimpa target_biro LLM (perilaku lama; hanya untuk eksperimen,
    #                       karena terukur menurunkan akurasi pada teks mahasiswa asli).
    ENSEMBLE_MODE: str = "advisory"
    ENSEMBLE_REVIEW_ON_DISAGREEMENT: bool = True

    # Guard KSJ deterministik sebelum LLM (E-04). Matikan hanya untuk eksperimen ablasi.
    KSJ_GUARD_ENABLED: bool = True

    # Ambang keyakinan model LOKAL setelah kalibrasi temperature (E-10).
    # Diturunkan dari kurva precision-coverage pada 60 keluhan asli (bukan tebakan):
    #   LOCAL_CONFIDENCE_THRESHOLD 0,73 -> cakupan 85% dengan presisi 86%
    #   LOCAL_OVERRIDE_THRESHOLD   0,88 -> presisi ~90%
    # Sumber angka: experiments/results/calibration_report.json
    LOCAL_CONFIDENCE_THRESHOLD: float = 0.73
    LOCAL_OVERRIDE_THRESHOLD: float = 0.88

    # Ambang keyakinan LLM. BELUM TERUKUR pada LLM sungguhan (kebijakan: LLM di-mock di tes,
    # tidak boleh memanggil API untuk kalibrasi) -> nilai awal dipertahankan, wajib diukur di E-18.
    CONFIDENCE_THRESHOLD: float = 0.6

    # Notifikasi tiket masuk (E-20). Default MATI agar tes/demo tidak mengirim apa pun.
    # Isi notifikasi TIDAK PERNAH memuat teks keluhan (hanya kode tiket, biro,
    # kategori, prioritas, tenggat).
    NOTIFICATION_ENABLED: bool = False
    NOTIFICATION_CHANNEL: str = "none"  # none | log | smtp
    SMTP_HOST: str | None = None
    SMTP_PORT: int = 25
    SMTP_USER: str | None = None
    SMTP_PASSWORD: str | None = None
    SMTP_FROM: str = "karma@localhost"
    SMTP_STARTTLS: bool = False

    # Embedding & Duplicate Detection Settings (docs/06 §4)
    # E-18: backend `hash` = lama (tanpa dependensi eksternal, cepat, tapi BUKAN
    # semantik). `sentence-transformers` = embedding semantik sungguhan; wajib
    # memasang paket + mengunduh model (butuh persetujuan dependensi).
    EMBEDDING_BACKEND: str = "hash"
    EMBEDDING_CACHE_DIR: str = ".cache/embeddings"
    EMBEDDING_MODEL: str = "paraphrase-multilingual-MiniLM-L12-v2"
    EMBEDDING_DIM: int = 128
    # E-18: ambang DIUKUR, bukan ditebak. Sumber: experiments/results/dup_threshold_calibration.json
    # 600 pasangan berlabel (300 duplikat keluarga sama + 300 beda biro):
    #   HIGH 0,80 -> precision 0,949 / recall 0,930 / F1 0,939  (terbaik)
    #   HIGH 0,85 -> precision 0,996 / recall 0,793 / F1 0,883  (nilai lama, recall rendah)
    DUP_THRESHOLD_HIGH: float = 0.80
    DUP_THRESHOLD_LOW: float = 0.65

    # Contact Privacy Encryption (docs/14 T-67 & docs/10 §2)
    # E-28: kunci Fernet juga tanpa default. Bila kosong, penyimpanan kontak
    # menolak (RuntimeError) dan /health melaporkan status degraded.
    CONTACT_ENCRYPTION_KEY: str | None = None

    # E-28: kunci yang pernah bocor di riwayat repo / placeholder tidak boleh dipakai.
    KUNCI_TERLARANG: ClassVar[set[str]] = {
        "supersecret_karma_key_for_development_only_change_in_production",
        "x3iJKnEM5QmhrBc7NUb7n3FthQGf8aDSYEH0lEWD5i4=",
        "changeme",
        "secret",
        "rahasia",
    }

    @field_validator("JWT_SECRET")
    @classmethod
    def _validasi_jwt_secret(cls, v: str) -> str:
        v = (v or "").strip()
        if not v:
            raise ValueError(
                "JWT_SECRET kosong. Isi JWT_SECRET di .env (minimal 32 karakter acak, "
                "contoh: python -c \"import secrets;print(secrets.token_urlsafe(48))\")."
            )
        if v in cls.KUNCI_TERLARANG:
            raise ValueError(
                "JWT_SECRET memakai nilai default yang pernah bocor di repo. "
                "Ganti dengan kunci acak baru sebelum menjalankan aplikasi."
            )
        if len(v) < 32:
            raise ValueError("JWT_SECRET terlalu pendek (minimal 32 karakter).")
        return v

    @field_validator("CONTACT_ENCRYPTION_KEY")
    @classmethod
    def _validasi_kunci_kontak(cls, v: str | None) -> str | None:
        if v is None:
            return None
        v = v.strip()
        if not v:
            return None
        if v in cls.KUNCI_TERLARANG:
            raise ValueError(
                "CONTACT_ENCRYPTION_KEY memakai nilai default yang pernah bocor di repo. "
                "Buat kunci baru: python -c \"from cryptography.fernet import Fernet;"
                "print(Fernet.generate_key().decode())\""
            )
        return v

    @model_validator(mode="after")
    def _validasi_production(self):
        """Di production seluruh kunci wajib ada (fail-fast, bukan diam-diam lemah)."""
        if self.ENVIRONMENT.lower() in {"production", "prod", "staging"}:
            if not self.CONTACT_ENCRYPTION_KEY:
                raise ValueError(
                    "ENVIRONMENT=production membutuhkan CONTACT_ENCRYPTION_KEY "
                    "agar kontak pengadu dapat dienkripsi."
                )
        return self

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )


settings = Settings()
