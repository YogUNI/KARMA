from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str = Field(default="ok", description="Status operasional layanan API")
    version: str = Field(default="1.0.0", description="Versi build API")
    environment: str = Field(default="development", description="Lingkungan runtime")
