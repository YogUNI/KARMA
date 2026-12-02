from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List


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

    # Database URL
    DATABASE_URL: str = "postgresql+psycopg://karma_user:karma_pass@localhost:5432/karma"

    # JWT Settings
    JWT_SECRET: str = "supersecret_karma_key_for_development_only_change_in_production"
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

    # Embedding & Duplicate Detection Settings (docs/06 §4)
    EMBEDDING_MODEL: str = "paraphrase-multilingual-MiniLM-L12-v2"
    EMBEDDING_DIM: int = 128
    DUP_THRESHOLD_HIGH: float = 0.85
    DUP_THRESHOLD_LOW: float = 0.65

    # Contact Privacy Encryption (docs/14 T-67 & docs/10 §2)
    CONTACT_ENCRYPTION_KEY: str | None = "x3iJKnEM5QmhrBc7NUb7n3FthQGf8aDSYEH0lEWD5i4="

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )


settings = Settings()
