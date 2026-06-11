"""Tool for fetching FINT curated how-to guides and learning docs."""
import httpx
from typing import Dict, Any
from cachetools import TTLCache
from app.config import settings
from app.logging import logger


FINT_GUIDES: Dict[str, Dict[str, str]] = {
    "technical_index": {
        "title": "Teknisk dokumentasjon — oversikt",
        "url": "https://www.fintlabs.no/#/technical/index",
    },
    "integrate_index": {
        "title": "Integrere med FINT — oversikt (hente data / levere data)",
        "url": "https://www.fintlabs.no/#/integrate/index",
    },
    "oauth2": {
        "title": "OAuth2 — Resource Owner Password Credentials flow",
        "url": "https://www.fintlabs.no/#/technical/oauth2",
    },
    "json_schema": {
        "title": "JSON — skjema og validering (jsonvalidate)",
        "url": "https://www.fintlabs.no/#/technical/json",
    },
    "test_client": {
        "title": "Testklient — webbasert klient for FINT-data",
        "url": "https://www.fintlabs.no/#/technical/testclient",
    },
    "fint_curl": {
        "title": "FINT curl — kommandolinjeverktøy for å hente data",
        "url": "https://www.fintlabs.no/#/technical/fintcurl",
    },
    "federation": {
        "title": "Federering — oppsett av Azure AD Federering (VIGO-IDP)",
        "url": "https://www.fintlabs.no/#/technical/federation",
    },
    "federation_login": {
        "title": "Logge på en FINT tjeneste (federert)",
        "url": "https://www.fintlabs.no/#/technical/federation/login",
    },
    "federation_troubleshoot": {
        "title": "Feilsøking federert FINT-pålogging",
        "url": "https://www.fintlabs.no/#/technical/federation/troubleshoot",
    },
    "fint_internal": {
        "title": "FINT internt — oversikt over intern struktur",
        "url": "https://www.fintlabs.no/#/technical/fint-internal",
    },
    "get_started": {
        "title": "Kom i gang med FINT",
        "url": "https://www.fintlabs.no/#/getstarted/index",
    },
    "information_model": {
        "title": "Informasjonsmodellen",
        "url": "https://www.fintlabs.no/#/informationmodel/index",
    },
    "customer_portal": {
        "title": "Kundeportalen — få klient-autorisasjonsdetaljer",
        "url": "https://www.fintlabs.no/#/customerportal/index",
    },
    "what_is_fint": {
        "title": "Hva er FINT?",
        "url": "https://www.fintlabs.no/#/whatisfint/index",
    },
    "services": {
        "title": "Tjenester",
        "url": "https://www.fintlabs.no/#/services/index",
    },
}


class FintGuideTool:
    """Tool for fetching FINT how-to guides."""

    def __init__(self):
        self.client = httpx.AsyncClient(
            timeout=httpx.Timeout(30.0),
            headers={"User-Agent": "fint-api-docs-mcp/0.1.0"},
        )
        self.guide_cache = TTLCache(maxsize=200, ttl=settings.DOCS_CACHE_TTL)

    async def list_guides(self) -> list[Dict[str, str]]:
        return [{"topic": key, "title": val["title"]} for key, val in FINT_GUIDES.items()]

    async def get_guide(self, topic: str) -> Dict[str, Any]:
        cache_key = f"guide_{topic}"
        if cache_key in self.guide_cache:
            logger.debug("cache_hit", key=cache_key)
            return self.guide_cache[cache_key]

        guide = FINT_GUIDES.get(topic)
        if not guide:
            matches = [k for k in FINT_GUIDES if topic.lower() in k.lower()]
            if matches:
                guide = FINT_GUIDES[matches[0]]
                topic = matches[0]
            else:
                available = ", ".join(FINT_GUIDES.keys())
                raise ValueError(f"Unknown guide topic: '{topic}'. Available: {available}")

        try:
            response = await self.client.get(guide["url"])
            response.raise_for_status()
            content_type = response.headers.get("content-type", "")
            content = ""
            
            if "html" in content_type:
                from bs4 import BeautifulSoup
                soup = BeautifulSoup(response.text, "html.parser")
                
                # Remove common non-content elements
                for tag in soup(["script", "style", "nav", "footer", "header", "aside", "noscript"]):
                    tag.decompose()
                
                # Try to find main content area first
                main_content = soup.find("main") or soup.find("article") or soup.find("div", class_="content") or soup.find("div", id="content")
                if main_content:
                    content = main_content.get_text(separator="\n", strip=True)
                else:
                    # Fallback to body content
                    body = soup.find("body")
                    if body:
                        content = body.get_text(separator="\n", strip=True)
                    else:
                        content = soup.get_text(separator="\n", strip=True)
                
                # If content is very short, it's likely an SPA with client-side rendering
                if len(content.strip()) < 50:
                    content = f"[Note: This page appears to be a single-page application (SPA) with client-side rendering. The full content is not available through direct HTTP requests. Please visit {guide['url']} in a browser to view the complete documentation.]\n\n" + content
            else:
                content = response.text

            # Ensure content is not empty
            if not content.strip():
                content = f"[No content could be extracted from {guide['url']}. This may be due to client-side rendering or access restrictions.]"

            result = {"topic": topic, "title": guide["title"], "url": guide["url"], "content": content}
            self.guide_cache[cache_key] = result
            logger.info("fetched_guide", topic=topic, title=guide["title"], content_length=len(content))
            return result
        except Exception as e:
            logger.error("fetch_guide_failed", topic=topic, error=str(e))
            raise

    async def close(self):
        await self.client.aclose()
