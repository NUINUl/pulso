"""Settings loaded from environment variables (.env file in local development)."""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str  # e.g. postgresql+psycopg://pulso:password@db:5432/pulso
    secret_key: str  # signs session cookies; never commit it
    environment: str = "dev"  # dev | prod


settings = Settings()
