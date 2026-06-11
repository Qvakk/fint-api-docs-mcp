"""HTTP streaming transport for the FINT API Docs MCP server."""
import json
from typing import AsyncGenerator, Any
from fastapi.responses import StreamingResponse
from app.logging import logger


async def stream_json_response(data: Any) -> AsyncGenerator[str, None]:
    try:
        yield f"data: {json.dumps(data)}\n\n"
        yield "data: [DONE]\n\n"
    except Exception as e:
        logger.error("stream_json_error", error=str(e))
        yield f'data: {{"error": "{str(e)}"}}\n\n'
        yield "data: [DONE]\n\n"


async def stream_tool_response(generator: AsyncGenerator[Any, None]) -> AsyncGenerator[str, None]:
    try:
        async for chunk in generator:
            yield f"data: {json.dumps(chunk)}\n\n"
        yield "data: [DONE]\n\n"
    except Exception as e:
        logger.error("stream_tool_error", error=str(e))
        yield f'data: {{"error": "{str(e)}"}}\n\n'
        yield "data: [DONE]\n\n"


def create_streaming_response(generator: AsyncGenerator[str, None]) -> StreamingResponse:
    return StreamingResponse(
        generator,
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive", "Access-Control-Allow-Origin": "*"},
    )
