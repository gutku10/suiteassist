"""Live-stack fixtures for Phase 9 integration tests."""

from __future__ import annotations

import os

import httpx
import pytest

GATEWAY_URL = os.getenv("GATEWAY_URL", "http://localhost:8000").rstrip("/")


def gateway_healthy() -> bool:
    try:
        response = httpx.get(f"{GATEWAY_URL}/health", timeout=3.0)
        return response.status_code == 200
    except httpx.HTTPError:
        return False


@pytest.fixture(scope="session")
def gateway_url() -> str:
    if not gateway_healthy():
        pytest.skip(f"Gateway not healthy at {GATEWAY_URL}")
    return GATEWAY_URL


@pytest.fixture
def client(gateway_url: str) -> httpx.Client:
    with httpx.Client(base_url=gateway_url, timeout=30.0) as http_client:
        yield http_client
