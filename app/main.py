"""Main application file for the FINT API Docs MCP server."""
from contextlib import asynccontextmanager
from typing import Dict, Any
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse, StreamingResponse

from app.config import settings
from app.logging import logger
from app.middleware.auth import AuthMiddleware
from app.middleware.metrics import MetricsMiddleware, metrics
from app.middleware.rate_limit import RateLimitMiddleware
from app.models.requests import (
    SearchDocsRequest, FetchDocsRequest, GetGuideRequest,
    FintModelRequest, FintApiRequest, IntegrationBlueprintRequest,
    OpenApiSpecRequest, MCPRequest,
)
from app.models.responses import (
    SearchDocsResponse, FetchDocsResponse, GuideListResponse, GuideResponse,
    FintModelResponse, FintApiResponse, IntegrationBlueprintResponse,
    OpenApiSpecResponse, MCPResponse,
)
from app.services.docs_service import DocsService
from app.services.fint_service import FintService
from app.tools.search_docs import SearchDocsTool
from app.tools.fetch_docs import FetchDocsTool
from app.tools.fint_guides import FintGuideTool
from app.tools.fint_models import FintModelsTool
from app.tools.fint_apis import FintApisTool
from app.tools.integration_blueprint import get_blueprint
from app.tools.openapi import get_openapi_spec
from app.transport.mcp_protocol import MCPProtocolHandler


docs_service: DocsService | None = None
fint_service: FintService | None = None
search_docs_tool: SearchDocsTool | None = None
fetch_docs_tool: FetchDocsTool | None = None
fint_guides_tool: FintGuideTool | None = None
fint_models_tool: FintModelsTool | None = None
fint_apis_tool: FintApisTool | None = None
mcp_protocol_handler: MCPProtocolHandler | None = None


def build_tool_handlers() -> Dict[str, Any]:
    async def list_guides_handler() -> list:
        return await fint_guides_tool.list_guides()

    async def list_domains_handler() -> list:
        return await fint_models_tool.list_domains()

    async def get_schema_handler(domain: str, class_name: str = None) -> dict:
        return await fint_models_tool.get_schema(domain=domain, class_name=class_name)

    async def list_environments_handler() -> list:
        return await fint_apis_tool.list_environments()

    async def get_endpoints_handler(environment: str = "play-with-fint") -> dict:
        return await fint_apis_tool.get_endpoints(environment=environment)

    async def blueprint_handler(client_type: str, environment: str = "play-with-fint", language: str = "python") -> dict:
        return get_blueprint(client_type=client_type, environment=environment, language=language)

    async def openapi_handler(environment: str = "play-with-fint") -> dict:
        return get_openapi_spec(environment=environment)

    return {
        "search_docs": search_docs_tool.search_docs,
        "fetch_docs": fetch_docs_tool.fetch_docs,
        "list_fint_guides": list_guides_handler,
        "get_fint_guide": fint_guides_tool.get_guide,
        "list_fint_domains": list_domains_handler,
        "get_fint_schema": get_schema_handler,
        "list_fint_environments": list_environments_handler,
        "get_fint_endpoints": get_endpoints_handler,
        "get_integration_blueprint": blueprint_handler,
        "get_openapi_spec": openapi_handler,
    }


@asynccontextmanager
async def lifespan(app: FastAPI):
    global docs_service, fint_service, search_docs_tool, fetch_docs_tool
    global fint_guides_tool, fint_models_tool, fint_apis_tool, mcp_protocol_handler

    logger.info("fint_mcp_server_starting", env=settings.FINT_ENV)

    docs_service = DocsService()
    fint_service = FintService()
    search_docs_tool = SearchDocsTool(docs_service)
    fetch_docs_tool = FetchDocsTool(docs_service)
    fint_guides_tool = FintGuideTool()
    fint_models_tool = FintModelsTool(fint_service)
    fint_apis_tool = FintApisTool(fint_service)
    mcp_protocol_handler = MCPProtocolHandler(build_tool_handlers())

    logger.info("fint_mcp_server_started", env=settings.FINT_ENV)
    yield
    logger.info("fint_mcp_server_shutting_down")
    if docs_service:
        await docs_service.close()
    if fint_service:
        await fint_service.close()
    if fint_guides_tool:
        await fint_guides_tool.close()
    logger.info("fint_mcp_server_shut_down")


