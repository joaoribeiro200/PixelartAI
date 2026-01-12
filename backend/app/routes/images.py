from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import StreamingResponse
from typing import Annotated
import json

from app.services.pixelart_service import convert_to_pixelart, validate_api_key
from app.models.requests import ConversionOptions, ValidateKeyRequest
from app.models.responses import (
    ValidationResponse,
    ProvidersListResponse,
    ProviderInfo,
    PalettesListResponse,
    PaletteInfo
)
from app.providers.factory import list_available_providers
from app.config import settings

router = APIRouter(prefix="/images", tags=["images"])


@router.post("/convert", response_class=StreamingResponse)
async def convert_image(
    file: Annotated[UploadFile, File(description="Image file to convert")],
    options: Annotated[str | None, Form(description="JSON conversion options")] = None
):
    parsed_options = None
    if options:
        try:
            options_dict = json.loads(options)
            parsed_options = ConversionOptions(**options_dict)
        except json.JSONDecodeError:
            raise HTTPException(status_code=400, detail="Invalid JSON in options")
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Invalid options: {str(e)}")
    
    return await convert_to_pixelart(file, parsed_options)


@router.post("/validate-key", response_model=ValidationResponse)
async def validate_provider_key(request: ValidateKeyRequest):
    is_valid, message = await validate_api_key(request.provider, request.api_key)
    return ValidationResponse(valid=is_valid, message=message, provider=request.provider.value)


@router.get("/providers", response_model=ProvidersListResponse)
async def get_providers():
    providers_data = list_available_providers()
    providers = [ProviderInfo(**p) for p in providers_data]
    return ProvidersListResponse(providers=providers)


@router.get("/palettes", response_model=PalettesListResponse)
async def get_palettes():
    palettes_config = settings.palettes
    palettes = [
        PaletteInfo(id=palette_id, name=data["name"], colors=data["colors"])
        for palette_id, data in palettes_config.items()
    ]
    return PalettesListResponse(palettes=palettes)