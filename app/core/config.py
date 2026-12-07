"""Configuración leída de variables de entorno (archivo .env en local)."""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str  # ej. postgresql+psycopg://pulso:clave@db:5432/pulso
    secret_key: str  # firma de sesiones; nunca la subas a GitHub
    environment: str = "dev"  # dev | prod


settings = Settings()
