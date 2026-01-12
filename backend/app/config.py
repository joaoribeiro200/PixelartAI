from pydantic_settings import BaseSettings
from functools import lru_cache
import json
from pathlib import Path


def load_config() -> dict:
    config_path = Path(__file__).parent.parent / "config.json"
    with open(config_path) as f:
        return json.load(f)


class Settings(BaseSettings):
    debug: bool = False
    
    @property
    def config(self) -> dict:
        return load_config()
    
    @property
    def app_name(self) -> str:
        return self.config["app"]["name"]
    
    @property
    def version(self) -> str:
        return self.config["app"]["version"]
    
    @property
    def conversion_prompt(self) -> str:
        return self.config["conversion"]["prompt"]
    
    @property
    def palettes(self) -> dict:
        return self.config["palettes"]
    
    @property
    def max_file_size(self) -> int:
        return self.config["upload"]["max_file_size_mb"] * 1024 * 1024
    
    @property
    def allowed_extensions(self) -> list[str]:
        return self.config["upload"]["allowed_extensions"]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
