"""Request models for the FINT API Docs MCP server."""
from typing import Optional
from pydantic import BaseModel, Field


class SearchDocsRequest(BaseModel):
    query: str
    language: Optional[str] = None


class FetchDocsRequest(BaseModel):
    url: str


class GetGuideRequest(BaseModel):
    topic: str


class FintModelRequest(BaseModel):
    domain: str = Field(..., description="FINT domain, e.g. 'administrasjon', 'utdanning'")
    class_name: Optional[str] = Field(default=None, description="Optional class name, e.g. 'personalressurs'")


class FintApiRequest(BaseModel):
    environment: str = Field(default="play-with-fint", description="FINT environment: play-with-fint | beta | api")
    path: Optional[str] = Field(default=None, description="Optional API path, e.g. '/administrasjon/organisasjon/organisasjonselement'")


class IntegrationBlueprintRequest(BaseModel):
    client_type: str = Field(..., description="Client type: consumer (hente data) | provider (levere data/adapter)")
    environment: str = Field(default="play-with-fint", description="FINT environment: play-with-fint | beta | api")
    language: str = Field(default="python", description="Code-sample language: python | curl | java | bash")


class OpenApiSpecRequest(BaseModel):
    environment: str = Field(default="play-with-fint", description="FINT environment: play-with-fint | beta | api")


class MCPRequest(BaseModel):
    tool: str
    input_data: dict
