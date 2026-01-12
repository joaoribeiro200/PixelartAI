from pydantic import BaseModel, Field
from app.providers.base import ProviderType


class ConversionOptions(BaseModel):
    provider: ProviderType = Field(default=ProviderType.GEMINI)
    api_key: str | None = Field(default=None)
    model: str | None = Field(default=None)
    palette: str | None = Field(default=None)
    dither: str | None = Field(default=None)
    pixel_size: int | None = Field(default=None, ge=1, le=64)


class ValidateKeyRequest(BaseModel):
    provider: ProviderType
    api_key: str