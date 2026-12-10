"""Gateway routes that proxy Google OAuth and API calls to Google Service."""

import httpx
from fastapi import APIRouter, Header, HTTPException, Request, Response, status

from app.config import get_settings

router = APIRouter(prefix="/api/v1/google", tags=["google"])


def _require_user_id(x_user_id: str | None) -> str:
    if not x_user_id or not x_user_id.strip():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing X-User-Id header",
        )
    return x_user_id.strip()


async def _proxy(
    method: str,
    path: str,
    *,
    request: Request,
    user_id: str | None = None,
    forward_query: bool = True,
) -> Response:
    settings = get_settings()
    url = f"{settings.google_service_url.rstrip('/')}{path}"
    if forward_query and request.url.query:
        url = f"{url}?{request.url.query}"

    headers: dict[str, str] = {}
    if user_id:
        headers["X-User-Id"] = user_id
    content_type = request.headers.get("content-type")
    if content_type:
        headers["content-type"] = content_type

    body = await request.body()
    timeout = httpx.Timeout(30.0)

    async with httpx.AsyncClient(timeout=timeout, follow_redirects=False) as client:
        try:
            upstream = await client.request(method, url, content=body, headers=headers)
        except httpx.HTTPError as exc:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Google Service unreachable: {exc.__class__.__name__}",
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


@router.get("/oauth/authorize")
async def oauth_authorize(
    request: Request,
    x_user_id: str | None = Header(default=None, alias="X-User-Id"),
) -> Response:
    user_id = _require_user_id(x_user_id)
    return await _proxy("GET", "/api/v1/oauth/authorize", request=request, user_id=user_id)


@router.get("/oauth/callback")
async def oauth_callback(request: Request) -> Response:
    """Public callback used by Google's redirect — no user header required."""
    return await _proxy("GET", "/api/v1/oauth/callback", request=request)


@router.get("/status")
async def google_status(
    request: Request,
    x_user_id: str | None = Header(default=None, alias="X-User-Id"),
) -> Response:
    user_id = _require_user_id(x_user_id)
    return await _proxy("GET", "/api/v1/oauth/status", request=request, user_id=user_id)


@router.delete("/disconnect")
async def google_disconnect(
    request: Request,
    x_user_id: str | None = Header(default=None, alias="X-User-Id"),
) -> Response:
    user_id = _require_user_id(x_user_id)
    return await _proxy("DELETE", "/api/v1/oauth/disconnect", request=request, user_id=user_id)


@router.api_route("/gmail/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
async def proxy_gmail(
    path: str,
    request: Request,
    x_user_id: str | None = Header(default=None, alias="X-User-Id"),
) -> Response:
    user_id = _require_user_id(x_user_id)
    return await _proxy("GET" if request.method == "GET" else request.method, f"/api/v1/gmail/{path}", request=request, user_id=user_id)


@router.api_route("/calendar/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
async def proxy_calendar(
    path: str,
    request: Request,
    x_user_id: str | None = Header(default=None, alias="X-User-Id"),
) -> Response:
    user_id = _require_user_id(x_user_id)
    return await _proxy(
        request.method,
        f"/api/v1/calendar/{path}",
        request=request,
        user_id=user_id,
    )
