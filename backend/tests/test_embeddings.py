import pytest

from app.infrastructure.ai.embeddings.embedding_service import (
    HashEmbeddingProvider,
    OpenAIEmbeddingProvider,
    build_embedding_service,
)


def test_hash_provider_is_the_default_and_needs_no_key():
    service = build_embedding_service("hash")
    assert isinstance(service.provider, HashEmbeddingProvider)
    assert len(service.embed("photosynthesis in plants")) == 1536


def test_openai_provider_requires_api_key():
    with pytest.raises(RuntimeError, match="OPENAI_API_KEY"):
        build_embedding_service("openai", api_key="")


def test_openai_provider_is_selected_when_key_is_set():
    service = build_embedding_service(
        "OpenAI", api_key="sk-test", model="text-embedding-3-small"
    )
    assert isinstance(service.provider, OpenAIEmbeddingProvider)
    assert service.provider.model == "text-embedding-3-small"


def test_unknown_provider_is_rejected():
    with pytest.raises(ValueError, match="AI_EMBEDDING_PROVIDER"):
        build_embedding_service("word2vec")
