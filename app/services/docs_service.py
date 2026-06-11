"""Documentation service for fetching and processing FINT docs."""
import httpx
import re
from typing import Dict, List, Optional, Any
from cachetools import TTLCache
from app.config import settings
from app.logging import logger
from app.services.vector_store import VectorStore


class DocsService:
    """Service for fetching and processing documentation."""

    def __init__(self):
        self.client = httpx.AsyncClient(
            timeout=httpx.Timeout(30.0),
            headers={"User-Agent": "fint-api-docs-mcp/0.1.0"},
        )
        self.vector_store = VectorStore()
        self.docs_cache = TTLCache(maxsize=1000, ttl=settings.DOCS_CACHE_TTL)

    async def fetch_documentation(self, url: str) -> str:
        if url in self.docs_cache:
            return self.docs_cache[url]
        try:
            if not self._is_valid_url(url):
                raise ValueError(f"Invalid or disallowed URL: {url}")
            response = await self.client.get(url)
            response.raise_for_status()
            content_type = response.headers.get("content-type", "")
            if "html" in content_type:
                content = self._extract_html_content(response.text)
            else:
                content = response.text
            self.docs_cache[url] = content
            logger.info("fetched_documentation", url=url, content_length=len(content))
            return content
        except httpx.HTTPStatusError as e:
            logger.error("http_error_fetching_docs", url=url, status_code=e.response.status_code)
            raise
        except Exception as e:
            logger.error("error_fetching_docs", url=url, error=str(e))
            raise

    def _is_valid_url(self, url: str) -> bool:
        if not url.startswith(("http://", "https://")):
            return False
        allowed_domains = [
            "www.fintlabs.no", "fintlabs.no",
            "play-with-fint.felleskomponent.no", "beta.felleskomponent.no", "api.felleskomponent.no",
            "schema.fintlabs.no", "idp.felleskomponent.no", "kunde.felleskomponent.no",
            "token.fintlabs.no", "role-catalog.vigoiks.no",
            "github.com", "raw.githubusercontent.com",
        ]
        for domain in allowed_domains:
            if domain in url:
                return True
        return False

    def _extract_html_content(self, html: str) -> str:
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(html, "html.parser")
        for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
            tag.decompose()
        text = soup.get_text()
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = " ".join(chunk for chunk in chunks if chunk)
        return text

    def split_document_by_headers(self, content: str) -> List[Dict[str, Any]]:
        sections = re.split(r"\n##\s+", content)
        chunks = []
        for i, section in enumerate(sections):
            if not section.strip():
                continue
            lines = section.strip().split("\n")
            title = lines[0].strip() if lines else ""
            body = "\n".join(lines[1:]) if len(lines) > 1 else ""
            if len(body.strip()) < 50:
                continue
            chunk: Dict[str, Any] = {"title": title, "content": body, "chunk_id": i, "language": "markdown"}
            code_blocks = re.findall(r"```[\s\S]*?```", body)
            if code_blocks:
                chunk["code_blocks"] = code_blocks
            chunks.append(chunk)
        logger.info("split_document", chunk_count=len(chunks))
        return chunks

    async def ingest_documentation(self, url: str) -> None:
        try:
            content = await self.fetch_documentation(url)
            chunks = self.split_document_by_headers(content)
            self.vector_store.add_documents(chunks)
            logger.info("ingested_documentation", url=url, chunk_count=len(chunks))
        except Exception as e:
            logger.error("ingest_documentation_failed", url=url, error=str(e))
            raise

    def search_documentation(self, query: str, language: Optional[str] = None, k: int = 5) -> List[Dict[str, Any]]:
        return self.vector_store.search(query, k, language)

    async def close(self):
        await self.client.aclose()
