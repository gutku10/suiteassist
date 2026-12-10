"""Embedding helper validation tests."""

import pytest

from app.config import Settings
from app.services.embeddings import EmbeddingError, embed_text


def test_embed_text_requires_provider():
    settings = Settings(openai_api_key="", openai_base_url="")
    with pytest.raises(EmbeddingError):
        embed_text("hello", settings=settings)
