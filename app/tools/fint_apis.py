"""Tool for FINT API endpoints and environments."""
from typing import Dict, Any
from app.services.fint_service import FintService
from app.logging import logger


class FintApisTool:
    def __init__(self, fint_service: FintService):
        self.fint_service = fint_service

    async def list_environments(self) -> list:
        logger.info("listing_fint_environments")
        return self.fint_service.list_environments()

    async def get_endpoints(self, environment: str = "play-with-fint") -> Dict[str, Any]:
        logger.info("getting_fint_endpoints", environment=environment)
        return await self.fint_service.get_api_endpoints(environment)
