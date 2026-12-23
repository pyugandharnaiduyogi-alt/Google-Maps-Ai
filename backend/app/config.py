from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_secret: str = "change-this-secret-before-production"
    database_url: str = "sqlite:///./travel_planner.db"
    frontend_origin: str = "http://localhost:3000"
    demo_mode: bool = True
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"
    maps_mcp_enabled: bool = False
    maps_mcp_url: str = "https://mapstools.googleapis.com/mcp"
    maps_mcp_auth_header: str = "Authorization"
    maps_mcp_auth_value: str = ""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()

