from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SearchModes:
    keyword: bool = True
    vector: bool = True
    llm: bool = True
    # Restate a follow-up as a standalone question before the search runs.
    rewrite: bool = True
    # Reorder the hybrid search results with $rerank (settings.rerank_enabled).
    rerank: bool = False

    @property
    def reranks(self) -> bool:
        # Only hybrid search has a rerank stage.
        return self.rerank and self.keyword and self.vector

    @property
    def rewrites_followups(self) -> bool:
        # The rewrite is a model call, so "LLM answer" off turns it off too.
        return self.llm and self.rewrite

    def validate_retrieval(self) -> None:
        if self.keyword or self.vector:
            return
        msg = "At least one of keyword or vector must be enabled"
        raise ValueError(msg)


DEFAULT = SearchModes()
