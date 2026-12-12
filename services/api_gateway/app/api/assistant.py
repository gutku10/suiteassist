"""Gateway routes that proxy Assistant Service chat/conversation/approval APIs."""

import httpx
from fastapi import APIRouter, Header, HTTPException, Request, Response, status

from app.config import get_settings

router = APIRouter(prefix="/api/v1", tags=["assistant"])


def _require_user_id(x_user_id: str | None) -> str:
    if not x_user_id or not x_user_id.strip():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing X-User-Id header",
        )
    return x_user_id.strip()


async def _proxy(method: str, path: str, request: Request, user_id: str) -> Response:
    settings = get_settings()
    url = f"{settings.assistant_service_url.rstrip('/')}{path}"
    if request.url.query:
        url = f"{url}?{request.url.query}"

    headers = {"X-User-Id": user_id}
    content_type = request.headers.get("content-type")
    if content_type:
        headers["content-type"] = content_type

    body = await request.body()
    timeout = httpx.Timeout(90.0)
    async with httpx.AsyncClient(timeout=timeout, follow_redirects=False) as client:
        try:
            upstream = await client.request(method, url, content=body, headers=headers)
        except httpx.HTTPError as exc:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Assistant Service unreachable: {exc.__class__.__name__}",
            ) from exc

    excluded = {"content-encoding", "content-length", "transfer-encoding", "connection"}
    response_headers = {
        key: value
        for key, value in upstream.headers.items()
        if key.lower() not in excluded
    }
    return Response(
        content=upstream.content,
        status_code=upstream.status_code,
        headers=response_headers,
        media_type=upstream.headers.get("content-type"),
    )


@router.api_route("/chat", methods=["POST"])
@router.api_route("/chat/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
async def proxy_chat(
    request: Request,
    path: str = "",
    x_user_id: str | None = Header(default=None, alias="X-User-Id"),
) -> Response:
    user_id = _require_user_id(x_user_id)
    suffix = f"/{path}" if path else ""
    return await _proxy(request.method, f"/api/v1/chat{suffix}", request, user_id)


@router.api_route("/conversations", methods=["GET", "POST"])
@router.api_route("/conversations/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
async def proxy_conversations(
    request: Request,
    path: str = "",
    x_user_id: str | None = Header(default=None, alias="X-User-Id"),
) -> Response:
    user_id = _require_user_id(x_user_id)
    suffix = f"/{path}" if path else ""
    return await _proxy(request.method, f"/api/v1/conversations{suffix}", request, user_id)


@router.api_route("/approvals", methods=["GET", "POST"])
@router.api_route("/approvals/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
async def proxy_approvals(
    request: Request,
    path: str = "",
    x_user_id: str | None = Header(default=None, alias="X-User-Id"),
) -> Response:
    user_id = _require_user_id(x_user_id)
    suffix = f"/{path}" if path else ""
    return await _proxy(request.method, f"/api/v1/approvals{suffix}", request, user_id)


@router.api_route("/workspaces", methods=["GET", "POST"])
@router.api_route("/workspaces/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
async def proxy_workspaces(
    request: Request,
    path: str = "",
    x_user_id: str | None = Header(default=None, alias="X-User-Id"),
) -> Response:
    user_id = _require_user_id(x_user_id)
    suffix = f"/{path}" if path else ""
    return await _proxy(request.method, f"/api/v1/workspaces{suffix}", request, user_id)


@router.api_route("/memories", methods=["GET", "POST"])
@router.api_route("/memories/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
async def proxy_memories(
    request: Request,
    path: str = "",
    x_user_id: str | None = Header(default=None, alias="X-User-Id"),
) -> Response:
    """Proxy memory APIs through the gateway to Memory Service."""
    user_id = _require_user_id(x_user_id)
    settings = get_settings()
    suffix = f"/{path}" if path else ""
    url = f"{settings.memory_service_url.rstrip('/')}/api/v1/memories{suffix}"
    if request.url.query:
        url = f"{url}?{request.url.query}"

    headers = {"X-User-Id": user_id}
    content_type = request.headers.get("content-type")
    if content_type:
        headers["content-type"] = content_type
    body = await request.body()
    timeout = httpx.Timeout(30.0)
    async with httpx.AsyncClient(timeout=timeout) as client:
        try:
            upstream = await client.request(request.method, url, content=body, headers=headers)
        except httpx.HTTPError as exc:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Memory Service unreachable: {exc.__class__.__name__}",
            ) from exc

    excluded = {"content-encoding", "content-length", "transfer-encoding", "connection"}
    response_headers = {
        key: value
        for key, value in upstream.headers.items()
        if key.lower() not in excluded
    }
    return Response(
        content=upstream.content,
        status_code=upstream.status_code,
        headers=response_headers,
        media_type=upstream.headers.get("content-type"),
    )
