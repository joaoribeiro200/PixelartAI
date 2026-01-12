from app.providers.base import AIProvider, ProviderType
from app.providers.gemini_provider import GeminiProvider
from app.providers.local_provider import LocalProvider


def get_provider(
    provider_type: ProviderType | str,
    api_key: str,
    model: str | None = None
) -> AIProvider:
    if isinstance(provider_type, str):
        try:
            provider_type = ProviderType(provider_type.lower())
        except ValueError:
            raise ValueError(f"Unknown provider: {provider_type}")
    
    match provider_type:
        case ProviderType.GEMINI:
            return GeminiProvider(api_key=api_key, model=model)
        case ProviderType.LOCAL:
            return LocalProvider(api_key=api_key)
        case ProviderType.OPENAI:
            raise NotImplementedError("OpenAI provider not yet implemented")
        case ProviderType.REPLICATE:
            raise NotImplementedError("Replicate provider not yet implemented")
        case _:
            raise ValueError(f"Unknown provider type: {provider_type}")


def list_available_providers() -> list[dict]:
    return [
        {
            "id": ProviderType.GEMINI.value,
            "name": "Google Gemini",
            "status": "available",
            "requires_api_key": True,
            "models": [
                "gemini-2.5-flash-image",
                "gemini-3-pro-image-preview"
            ],
        },
        {
            "id": ProviderType.LOCAL.value,
            "name": "Local (Algorithmic)",
            "status": "available",
            "requires_api_key": False,
            "models": ["algorithmic"],
        },
        {
            "id": ProviderType.OPENAI.value,
            "name": "OpenAI",
            "status": "coming_soon",
            "requires_api_key": True,
            "models": [],
        },
        {
            "id": ProviderType.REPLICATE.value,
            "name": "Replicate",
            "status": "coming_soon",
            "requires_api_key": True,
            "models": [],
        },
    ]
