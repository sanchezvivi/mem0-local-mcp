"""mem0 client factory for a fully local, self-hosted store.

Embeddings run locally via fastembed (no API key). Vectors persist in a local
Qdrant server. The extraction LLM is switchable between Anthropic and Gemini and
is only used for ``add(infer=True)``; reads and verbatim writes need no key, so a
missing key falls back to a placeholder rather than failing construction.

All knobs are environment variables (with sensible defaults):

| Variable               | Default                   |
|------------------------|---------------------------|
| MEM0_LLM_PROVIDER      | anthropic                 |
| MEM0_ANTHROPIC_MODEL   | claude-haiku-4-5          |
| MEM0_GEMINI_MODEL      | gemini-2.5-flash          |
| MEM0_EMBED_MODEL       | BAAI/bge-small-en-v1.5    |
| MEM0_EMBED_DIMS        | 384                       |
| MEM0_QDRANT_HOST       | localhost                 |
| MEM0_QDRANT_PORT       | 6333                      |
| MEM0_COLLECTION        | mem0                      |
| ANTHROPIC_API_KEY      | (only for infer=True)     |
| GOOGLE_API_KEY         | (only for infer=True)     |
"""
import os

from mem0 import Memory


def _embed_dims():
    return int(os.environ.get("MEM0_EMBED_DIMS", "384"))


def _embedder():
    return {
        "provider": "fastembed",
        "config": {
            "model": os.environ.get("MEM0_EMBED_MODEL", "BAAI/bge-small-en-v1.5"),
            "embedding_dims": _embed_dims(),
        },
    }


def _vector_store():
    return {
        "provider": "qdrant",
        "config": {
            "host": os.environ.get("MEM0_QDRANT_HOST", "localhost"),
            "port": int(os.environ.get("MEM0_QDRANT_PORT", "6333")),
            "collection_name": os.environ.get("MEM0_COLLECTION", "mem0"),
            "embedding_model_dims": _embed_dims(),
        },
    }


def _anthropic_llm():
    return {
        "provider": "anthropic",
        "config": {
            "model": os.environ.get("MEM0_ANTHROPIC_MODEL", "claude-haiku-4-5"),
            "temperature": 0,
            "max_tokens": 2000,
            "api_key": os.environ.get("ANTHROPIC_API_KEY", "missing-anthropic-key"),
        },
    }


def _gemini_llm():
    return {
        "provider": "gemini",
        "config": {
            "model": os.environ.get("MEM0_GEMINI_MODEL", "gemini-2.5-flash"),
            "temperature": 0,
            "max_tokens": 2000,
            "api_key": os.environ.get("GOOGLE_API_KEY", "missing-google-key"),
        },
    }


_LLMS = {"anthropic": _anthropic_llm, "gemini": _gemini_llm}


def get_client(provider=None):
    """Build a mem0 ``Memory`` configured for the local stack."""
    provider = provider or os.environ.get("MEM0_LLM_PROVIDER", "anthropic")
    if provider not in _LLMS:
        raise ValueError(f"MEM0_LLM_PROVIDER must be one of {sorted(_LLMS)}, got {provider!r}")
    return Memory.from_config(
        {
            "llm": _LLMS[provider](),
            "embedder": _embedder(),
            "vector_store": _vector_store(),
        }
    )
