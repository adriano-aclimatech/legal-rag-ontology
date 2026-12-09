import os

import pytest


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    """Skip integration tests unless LEGAL_RAG_INTEGRATION=1 (Neo4j and Qdrant are running)."""
    if os.environ.get("LEGAL_RAG_INTEGRATION") == "1":
        return
    skip = pytest.mark.skip(reason="set LEGAL_RAG_INTEGRATION=1 with Neo4j and Qdrant running")
    for item in items:
        if "integration" in item.keywords:
            item.add_marker(skip)
