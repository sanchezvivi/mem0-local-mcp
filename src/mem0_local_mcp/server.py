"""FastMCP stdio server exposing a local mem0 store as MCP tools.

Tools: add_memory, search_memories, list_memories, delete_memory. Reads and
verbatim writes (infer=False) are fully local; the LLM is called only for
add_memory(infer=True). Run: ``mem0-local-mcp`` (stdio transport).
"""
import os
from typing import Optional

from mcp.server.fastmcp import FastMCP

from mem0_local_mcp.client import get_client

mcp = FastMCP("mem0")
_DEFAULT_USER = os.environ.get("MEM0_USER_ID", "default_user")
_client = None


def _c():
    global _client
    if _client is None:
        _client = get_client()
    return _client


def _filters(user_id, agent_id, run_id):
    return {k: v for k, v in (("user_id", user_id), ("agent_id", agent_id), ("run_id", run_id)) if v}


@mcp.tool()
def add_memory(
    content: str,
    user_id: str = _DEFAULT_USER,
    agent_id: Optional[str] = None,
    run_id: Optional[str] = None,
    infer: bool = False,
) -> dict:
    """Store a memory scoped by user_id/agent_id/run_id.

    infer=False (default) stores the text verbatim — fully local, no LLM call.
    infer=True extracts/dedupes facts via the configured LLM (needs a provider key).
    """
    return _c().add(
        [{"role": "user", "content": content}],
        user_id=user_id, agent_id=agent_id, run_id=run_id, infer=infer,
    )


@mcp.tool()
def search_memories(
    query: str,
    user_id: str = _DEFAULT_USER,
    agent_id: Optional[str] = None,
    run_id: Optional[str] = None,
    top_k: int = 5,
) -> list:
    """Semantic search over memories within a scope. Returns [{memory, score, ...}]."""
    res = _c().search(query, filters=_filters(user_id, agent_id, run_id), top_k=top_k)
    return res.get("results", [])


@mcp.tool()
def list_memories(
    user_id: str = _DEFAULT_USER,
    agent_id: Optional[str] = None,
    run_id: Optional[str] = None,
) -> list:
    """List every memory in a scope (no semantic ranking)."""
    res = _c().get_all(filters=_filters(user_id, agent_id, run_id))
    return res.get("results", [])


@mcp.tool()
def delete_memory(memory_id: str) -> dict:
    """Delete a single memory by its id."""
    _c().delete(memory_id)
    return {"deleted": memory_id}


def main():
    mcp.run()


if __name__ == "__main__":
    main()
