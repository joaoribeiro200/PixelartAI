from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str
    version: str


class ValidationResponse(BaseModel):
    valid: bool
    message: str
    provider: str


class ProviderInfo(BaseModel):
    id: str
    name: str
    status: str
    requires_api_key: bool
    models: list[str]


class ProvidersListResponse(BaseModel):
    providers: list[ProviderInfo]


class PaletteInfo(BaseModel):
    id: str
    name: str
    colors: list[str]


class PalettesListResponse(BaseModel):
    palettes: list[PaletteInfo]