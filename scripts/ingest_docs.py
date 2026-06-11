"""Script for ingesting FINT documentation into the vector store."""
import asyncio, os, sys
from typing import List

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from app.services.docs_service import DocsService
from app.logging import logger
from app.tools.fint_guides import FINT_GUIDES

DOCS_SOURCES: List[str] = [
    guide["url"]
    for topic, guide in FINT_GUIDES.items()
    if topic in {"technical_index", "integrate_index", "oauth2", "json_schema", "test_client", "fint_curl", "federation", "get_started", "information_model", "customer_portal", "what_is_fint"}
]


async def ingest_documentation_sources(sources: List[str]) -> None:
    logger.info("ingestion_starting", source_count=len(sources))
    docs_service = DocsService()
    try:
        for i, url in enumerate(sources, 1):
            logger.info("ingesting_source", index=i, total=len(sources), url=url)
            try:
                await docs_service.ingest_documentation(url)
                logger.info("source_ingested", url=url)
            except Exception as e:
                logger.error("source_ingest_failed", url=url, error=str(e))
        logger.info("ingestion_completed")
    finally:
        await docs_service.close()


def main():
    logger.info("fint_documentation_ingestion_script_starting")
    asyncio.run(ingest_documentation_sources(DOCS_SOURCES))


if __name__ == "__main__":
    main()
