from fastapi import UploadFile, HTTPException
from fastapi.responses import StreamingResponse
from PIL import Image
from io import BytesIO

from app.models.requests import ConversionOptions
from app.providers import get_provider, ProviderType
from app.config import settings


async def convert_to_pixelart(
    file: UploadFile,
    options: ConversionOptions | None = None
) -> StreamingResponse:
    if options is None:
        options = ConversionOptions()
    
    if options.provider != ProviderType.LOCAL and not options.api_key:
        raise HTTPException(
            status_code=400,
            detail=f"API key required for provider '{options.provider.value}'"
        )
    
    try:
        contents = await file.read()
        image = Image.open(BytesIO(contents))
        
        provider = get_provider(
            provider_type=options.provider,
            api_key=options.api_key or "",
            model=options.model
        )
        
        result_image = await provider.generate_pixel_art(
            image=image,
            prompt=settings.conversion_prompt,
            palette=options.palette,
            dither=options.dither,
            pixel_size=options.pixel_size
        )
        
        output_buffer = BytesIO()
        result_image.save(output_buffer, format="PNG")
        output_buffer.seek(0)
        
        original_name = file.filename or "image"
        base_name = original_name.rsplit(".", 1)[0] if "." in original_name else original_name
        
        return StreamingResponse(
            output_buffer,
            media_type="image/png",
            headers={
                "Content-Disposition": f"attachment; filename={base_name}_pixelart.png",
                "X-Provider-Used": provider.name
            }
        )
    
    except NotImplementedError as e:
        raise HTTPException(status_code=501, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Conversion failed: {str(e)}")


async def validate_api_key(provider_type: ProviderType, api_key: str) -> tuple[bool, str]:
    try:
        provider = get_provider(provider_type=provider_type, api_key=api_key)
        is_valid = await provider.validate_api_key()
        
        if is_valid:
            return True, f"API key valid for {provider.name}"
        return False, f"Invalid API key for {provider.name}"
    
    except NotImplementedError as e:
        return False, str(e)
    except Exception as e:
        return False, f"Validation error: {str(e)}"
