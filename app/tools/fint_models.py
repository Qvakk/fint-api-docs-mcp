"""Tool for FINT JSON schema / information model lookup."""
from typing import Dict, Any, List
from app.services.fint_service import FintService
from app.logging import logger


class FintModelsTool:
    def __init__(self, fint_service: FintService):
        self.fint_service = fint_service

    async def list_domains(self) -> List[Dict[str, Any]]:
        logger.info("listing_fint_domains")
        return self.fint_service.list_domains()

    async def get_schema(self, domain: str, class_name: str = None) -> Dict[str, Any]:
        logger.info("getting_fint_schema", domain=domain, class_name=class_name)
        domains = self.fint_service.list_domains()
        domain_info = next((d for d in domains if d["domain"] == domain), None)
        if not domain_info:
            available = ", ".join(d["domain"] for d in domains)
            raise ValueError(f"Unknown domain: '{domain}'. Available: {available}")

        if class_name:
            schema_url = self.fint_service.get_schema_url(domain, class_name)
            return {
                "domain": domain,
                "class_name": class_name,
                "schema_url": schema_url,
            }
        else:
            return {
                "domain": domain,
                "available_classes": domain_info["classes"],
            }
