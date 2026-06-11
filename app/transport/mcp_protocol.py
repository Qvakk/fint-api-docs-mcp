"""MCP Protocol handler — JSON-RPC 2.0 over SSE streaming."""
import json
from typing import AsyncGenerator, Dict, Any, Callable, Awaitable
from app.logging import logger


def jsonrpc_response(id: Any, result: Any) -> dict:
    return {"jsonrpc": "2.0", "id": id, "result": result}


def jsonrpc_error(id: Any, code: int, message: str) -> dict:
    return {"jsonrpc": "2.0", "id": id, "error": {"code": code, "message": message}}


TOOL_DEFINITIONS = [
    {"name": "search_docs", "description": "Semantic vector search across FINT documentation", "inputSchema": {"type": "object", "properties": {"query": {"type": "string", "description": "Search query"}, "language": {"type": "string", "description": "Optional language filter"}}, "required": ["query"]}},
    {"name": "fetch_docs", "description": "Fetch raw documentation content from an allowed FINT/GitHub URL", "inputSchema": {"type": "object", "properties": {"url": {"type": "string", "description": "URL to fetch documentation from"}}, "required": ["url"]}},
    {"name": "list_fint_guides", "description": "List all available FINT how-to guide topics (OAuth2, JSON schemas, test client, fint-curl, federation, etc.)", "inputSchema": {"type": "object", "properties": {}}},
    {"name": "get_fint_guide", "description": "Fetch a specific FINT how-to guide by topic (e.g. 'oauth2', 'json_schema', 'test_client', 'fint_curl', 'federation')", "inputSchema": {"type": "object", "properties": {"topic": {"type": "string", "description": "Guide topic key. Use list_fint_guides to see all available topics."}}, "required": ["topic"]}},
    {"name": "list_fint_domains", "description": "List FINT information model domains and their resource classes (administrasjon, utdanning, okonomi, felles)", "inputSchema": {"type": "object", "properties": {}}},
    {"name": "get_fint_schema", "description": "Get the JSON Schema URL for a FINT domain/class, or list available classes for a domain", "inputSchema": {"type": "object", "properties": {"domain": {"type": "string", "description": "FINT domain, e.g. 'administrasjon', 'utdanning'"}, "class_name": {"type": "string", "description": "Optional class name, e.g. 'personalressurs'"}}, "required": ["domain"]}},
    {"name": "list_fint_environments", "description": "List FINT environments (play-with-fint, beta, api) with base URLs and test client links", "inputSchema": {"type": "object", "properties": {}}},
    {"name": "get_fint_endpoints", "description": "Get canonical FINT API endpoints for an environment (base URL, IDP token URL, test client, schema registry, Kundeportalen)", "inputSchema": {"type": "object", "properties": {"environment": {"type": "string", "description": "FINT environment: play-with-fint (default) | beta | api"}}}},
    {"name": "get_integration_blueprint", "description": "One-shot integration blueprint for FINT. Returns requirements, endpoints, ready-to-use code examples (python + curl + bash), validation checklist, FAQ, and related guides. client_type: 'consumer' (hente data) or 'provider' (levere data/adapter).", "inputSchema": {"type": "object", "properties": {"client_type": {"type": "string", "description": "Client type: consumer | provider"}, "environment": {"type": "string", "description": "FINT environment: play-with-fint (default) | beta | api"}, "language": {"type": "string", "description": "Code-sample language: python (default) | curl | bash"}}, "required": ["client_type"]}},
    {"name": "get_openapi_spec", "description": "Generate a complete OpenAPI 3.0.3 specification for the FINT API — OAuth2 token endpoint, HAL+JSON resources, JSON Schema registry, test client, and Kundeportalen. Environment-aware (play-with-fint | beta | api).", "inputSchema": {"type": "object", "properties": {"environment": {"type": "string", "description": "FINT environment: play-with-fint (default) | beta | api"}}}},
]


async def sse_event(event: str, data: dict) -> str:
    payload = json.dumps(data, default=str)
    return f"event: {event}\ndata: {payload}\n\n"


class MCPProtocolHandler:
    """Handles JSON-RPC 2.0 MCP requests and produces SSE stream responses."""

    def __init__(self, tool_handlers: Dict[str, Callable[..., Awaitable[Any]]]):
        self.tool_handlers = tool_handlers

    async def handle_request(self, body: dict) -> AsyncGenerator[str, None]:
        method = body.get("method", "")
        request_id = body.get("id")
        params = body.get("params", {})

        logger.info("mcp_request", method=method, id=request_id)

        try:
            if method == "initialize":
                result = await self._handle_initialize(params)
                yield await sse_event("message", jsonrpc_response(request_id, result))
            elif method == "notifications/initialized":
                pass
            elif method == "tools/list":
                result = {"tools": TOOL_DEFINITIONS}
                yield await sse_event("message", jsonrpc_response(request_id, result))
            elif method == "tools/call":
                tool_name = params.get("name", "")
                arguments = params.get("arguments", {})
                result = await self._call_tool(tool_name, arguments)
                yield await sse_event("message", jsonrpc_response(request_id, result))
            elif method == "ping":
                yield await sse_event("message", jsonrpc_response(request_id, {}))
            else:
                yield await sse_event("message", jsonrpc_error(request_id, -32601, f"Method not found: {method}"))
        except Exception as e:
            logger.error("mcp_handler_error", method=method, error=str(e))
            yield await sse_event("message", jsonrpc_error(request_id, -32603, str(e)))

    async def _handle_initialize(self, params: dict) -> dict:
        requested = params.get("protocolVersion", "2024-11-05")
        protocol_version = requested if requested in ("2024-11-05", "2025-03-26") else "2024-11-05"
        return {"protocolVersion": protocol_version, "capabilities": {"tools": {}}, "serverInfo": {"name": "fint-api-docs-mcp", "version": "0.1.0"}}

    async def _call_tool(self, tool_name: str, arguments: dict) -> dict:
        handler = self.tool_handlers.get(tool_name)
        if handler is None:
            raise ValueError(f"Unknown tool: {tool_name}")
        result = await handler(**arguments)
        content_text = json.dumps(result, default=str, indent=2)
        return {"content": [{"type": "text", "text": content_text}]}
