from __future__ import annotations

from collections.abc import Sequence

from hybrid_search import llm as llm_module
from hybrid_search.generate import Turn, format_conversation
from hybrid_search.settings import HybridSearchSettings

# A follow-up such as "and what will it cost?" names nothing to search for, so the
# model first restates it as a standalone question. The call has its own system
# prompt: the RAG prompt tells the model to answer, and here it must not.
REWRITE_SYSTEM_PROMPT = (
    "You prepare questions for a document search engine. You are given a conversation "
    "and the user's latest message. Restate the latest message as one question that "
    "can be understood without the conversation: replace pronouns and references such "
    "as 'it', 'that one' or 'her' with the names, identifiers and dates they refer "
    "to. Keep the user's own wording, and every name, number and identifier they "
    "wrote, exactly. If the latest message can already be understood on its own, or "
    "starts a new topic, return it word for word: add nothing from the conversation "
    "to a message that does not need it. Never answer the question. Reply with the "
    "question only, on one line, without quotes or commentary."
)
# A longer reply is the model answering or explaining instead of rewriting.
MAX_SEARCH_TEXT_CHARS = 400


async def rewrite_followup(
    query: str, history: Sequence[Turn], *, settings: HybridSearchSettings
) -> str:
    """Return the text to search for: the follow-up restated to stand on its own.

    The message comes back as typed when the model's reply is not usable as a search.
    """
    reply = await llm_module.run_prompt(
        _build_prompt(query, history), settings=settings, system_prompt=REWRITE_SYSTEM_PROMPT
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
