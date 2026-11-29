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


def test_modes_from_settings_reads_the_rewrite_switch():
    assert modes_from_settings({"rewrite": False}) == SearchModes(rewrite=False)


def test_confirmation_message_names_follow_up_rewriting_only_when_it_runs():
    assert confirmation_message(SearchModes()) == (
        "Search modes: keyword, vector, LLM, follow-up rewriting."
    )
    assert confirmation_message(SearchModes(rewrite=False)) == "Search modes: keyword, vector, LLM."
    # Switch on, LLM off: no model call is made, so it is not listed.
    assert confirmation_message(SearchModes(llm=False)) == "Search modes: keyword, vector."


def test_chat_settings_have_a_rewrite_switch():
    switches = build_chat_settings(SearchModes()).inputs
    assert [switch.id for switch in switches] == ["keyword", "vector", "llm", "rewrite"]
