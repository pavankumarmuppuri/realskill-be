from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    firebase_project_id: str = "realskill-demo"
    google_application_credentials: str | None = None
    firebase_service_account_json: str | None = None

    default_org_id: str = "demo-shop"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    enable_seed_endpoint: bool = False

    api_host: str = "0.0.0.0"
    api_port: int = 8000

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
