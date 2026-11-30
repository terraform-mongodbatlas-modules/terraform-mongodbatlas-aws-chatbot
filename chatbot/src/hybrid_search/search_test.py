from __future__ import annotations

import importlib
from unittest.mock import MagicMock, patch

import pytest
from pydantic import SecretStr

from hybrid_search.search import (
    build_rank_fusion_pipeline,
    build_text_search_pipeline,
    build_vector_search_pipeline,
)
from hybrid_search.search_modes import SearchModes
from hybrid_search.settings import HybridSearchSettings

# The package re-exports the search function under the same name, so
# "import hybrid_search.search as ..." would bind the function, not the module.
search_module = importlib.import_module("hybrid_search.search")


def test_rank_fusion_pipeline_shape():
    settings = HybridSearchSettings(
        mongodb_uri=SecretStr("mongodb://localhost"),
        top_k=20,
        vector_weight=0.6,
        text_weight=0.4,
    )
    pipeline = build_rank_fusion_pipeline("risk", settings=settings)
    fusion = pipeline[0]["$rankFusion"]
    assert fusion["combination"]["weights"] == {"vector": 0.6, "text": 0.4}
    assert fusion["input"]["pipelines"]["vector"][-1] == {"$limit": 40}
    assert fusion["input"]["pipelines"]["text"][-1] == {"$limit": 40}
    assert fusion["input"]["pipelines"]["vector"][0]["$vectorSearch"]["query"] == {"text": "risk"}
    assert "queryVector" not in str(fusion["input"]["pipelines"]["vector"])
    assert pipeline[1] == {"$addFields": {"hybrid_score": {"$meta": "score"}}}
    assert pipeline[2] == {"$limit": 20}
    assert pipeline[3] == {"$project": {"vector": 0}}


def test_text_search_pipeline_shape():
    settings = HybridSearchSettings(
        mongodb_uri=SecretStr("mongodb://localhost"),
        top_k=5,
    )
    pipeline = build_text_search_pipeline("risk", settings=settings)
    assert pipeline[0]["$search"]["index"] == "text_idx"
    assert pipeline[1] == {"$limit": 5}
    assert pipeline[2] == {"$addFields": {"hybrid_score": {"$meta": "searchScore"}}}


def test_vector_search_pipeline_shape():
    settings = HybridSearchSettings(
        mongodb_uri=SecretStr("mongodb://localhost"),
        top_k=5,
    )
    pipeline = build_vector_search_pipeline("risk", settings=settings)
    vector_stage = pipeline[0]["$vectorSearch"]
    assert vector_stage["index"] == "autoembed_idx"
    assert vector_stage["path"] == "content"
    assert vector_stage["query"] == {"text": "risk"}
    assert "queryVector" not in vector_stage
    assert pipeline[1] == {"$limit": 5}
    assert pipeline[2] == {"$addFields": {"hybrid_score": {"$meta": "vectorSearchScore"}}}
    assert pipeline[3] == {"$project": {"vector": 0}}


def test_rank_fusion_pipeline_reranks_everything_the_fusion_returned():
    settings = HybridSearchSettings(mongodb_uri=SecretStr("mongodb://localhost"), top_k=20)
    plain = build_rank_fusion_pipeline("risk", settings=settings)
    pipeline = build_rank_fusion_pipeline("risk", settings=settings, rerank=True)

    # $rerank cannot sit inside a fusion input pipeline, so it follows the fusion.
    # 40 from each half: 80 candidates in all.
    assert pipeline[1:3] == [
        {"$match": {"content": {"$type": "string"}}},
        {
            "$rerank": {
                "model": "rerank-2.5",
                "query": {"text": "risk"},
                "path": "content",
                "numDocsToRerank": 80,
            }
        },
    ]
    # The search and the cut to top_k are the same with and without it.
    assert [pipeline[0], *pipeline[3:]] == plain


@pytest.mark.parametrize(
    ("modes", "reranked"),
    [
        (SearchModes(rerank=True), True),
        (SearchModes(), False),
        (SearchModes(vector=False, rerank=True), False),
        (SearchModes(keyword=False, rerank=True), False),
    ],
    ids=["hybrid", "switch off", "keyword only", "vector only"],
)
@pytest.mark.asyncio
async def test_search_with_modes_reranks_hybrid_search_only(modes, reranked):
    ran: list[list[dict]] = []

    async def fake_run(collection, pipeline):
        ran.append(pipeline)
        return [{"file_path": "a.md", "content": "c", "hybrid_score": 0.9}]

    with patch.object(search_module, "_run_search_pipeline", fake_run):
        result = await search_module.search_with_modes(
            "risk",
            modes=modes,
            collection=MagicMock(),
            settings=HybridSearchSettings(mongodb_uri=SecretStr("mongodb://localhost")),
        )

    assert result.references[0]["score"] == 0.9
    assert any("$rerank" in stage for stage in ran[0]) is reranked
