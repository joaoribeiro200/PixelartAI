from abc import ABC, abstractmethod
from enum import Enum
from PIL import Image


class ProviderType(str, Enum):
    GEMINI = "gemini"
    OPENAI = "openai"
    REPLICATE = "replicate"
    LOCAL = "local"


class AIProvider(ABC):
    def __init__(self, api_key: str):
        self.api_key = api_key
    
    @property
    @abstractmethod
    def name(self) -> str:
        pass
    
    @property
    @abstractmethod
    def supported_models(self) -> list[str]:
        pass
    
    @abstractmethod
    async def generate_pixel_art(
        self,
        image: Image.Image,
        prompt: str,
        palette: str | None = None,
        **kwargs
    ) -> Image.Image:
        pass
    
    @abstractmethod
    async def validate_api_key(self) -> bool:
        pass