app = FastAPI(
    title="FINT API Docs MCP Server",
    description="MCP server for FINT (Felles Integrasjons-Tjeneste) API documentation — OAuth2, JSON schemas, adapters, federation.",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(CORSMiddleware, allow_origins=settings.CORS_ORIGINS, allow_credentials=settings.CORS_CREDENTIALS, allow_methods=settings.CORS_METHODS, allow_headers=settings.CORS_HEADERS)
if settings.METRICS_ENABLED:
    app.add_middleware(MetricsMiddleware)
app.add_middleware(RateLimitMiddleware)
app.add_middleware(AuthMiddleware)


@app.get("/")
async def root():
    return {"message": "FINT API Docs MCP Server", "version": "0.1.0", "environment": settings.FINT_ENV, "docs": "/docs", "health": "/health"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


@app.get("/health/deep")
async def deep_health_check():
    status: dict = {"status": "healthy", "checks": {}}
    if docs_service is not None:
        doc_count = docs_service.vector_store.get_document_count()
        status["checks"]["vector_store"] = {"status": "ok" if doc_count > 0 else "empty", "document_count": doc_count}
    else:
        status["checks"]["vector_store"] = {"status": "unavailable"}
    return status


@app.get("/metrics")
async def get_metrics():
    if not settings.METRICS_ENABLED:
        raise HTTPException(status_code=404, detail="Metrics are disabled")
    return PlainTextResponse(content=metrics.generate_prometheus_text())


@app.post("/search-docs", response_model=SearchDocsResponse)
async def search_docs(request: SearchDocsRequest):
    try:
        results = await search_docs_tool.search_docs(query=request.query, language=request.language)
        return SearchDocsResponse(results=results, query=request.query)
    except Exception as e:
        logger.error("search_docs_failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/fetch-docs", response_model=FetchDocsResponse)
async def fetch_docs(request: FetchDocsRequest):
    try:
        content = await fetch_docs_tool.fetch_docs(url=request.url)
        return FetchDocsResponse(content=content, url=request.url)
    except Exception as e:
        logger.error("fetch_docs_failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/fint/guides", response_model=GuideListResponse)
async def list_fint_guides():
    try:
        guides = await fint_guides_tool.list_guides()
        return GuideListResponse(guides=guides)
    except Exception as e:
        logger.error("list_fint_guides_failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/fint/guides/get", response_model=GuideResponse)
async def get_fint_guide(request: GetGuideRequest):
    try:
        result = await fint_guides_tool.get_guide(topic=request.topic)
        return GuideResponse(**result)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error("get_fint_guide_failed", topic=request.topic, error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/fint/domains")
async def list_fint_domains():
    try:
        return {"domains": await fint_models_tool.list_domains()}
    except Exception as e:
        logger.error("list_fint_domains_failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/fint/schema", response_model=FintModelResponse)
async def get_fint_schema(request: FintModelRequest):
    try:
        result = await fint_models_tool.get_schema(domain=request.domain, class_name=request.class_name)
        return FintModelResponse(**result)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error("get_fint_schema_failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/fint/environments")
async def list_fint_environments():
    try:
        return {"environments": await fint_apis_tool.list_environments()}
    except Exception as e:
        logger.error("list_fint_environments_failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/fint/endpoints", response_model=FintApiResponse)
async def get_fint_endpoints(request: FintApiRequest):
    try:
        result = await fint_apis_tool.get_endpoints(environment=request.environment)
        return FintApiResponse(**result)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error("get_fint_endpoints_failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/fint/integration-blueprint", response_model=IntegrationBlueprintResponse)
async def get_integration_blueprint(request: IntegrationBlueprintRequest):
    try:
        result = get_blueprint(client_type=request.client_type, environment=request.environment, language=request.language)
        return IntegrationBlueprintResponse(**result)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error("get_integration_blueprint_failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/fint/openapi-spec", response_model=OpenApiSpecResponse)
async def get_openapi_spec_endpoint(request: OpenApiSpecRequest):
    try:
        result = get_openapi_spec(environment=request.environment)
        return OpenApiSpecResponse(**result)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error("get_openapi_spec_failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/mcp")
async def mcp_endpoint(request: Request):
    try:
        body = await request.json()
    except Exception:
        return Response(content='{"jsonrpc":"2.0","id":null,"error":{"code":-32700,"message":"Parse error"}}', media_type="application/json", status_code=400)
    if body.get("id") is None:
        logger.debug("mcp_notification", method=body.get("method", ""))
        return Response(status_code=202)
    return StreamingResponse(mcp_protocol_handler.handle_request(body), media_type="text/event-stream", headers={"Cache-Control": "no-cache", "Connection": "keep-alive", "X-Accel-Buffering": "no"})


@app.post("/mcp-tool")
async def mcp_tool(request: MCPRequest):
    try:
        result = await route_tool(request.tool, request.input_data)
        return MCPResponse(tool=request.tool, result=result, success=True)
    except ValueError as e:
        logger.warning("mcp_unknown_tool", tool=request.tool, error=str(e))
        return MCPResponse(tool=request.tool, result=None, success=False, error=str(e))
    except Exception as e:
        logger.error("mcp_tool_failed", tool=request.tool, error=str(e))
        return MCPResponse(tool=request.tool, result=None, success=False, error=str(e))


async def route_tool(tool: str, input_data: Dict[str, Any]):
    handler = build_tool_handlers().get(tool)
    if handler is None:
        raise ValueError(f"Unknown tool: {tool}")
    return await handler(**input_data)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host=settings.API_HOST, port=settings.API_PORT, reload=settings.API_DEBUG, log_level="info")
