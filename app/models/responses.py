"""Response models for the FINT API Docs MCP server."""
from typing import List, Optional, Any, Dict
from pydantic import BaseModel


class SearchDocsResponse(BaseModel):
    results: List[Dict[str, Any]]
    query: str


class FetchDocsResponse(BaseModel):
    content: str
    url: str


class GuideSummary(BaseModel):
    topic: str
    title: str


class GuideListResponse(BaseModel):
    guides: List[GuideSummary]


class GuideResponse(BaseModel):
    topic: str
    title: str
    url: str
    content: str


class FintModelResponse(BaseModel):
    domain: str
    class_name: Optional[str] = None
    schema_url: Optional[str] = None
    available_classes: Optional[List[str]] = None
    schema: Optional[Dict[str, Any]] = None


class FintApiResponse(BaseModel):
    environment: str
    base_url: str
    idp_url: str
    test_client_url: str
    endpoints: List[Dict[str, str]]


class RequirementRow(BaseModel):
    property: str
    value: str
    rationale: Optional[str] = None


class CodeExample(BaseModel):
    language: str
    label: str
    code: str


class ValidationCheck(BaseModel):
    check: str
    how: str
    severity: str


class IntegrationBlueprintResponse(BaseModel):
    client_type: str
    environment: str
    title: str
    summary: str
    requirements: List[RequirementRow]
    endpoints: Dict[str, str]
    code_examples: List[CodeExample]
    validation_checklist: List[ValidationCheck]
    faq: List[Dict[str, str]]
    related_guides: List[Dict[str, str]]


class OpenApiSpecResponse(BaseModel):
    environment: str
    spec_url: str
    openapi_spec: Dict[str, Any]


class MCPResponse(BaseModel):
    tool: str
    result: Any
    success: bool
    error: Optional[str] = None
