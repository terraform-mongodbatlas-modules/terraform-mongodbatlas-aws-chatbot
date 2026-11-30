from __future__ import annotations

import pytest

from hybrid_search.search_modes import SearchModes
from hybrid_search.ui.search_settings import (
    build_chat_settings,
    confirmation_message,
    modes_from_settings,
)


def test_modes_from_settings_round_trip():
    modes = SearchModes(keyword=True, vector=False, llm=False)
    assert modes_from_settings({"keyword": True, "vector": False, "llm": False}) == modes


def test_modes_from_settings_defaults():
    assert modes_from_settings({}) == SearchModes()


def test_modes_from_settings_rejects_both_retrieval_off():
    with pytest.raises(ValueError, match="keyword or vector"):
        modes_from_settings({"keyword": False, "vector": False, "llm": True})


def test_modes_from_settings_reads_the_rewrite_and_rerank_switches():
    assert modes_from_settings({"rewrite": False, "rerank": True}) == SearchModes(
        rewrite=False, rerank=True
    )
    # No rerank switch was sent: the deployment has no rerank.
    assert modes_from_settings({}) == SearchModes()


def test_confirmation_message_names_follow_up_rewriting_only_when_it_runs():
    assert confirmation_message(SearchModes()) == (
        "Search modes: keyword, vector, LLM, follow-up rewriting."
    )
    assert confirmation_message(SearchModes(rewrite=False)) == "Search modes: keyword, vector, LLM."
    # Switch on, LLM off: no model call is made, so it is not listed.
    assert confirmation_message(SearchModes(llm=False)) == "Search modes: keyword, vector."


def test_confirmation_message_names_rerank_only_when_it_runs():
    assert confirmation_message(SearchModes(rerank=True)).endswith("follow-up rewriting, rerank.")
    # Switch on, vector off: keyword search alone is not reranked.
    assert "rerank" not in confirmation_message(SearchModes(rerank=True, vector=False))


def test_chat_settings_show_the_rerank_switch_only_where_it_is_available():
    switches = build_chat_settings(SearchModes()).inputs
    assert [switch.id for switch in switches] == ["keyword", "vector", "llm", "rewrite"]

    switches = build_chat_settings(SearchModes(rerank=True), rerank_available=True).inputs
    assert [switch.id for switch in switches] == ["keyword", "vector", "llm", "rewrite", "rerank"]
    assert switches[-1].initial is True
