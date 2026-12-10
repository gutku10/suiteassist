"""OpenAI-compatible embedding generation via HTTPX."""

from __future__ import annotations

import httpx

from app.config import Settings, get_settings


class EmbeddingError(RuntimeError):
    """Raised when embedding generation fails."""


def embed_text(text: str, settings: Settings | None = None) -> list[float]:
    """Create an embedding vector for a single text string."""
    settings = settings or get_settings()
    if not settings.openai_api_key and not settings.openai_base_url:
        raise EmbeddingError(
            "OPENAI_API_KEY (or OPENAI_BASE_URL) is required to generate memory embeddings"
        )
    cleaned = text.strip()
    if not cleaned:
        raise EmbeddingError("Cannot embed empty text")

    base = (settings.openai_base_url or "https://api.openai.com/v1").rstrip("/")
    headers = {"Authorization": f"Bearer {settings.openai_api_key or 'ollama'}"}
    payload = {"model": settings.embedding_model, "input": cleaned}

    try:
        with httpx.Client(timeout=settings.openai_timeout_seconds) as client:
            response = client.post(f"{base}/embeddings", headers=headers, json=payload)
    except Exception as exc:  # noqa: BLE001
        raise EmbeddingError(f"Embedding provider error: {exc}") from exc

    if response.status_code >= 400:
        raise EmbeddingError(
            f"Embedding provider error: HTTP {response.status_code} {response.text[:300]}"
        )

    data = response.json()
    try:
        vector = list(data["data"][0]["embedding"])
    except (KeyError, IndexError, TypeError) as exc:
        raise EmbeddingError("Unexpected embedding response shape") from exc

    if len(vector) != settings.embedding_dimensions:
        raise EmbeddingError(
            f"Unexpected embedding size {len(vector)}; expected {settings.embedding_dimensions}"
        )
    return vector
