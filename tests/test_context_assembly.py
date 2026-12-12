"""Tests for context assembly."""

from unittest.mock import MagicMock

from legal_rag.infrastructure.context_assembly import assemble_context


def test_assemble_context_basic() -> None:
    """Test basic context assembly."""
    # Mock retriever
    retriever = MagicMock()
    retriever.retrieve.return_value = [
        (
            {
                "uri": "http://example.org/Entity1",
                "label": "Entity 1",
                "definition": "Test entity",
                "entity_type": ["class"],
            },
            0.9,
            0.8,
        ),
    ]

    # Mock expander
    expander = MagicMock()
    expander.expand.return_value = [
        {
            "uri": "http://example.org/Entity2",
            "label": "Entity 2",
            "definition": "Related entity",
            "entity_type": ["class"],
            "origin": "graph_expansion",
            "hops": 1,
            "predicate": "http://example.org/relatesTo",
            "kind": "some",
        },
    ]

    context = assemble_context(
        query="test query",
        retriever=retriever,
        expander=expander,
        query_dense=[0.1] * 768,
        query_sparse={0: 0.5},
        top_k=10,
        max_hops=2,
        source_version="v1.0",
    )

    assert context["query"] == "test query"
    assert len(context["entities"]) == 2
    assert context["entities"][0]["uri"] == "http://example.org/Entity1"
    assert context["entities"][0]["origin"] == "hybrid"
    assert context["entities"][0]["source_version"] == "v1.0"
    assert context["entities"][1]["uri"] == "http://example.org/Entity2"
    assert context["entities"][1]["origin"] == "graph_expansion"
    assert context["entities"][1]["hops"] == 1
    assert len(context["relations"]) == 1
    assert context["relations"][0]["predicate"] == "http://example.org/relatesTo"


def test_assemble_context_empty_retrieval() -> None:
    """Test context assembly with empty retrieval results."""
    retriever = MagicMock()
    retriever.retrieve.return_value = []

    expander = MagicMock()
    expander.expand.return_value = []

    context = assemble_context(
        query="test query",
        retriever=retriever,
        expander=expander,
        query_dense=[0.1] * 768,
        query_sparse={0: 0.5},
    )

    assert context["query"] == "test query"
    assert len(context["entities"]) == 0
    assert len(context["relations"]) == 0


def test_assemble_context_no_expansion() -> None:
    """Test context assembly with retrieval but no expansion."""
    retriever = MagicMock()
    retriever.retrieve.return_value = [
        (
            {
                "uri": "http://example.org/Entity1",
                "label": "Entity 1",
                "definition": "",
                "entity_type": ["class"],
            },
            0.9,
            0.8,
        ),
    ]

    expander = MagicMock()
    expander.expand.return_value = []

    context = assemble_context(
        query="test query",
        retriever=retriever,
        expander=expander,
        query_dense=[0.1] * 768,
        query_sparse={0: 0.5},
    )

    assert len(context["entities"]) == 1
    assert context["entities"][0]["origin"] == "hybrid"
    assert len(context["relations"]) == 0


def test_assemble_context_score_calculation() -> None:
    """Test that entity scores are calculated correctly."""
    retriever = MagicMock()
    retriever.retrieve.return_value = [
        (
            {
                "uri": "http://example.org/Entity1",
                "label": "Entity 1",
                "definition": "",
                "entity_type": ["class"],
            },
            0.8,  # dense score
            0.6,  # sparse score
        ),
    ]

    expander = MagicMock()
    expander.expand.return_value = []

    context = assemble_context(
        query="test query",
        retriever=retriever,
        expander=expander,
        query_dense=[0.1] * 768,
        query_sparse={0: 0.5},
    )

    # Score should be average of dense and sparse
    assert context["entities"][0]["score"] == 0.7


def test_assemble_context_source_version() -> None:
    """Test that source_version is set correctly."""
    retriever = MagicMock()
    retriever.retrieve.return_value = [
        (
            {
                "uri": "http://example.org/Entity1",
                "label": "Entity 1",
                "definition": "",
                "entity_type": ["class"],
            },
            0.9,
            0.8,
        ),
    ]

    expander = MagicMock()
    expander.expand.return_value = []

    context = assemble_context(
        query="test query",
        retriever=retriever,
        expander=expander,
        query_dense=[0.1] * 768,
        query_sparse={0: 0.5},
        source_version="v2.0",
    )

    assert context["entities"][0]["source_version"] == "v2.0"
