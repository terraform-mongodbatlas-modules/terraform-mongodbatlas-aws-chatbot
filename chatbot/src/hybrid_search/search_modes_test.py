from __future__ import annotations

import pytest

from hybrid_search.search_modes import DEFAULT, SearchModes


def test_search_modes_defaults():
    assert DEFAULT == SearchModes()
    assert DEFAULT.keyword and DEFAULT.vector and DEFAULT.llm


def test_search_modes_rejects_all_retrieval_off():
    with pytest.raises(ValueError, match="keyword or vector"):
        SearchModes(keyword=False, vector=False).validate_retrieval()


def test_search_modes_no_follow_up_rewrite_without_the_llm():
    # The rewrite is a model call, so turning the LLM off turns it off too.
    assert not SearchModes(llm=False, rewrite=True).rewrites_followups
    assert not SearchModes(llm=True, rewrite=False).rewrites_followups


def test_search_modes_rerank_only_with_hybrid_search():
    assert SearchModes(rerank=True).reranks
    assert not SearchModes(rerank=True, vector=False).reranks
    assert not SearchModes(rerank=True, keyword=False).reranks
    assert not SearchModes().reranks
