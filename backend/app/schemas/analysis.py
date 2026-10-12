from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field, field_validator, model_validator


class CategoryEnum(str, Enum):
    AKD = "AKD"  # Akademik dan Penilaian
    DSN = "DSN"  # Dosen dan Pembelajaran
    FAS = "FAS"  # Fasilitas dan Sarana
    KEU = "KEU"  # Keuangan dan Pembayaran
    ADM = "ADM"  # Administrasi dan Layanan
    KMH = "KMH"  # Kemahasiswaan
    KSJ = "KSJ"  # Keamanan dan Kesejahteraan (SENSITIF)
    LNN = "LNN"  # Lainnya


class EmotionEnum(str, Enum):
    NETRAL = "netral"
    KECEWA = "kecewa"
    FRUSTRASI = "frustrasi"
    MARAH = "marah"
    CEMAS = "cemas"
    BERHARAP = "berharap"


class PriorityEnum(str, Enum):
    RENDAH = "Rendah"
    SEDANG = "Sedang"
    TINGGI = "Tinggi"


class EntitiesSchema(BaseModel):
    dosen: Optional[str] = None
    mata_kuliah: Optional[str] = None
    unit: Optional[str] = None
    waktu: Optional[str] = None

    @field_validator("dosen", mode="after")
    @classmethod
    def sanitize_lecturer_entity(cls, v: Optional[str]) -> Optional[str]:
        if not v:
            return None
        # Hanya izinkan format anonymized DOSEN_n (misal: "DOSEN_1", "Pak DOSEN_2")
        # Jika LLM membocorkan nama asli (bukan format DOSEN_n), sanitize jadi None/DOSEN_1
        v_clean = v.strip()
        if "DOSEN_" in v_clean:
            return v_clean
        # Bila bocor nama asli dosen tanpa penanda DOSEN_, hapus demi privasi
        return None


class IssueItem(BaseModel):
    category: CategoryEnum
    detail: str = Field(..., min_length=3, max_length=500)
    entities: EntitiesSchema = Field(default_factory=EntitiesSchema)
    evidence_span: str = Field(..., min_length=1, max_length=500)
    evidence_ok: bool = Field(default=True)


class AnalysisResult(BaseModel):
    """
    Skema kontrak analisis LLM KARMA (Pydantic v2).
    Sesuai docs/06_NLP_PIPELINE.md §2.1 & §2.2
    """
    issues: List[IssueItem] = Field(..., min_length=1, max_length=6)
    emotion: EmotionEnum = Field(default=EmotionEnum.NETRAL)
    sarcasm: bool = Field(default=False)
    priority: PriorityEnum = Field(default=PriorityEnum.SEDANG)
    priority_reason: str = Field(..., min_length=3, max_length=300)
    sensitive: bool = Field(default=False)
    summary: str = Field(..., min_length=3, max_length=300)
    missing_info: List[str] = Field(default_factory=list)
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    needs_human_review: bool = Field(default=False)

    # Metadata teknis eksekusi (non-LLM output)
    valid: bool = Field(default=True)
    error: Optional[str] = None
    raw_response: Optional[str] = Field(default=None, repr=False)

    @model_validator(mode="after")
    def enforce_safety_and_business_rules(self) -> "AnalysisResult":
        # Rule 1: Jika ada isu KSJ -> sensitive harus True dan needs_human_review harus True
        has_ksj = any(issue.category == CategoryEnum.KSJ for issue in self.issues)
        if has_ksj:
            self.sensitive = True
            self.needs_human_review = True
            # Rubrik: KSJ otomatis minimal Tinggi untuk antrean
            self.priority = PriorityEnum.TINGGI

        # Rule 2: Jika sensitive True -> needs_human_review dipaksa True
        if self.sensitive:
            self.needs_human_review = True

        # Rule 3: Validasi evidence_ok
        # Jika ada isu yang evidence-nya meragukan (evidence_ok == False),
        # turunkan confidence dan tandai needs_human_review bila mayoritas gagal
        failed_spans = sum(1 for issue in self.issues if not issue.evidence_ok)
        if failed_spans > 0:
            penalty = 0.2 * failed_spans
            self.confidence = max(0.0, round(self.confidence - penalty, 2))
            if failed_spans >= len(self.issues) / 2:
                self.needs_human_review = True

        # Rule 4: Summary maksimal 300 karakter
        if len(self.summary) > 300:
            self.summary = self.summary[:297] + "..."

        return self
