from __future__ import annotations

from collections.abc import Sequence

from hybrid_search import llm as llm_module
from hybrid_search.generate import Turn, format_conversation
from hybrid_search.settings import HybridSearchSettings

# A longer reply is the model answering or explaining instead of rewriting.
MAX_SEARCH_TEXT_CHARS = 400


async def rewrite_followup(
    query: str, history: Sequence[Turn], *, settings: HybridSearchSettings
) -> str:
    """Return the text to search for: the follow-up restated to stand on its own.

    The message comes back as typed when the model's reply is not usable as a search.
    """
    reply = await llm_module.run_prompt(
        _build_prompt(query, history),
        settings=settings,
        system_prompt=settings.rewrite_system_prompt,
    )
    return _usable_search_text(reply) or query


def _build_prompt(query: str, turns: Sequence[Turn]) -> str:
    return (
        f"Conversation so far:\n{format_conversation(turns)}\n\n"
        f"Latest message: {query}\n\n"
        "Standalone question:"
    )


def _usable_search_text(reply: str) -> str | None:
    # One line, without the quotes a model tends to put around its reply.
    text = " ".join(reply.split()).strip("\"'“”‘’ ")
    if not text or len(text) > MAX_SEARCH_TEXT_CHARS:
        return None
    return text
