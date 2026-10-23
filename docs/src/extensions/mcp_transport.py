"""Streamable HTTP validation around Dash's documentation MCP routes."""

import json
from typing import Any

from fastapi import Request
from starlette.datastructures import MutableHeaders
from starlette.middleware.base import RequestResponseEndpoint
from starlette.responses import JSONResponse, Response


def rpc_error(status: int, code: int, message: str, request_id: str | int | None = None) -> JSONResponse:
    return JSONResponse(
        {"jsonrpc": "2.0", "id": request_id, "error": {"code": code, "message": message}},
        status_code=status,
    )


def validate_message(payload: dict[str, Any]) -> JSONResponse | None:
    raw_id = payload.get("id")
    request_id = None
    if isinstance(raw_id, str) or (isinstance(raw_id, int) and not isinstance(raw_id, bool)):
        request_id = raw_id
    elif "id" in payload:
        return rpc_error(400, -32600, "Invalid Request: id must be a string or integer")
    if payload.get("jsonrpc") != "2.0":
        return rpc_error(400, -32600, "Invalid Request: jsonrpc must be 2.0", request_id)
    if "method" in payload:
        if not isinstance(payload["method"], str) or not payload["method"]:
            return rpc_error(400, -32600, "Invalid Request: method must be a non-empty string", request_id)
        if "params" in payload and not isinstance(payload["params"], dict):
            return rpc_error(400, -32600, "Invalid Request: params must be an object", request_id)
    elif request_id is None or ("result" in payload) == ("error" in payload):
        return rpc_error(400, -32600, "Invalid Request: expected a request, notification, or response", request_id)
    return None


async def read_message(request: Request) -> dict[str, Any] | JSONResponse:
    content_type = request.headers.get("content-type", "").split(";", 1)[0].strip().lower()
    if content_type != "application/json":
        return rpc_error(415, -32600, "Content-Type must be application/json")
    # Dash checks the media type with a case-sensitive substring match.
    MutableHeaders(raw=request.scope["headers"])["content-type"] = "application/json"
    try:
        payload = await request.json()
    except (ValueError, UnicodeDecodeError):
        return rpc_error(400, -32700, "Parse error: invalid JSON")
    if not isinstance(payload, dict):
        return rpc_error(400, -32600, "Invalid Request: expected one JSON-RPC object")
    error = validate_message(payload)
    if error is not None:
        return error
    return payload


class DocsMCPTransport:
    """Keep Dash's dispatch while rejecting invalid envelopes and expired sessions."""

    def __init__(self, path: str):
        self.path = path
        self.session_id: str | None = None

    async def __call__(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        if request.url.path != self.path:
            return await call_next(request)

        payload: dict[str, Any] = {}
        if request.method == "POST":
            parsed = await read_message(request)
            if isinstance(parsed, JSONResponse):
                return parsed
            payload = parsed
        request_id = payload.get("id")

        # Learn the session from Dash's own headers, not a duplicated session/hash algorithm.
        client_session = request.headers.get("mcp-session-id")
        if (
            payload.get("method") != "initialize"
            and client_session
            and self.session_id is not None
            and client_session != self.session_id
        ):
            return self.expired_session(request_id)

        if request.method == "POST" and ("method" not in payload or "id" not in payload):
            # This read-only server has no pending client responses or notification work.
            return Response(status_code=202)

        response = await call_next(request)
        return await self.normalize_response(request, payload, response)

    async def normalize_response(self, request: Request, payload: dict[str, Any], response: Response) -> Response:
        request_id = payload.get("id")
        client_session = request.headers.get("mcp-session-id")
        server_session = response.headers.get("mcp-session-id")
        if server_session:
            self.session_id = server_session
        if client_session and server_session and client_session != server_session and payload.get("method") != "initialize":
            return self.expired_session(request_id)
        if (
            request.method != "POST"
            or response.status_code != 200
            or not response.headers.get("content-type", "").startswith("application/json")
            or not client_session
            or payload.get("method") == "initialize"
        ):
            return response

        # Dash emits a JSON array on recovery. Never forward it to single-message MCP clients.
        iterator = getattr(response, "body_iterator", None)
        if iterator is None:
            body = bytes(response.body)
        else:
            body = b"".join([chunk.encode() if isinstance(chunk, str) else chunk async for chunk in iterator])
        try:
            result = json.loads(body)
        except ValueError:
            return rpc_error(502, -32603, "Invalid JSON response from MCP server", request_id)
        if isinstance(result, list):
            return self.expired_session(request_id)
        if not isinstance(result, dict) or result.get("jsonrpc") != "2.0":
            return rpc_error(502, -32603, "Invalid JSON-RPC response from MCP server", request_id)
        forwarded = Response(content=body, status_code=response.status_code, background=response.background)
        forwarded.raw_headers = response.raw_headers
        return forwarded

    @staticmethod
    def expired_session(request_id: str | int | None) -> JSONResponse:
        return rpc_error(404, -32000, "MCP session expired; initialize a new session", request_id)
