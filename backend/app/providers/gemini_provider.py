from google import genai
from google.genai import types
from PIL import Image
from io import BytesIO

from app.providers.base import AIProvider
from app.config import settings


class GeminiProvider(AIProvider):
    DEFAULT_MODEL = "gemini-2.5-flash-image"
    
    def __init__(self, api_key: str, model: str | None = None):
        super().__init__(api_key)
        self.model_name = model or self.DEFAULT_MODEL
        self._client = genai.Client(api_key=api_key)
    
    @property
    def name(self) -> str:
        return "Google Gemini"
    
    @property
    def supported_models(self) -> list[str]:
        return settings.config["providers"]["gemini"]["available_models"]
    
    async def generate_pixel_art(
        self,
        image: Image.Image,
        prompt: str,
        palette: str | None = None,
        **kwargs
    ) -> Image.Image:
        palette_instruction = ""
        if palette and palette in settings.palettes:
            colors = settings.palettes[palette]["colors"]
            palette_instruction = f" Use only these colors: {', '.join(colors)}."
        
        full_prompt = f"{prompt}{palette_instruction}"
        
        response = self._client.models.generate_content(
            model=self.model_name,
            contents=[full_prompt, image],
        )
        
        for part in response.parts:
            if part.inline_data is not None:
                image_bytes = part.inline_data.data
                return Image.open(BytesIO(image_bytes))
        
        raise Exception("No image generated in response")
    
    async def validate_api_key(self) -> bool:
        try:
            self._client.models.generate_content(
                model=self.model_name,
                contents=["Hello"],
            )
            return True
        except Exception:
            return False
