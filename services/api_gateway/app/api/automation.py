"""Gateway proxy for Automation Service briefing APIs."""

import httpx
from fastapi import APIRouter, Header, HTTPException, Request, Response, status

from app.config import get_settings

router = APIRouter(prefix="/api/v1", tags=["automation"])


def _require_user_id(x_user_id: str | None) -> str:
    if not x_user_id or not x_user_id.strip():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing X-User-Id header",
        )
    return x_user_id.strip()


async def _proxy(method: str, path: str, request: Request, user_id: str) -> Response:
    settings = get_settings()
    url = f"{settings.automation_service_url.rstrip('/')}{path}"
    if request.url.query:
        url = f"{url}?{request.url.query}"
    headers = {"X-User-Id": user_id}
    content_type = request.headers.get("content-type")
    if content_type:
        headers["content-type"] = content_type
    body = await request.body()
    timeout = httpx.Timeout(90.0)
    async with httpx.AsyncClient(timeout=timeout) as client:
        try:
            upstream = await client.request(method, url, content=body, headers=headers)
        except httpx.HTTPError as exc:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Automation Service unreachable: {exc.__class__.__name__}",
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


@router.api_route("/briefings", methods=["GET", "POST"])
@router.api_route("/briefings/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
async def proxy_briefings(
    request: Request,
    path: str = "",
    x_user_id: str | None = Header(default=None, alias="X-User-Id"),
) -> Response:
    user_id = _require_user_id(x_user_id)
    suffix = f"/{path}" if path else ""
    return await _proxy(request.method, f"/api/v1/briefings{suffix}", request, user_id)


@router.api_route("/briefing-settings", methods=["GET", "PUT"])
async def proxy_briefing_settings(
    request: Request,
    x_user_id: str | None = Header(default=None, alias="X-User-Id"),
) -> Response:
    user_id = _require_user_id(x_user_id)
    return await _proxy(request.method, "/api/v1/briefing-settings", request, user_id)


@router.api_route("/job-executions", methods=["GET"])
async def proxy_job_executions(
    request: Request,
    x_user_id: str | None = Header(default=None, alias="X-User-Id"),
) -> Response:
    user_id = _require_user_id(x_user_id)
    return await _proxy(request.method, "/api/v1/job-executions", request, user_id)
