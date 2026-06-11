"""Configuration module for the FINT API Docs MCP server."""
from typing import Optional
from pydantic import BaseModel


class Settings(BaseModel):
    """Application settings."""

    # FINT Kundeportalen client credentials (optional)
    FINT_CLIENT_ID: Optional[str] = None
    FINT_CLIENT_SECRET: Optional[str] = None
    FINT_USERNAME: Optional[str] = None
    FINT_PASSWORD: Optional[str] = None
    FINT_SCOPE: str = "fint-client"
    FINT_ASSET_ID: str = "fintlabs.no"

    # Vector store settings
    VECTOR_DIMENSION: int = 768
    VECTOR_STORE_PATH: str = "data/embeddings"

    # Cache settings (seconds)
    VERSION_CACHE_TTL: int = 3600
    DOCS_CACHE_TTL: int = 86400

    # API settings
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    API_DEBUG: bool = False

    # Auth settings
    AUTH_ENABLED: bool = False
    API_KEY: Optional[str] = None
    API_KEY_HEADER: str = "Authorization"
    API_KEY_SCHEME: str = "Bearer"

    # CORS settings
    CORS_ORIGINS: list = ["*"]
    CORS_CREDENTIALS: bool = True
    CORS_METHODS: list = ["*"]
    CORS_HEADERS: list = ["*"]

    # Metrics settings
    METRICS_ENABLED: bool = True

    # FINT environment: play-with-fint | beta | api
    FINT_ENV: str = "play-with-fint"

    @property
    def FINT_API_BASE_URL(self) -> str:
        return {
            "play-with-fint": "https://play-with-fint.felleskomponent.no",
            "beta": "https://beta.felleskomponent.no",
            "api": "https://api.felleskomponent.no",
        }.get(self.FINT_ENV, "https://play-with-fint.felleskomponent.no")

    @property
    def FINT_IDP_URL(self) -> str:
        return "https://idp.felleskomponent.no/nidp/oauth/nam/token"

    @property
    def FINT_SCHEMA_URL(self) -> str:
        return "https://schema.fintlabs.no"

    @property
    def FINT_KUNDEPORTAL_URL(self) -> str:
        return "https://kunde.felleskomponent.no"

    @property
    def FINT_DOCS_URL(self) -> str:
        return "https://www.fintlabs.no"

    class Config:
        env_file = ".env"


settings = Settings()
