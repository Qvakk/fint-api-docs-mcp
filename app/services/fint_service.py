"""FINT service — API endpoints, environments, OAuth2 token flow, JSON schemas."""
import httpx
from typing import Dict, Any, List, Optional
from cachetools import TTLCache
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from app.config import settings
from app.logging import logger


# Known FINT domains and their common resource classes
FINT_DOMAINS: Dict[str, List[str]] = {
    "administrasjon": [
        "organisasjon/organisasjonselement",
        "personal/personalressurs",
        "personal/person",
        "arkiv/sak",
        "arkiv/journalpost",
        "arkiv/dokument",
    ],
    "utdanning": [
        "elev/elev",
        "elev/elevforhold",
        "elev/fravar",
        "elev/karakterverdi",
        "skole/skole",
        "skole/skoleressurs",
        "timeplan/undervisningsgruppe",
    ],
    "okonomi": [
        "regnskap/budsjett",
        "regnskap/faktura",
    ],
    "felles": [
        "person/person",
        "kodeverk/kodeverk",
    ],
}

# FINT environments
FINT_ENVIRONMENTS: Dict[str, Dict[str, str]] = {
    "play-with-fint": {
        "base_url": "https://play-with-fint.felleskomponent.no",
        "test_client": "https://play-with-fint.felleskomponent.no/test-client/",
        "description": "Sandbox environment — no authentication required for test-client",
    },
    "beta": {
        "base_url": "https://beta.felleskomponent.no",
        "test_client": "https://beta.felleskomponent.no/test-client/",
        "description": "Beta/pre-production environment — requires Kundeportalen credentials",
    },
    "api": {
        "base_url": "https://api.felleskomponent.no",
        "test_client": "https://api.felleskomponent.no/test-client/",
        "description": "Production environment — requires Kundeportalen credentials",
    },
}


class FintService:
    """Service for FINT API interactions."""

    def __init__(self):
        self.client = httpx.AsyncClient(
            timeout=httpx.Timeout(30.0),
            headers={"User-Agent": "fint-api-docs-mcp/0.1.0"},
        )
        self.cache = TTLCache(maxsize=100, ttl=settings.VERSION_CACHE_TTL)

    @staticmethod
    def list_environments() -> List[Dict[str, str]]:
        return [
            {"name": k, "base_url": v["base_url"], "test_client": v["test_client"], "description": v["description"]}
            for k, v in FINT_ENVIRONMENTS.items()
        ]

    @staticmethod
    def list_domains() -> List[Dict[str, Any]]:
        return [
            {"domain": domain, "classes": classes}
            for domain, classes in FINT_DOMAINS.items()
        ]

    @staticmethod
    def get_schema_url(domain: str, class_name: str) -> str:
        return f"https://schema.fintlabs.no/{domain}/{class_name}.json"

    @staticmethod
    def get_idp_url() -> str:
        return "https://idp.felleskomponent.no/nidp/oauth/nam/token"

    @staticmethod
    def get_kundeportalen_url() -> str:
        return "https://kunde.felleskomponent.no"

    async def get_api_endpoints(self, environment: str) -> Dict[str, Any]:
        env = self._normalize_env(environment)
        env_info = FINT_ENVIRONMENTS[env]
        return {
            "environment": env,
            "base_url": env_info["base_url"],
            "idp_url": self.get_idp_url(),
            "test_client_url": env_info["test_client"],
            "kundeportalen_url": self.get_kundeportalen_url(),
            "schema_url": "https://schema.fintlabs.no",
            "endpoints": [
                {"name": "test_client", "url": env_info["test_client"], "description": "Web-based test client for exploring FINT data"},
                {"name": "idp_token", "url": self.get_idp_url(), "description": "OAuth2 token endpoint (Resource Owner Password Credentials grant)"},
                {"name": "kundeportalen", "url": self.get_kundeportalen_url(), "description": "Kundeportalen — get your client_id, client_secret, username, password, scope, and assetId"},
                {"name": "schema_registry", "url": "https://schema.fintlabs.no", "description": "JSON Schema registry for all FINT information model classes"},
                {"name": "role_catalog", "url": "https://role-catalog.vigoiks.no", "description": "Role catalog for federated access (VIGO-IDP)"},
                {"name": "token_generator", "url": "https://token.fintlabs.no", "description": "Web-based token generator for testing"},
            ],
        }

    @staticmethod
    def _normalize_env(environment: str) -> str:
        env = (environment or "play-with-fint").lower().strip()
        if env not in FINT_ENVIRONMENTS:
            raise ValueError(f"Unknown FINT environment: '{environment}'. Use one of: play-with-fint, beta, api.")
        return env

    async def close(self):
        await self.client.aclose()
