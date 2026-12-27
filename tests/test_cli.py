"""Tests for the ingestion CLI."""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from legal_rag.cli import main, run_ingest, run_query


@pytest.fixture
def sample_ontology(tmp_path: Path) -> Path:
    """Create a sample ontology file for testing."""
    ontology = tmp_path / "test.ttl"
    ontology.write_text(
        """@prefix : <http://example.org/onto#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .

<http://example.org/onto> a owl:Ontology .

:Person a owl:Class ;
    rdfs:label "Person" .

:Organization a owl:Class ;
    rdfs:label "Organization" .
""",
        encoding="utf-8",
    )
    return ontology


def test_main_no_command(capsys: pytest.CaptureFixture[str]) -> None:
    """Test that main prints help when no command is given."""
    with patch("sys.argv", ["legal_rag"]):
        result = main()
    assert result == 1
    captured = capsys.readouterr()
    assert "usage:" in captured.out.lower()


def test_main_ingest_command(sample_ontology: Path) -> None:
    """Test that main can parse ingest command."""
    with (
        patch("sys.argv", ["legal_rag", "ingest", "--file", str(sample_ontology), "--dry-run"]),
        patch("legal_rag.cli.validate_ontology") as mock_validate,
        patch("legal_rag.cli.parse_ontology") as mock_parse,
    ):
        mock_validate.return_value = MagicMock(
            is_consistent=True, unsatisfiable_classes=[], class_count=2, error=None
        )
        mock_parse.return_value = ([], [])

        result = main()

    assert result == 0


def test_run_query_basic(capsys: pytest.CaptureFixture[str]) -> None:
    """Test that run_query outputs basic information."""
    with patch("legal_rag.cli.Settings") as mock_settings:
        mock_settings.from_env.return_value = MagicMock(
            neo4j_uri="bolt://localhost:7687",
            neo4j_user="neo4j",
            neo4j_password="test",
            qdrant_url="http://localhost:6333",
        )
        with patch("legal_rag.infrastructure.qdrant_adapter.QdrantAdapter"):
            with patch("legal_rag.infrastructure.neo4j_adapter.Neo4jAdapter"):
                with patch("legal_rag.infrastructure.hybrid_retriever.HybridRetriever"):
                    with patch("legal_rag.infrastructure.graph_expander.Neo4jGraphExpander"):
                        with patch(
                            "legal_rag.infrastructure.context_assembly.assemble_context"
                        ) as mock_assemble:
                            mock_assemble.return_value = {
                                "query": "test query",
                                "entities": [],
                                "relations": [],
                            }
                            result = run_query("test query", output_json=False)

    assert result == 0
    captured = capsys.readouterr()
    assert "Querying: test query" in captured.out
    assert "Query: test query" in captured.out
    assert "Entities: 0" in captured.out
    assert "Relations: 0" in captured.out


def test_run_query_json_output(capsys: pytest.CaptureFixture[str]) -> None:
    """Test that run_query outputs JSON when requested."""
    with patch("legal_rag.cli.Settings") as mock_settings:
        mock_settings.from_env.return_value = MagicMock(
            neo4j_uri="bolt://localhost:7687",
            neo4j_user="neo4j",
            neo4j_password="test",
            qdrant_url="http://localhost:6333",
        )
        with patch("legal_rag.infrastructure.qdrant_adapter.QdrantAdapter"):
            with patch("legal_rag.infrastructure.neo4j_adapter.Neo4jAdapter"):
                with patch("legal_rag.infrastructure.hybrid_retriever.HybridRetriever"):
                    with patch("legal_rag.infrastructure.graph_expander.Neo4jGraphExpander"):
                        with patch(
                            "legal_rag.infrastructure.context_assembly.assemble_context"
                        ) as mock_assemble:
                            mock_assemble.return_value = {
                                "query": "test query",
                                "entities": [],
                                "relations": [],
                            }
                            result = run_query("test query", output_json=True)

    assert result == 0
    captured = capsys.readouterr()
    # Should be valid JSON (no "Querying" prefix)
    import json

    data = json.loads(captured.out)
    assert data["query"] == "test query"
    assert "entities" in data
    assert "relations" in data


def test_main_query_command(capsys: pytest.CaptureFixture[str]) -> None:
    """Test that main can parse query command."""
    with patch("sys.argv", ["legal_rag", "query", "test query"]):
        with patch("legal_rag.cli.Settings") as mock_settings:
            mock_settings.from_env.return_value = MagicMock(
                neo4j_uri="bolt://localhost:7687",
                neo4j_user="neo4j",
                neo4j_password="test",
                qdrant_url="http://localhost:6333",
            )
            with patch("legal_rag.infrastructure.qdrant_adapter.QdrantAdapter"):
                with patch("legal_rag.infrastructure.neo4j_adapter.Neo4jAdapter"):
                    with patch("legal_rag.infrastructure.hybrid_retriever.HybridRetriever"):
                        with patch("legal_rag.infrastructure.graph_expander.Neo4jGraphExpander"):
                            with patch(
                                "legal_rag.infrastructure.context_assembly.assemble_context"
                            ) as mock_assemble:
                                mock_assemble.return_value = {
                                    "query": "test query",
                                    "entities": [],
                                    "relations": [],
                                }
                                result = main()

    assert result == 0
    captured = capsys.readouterr()
    assert "Querying: test query" in captured.out


def test_run_query_with_validate_logic(capsys: pytest.CaptureFixture[str]) -> None:
    """Test that run_query with validate_logic flag shows validation output."""
    with patch("legal_rag.cli.Settings") as mock_settings:
        mock_settings.from_env.return_value = MagicMock(
            neo4j_uri="bolt://localhost:7687",
            neo4j_user="neo4j",
            neo4j_password="test",
            qdrant_url="http://localhost:6333",
        )
        with patch("legal_rag.infrastructure.qdrant_adapter.QdrantAdapter"):
            with patch("legal_rag.infrastructure.neo4j_adapter.Neo4jAdapter"):
                with patch("legal_rag.infrastructure.hybrid_retriever.HybridRetriever"):
                    with patch("legal_rag.infrastructure.graph_expander.Neo4jGraphExpander"):
                        with patch(
                            "legal_rag.infrastructure.context_assembly.assemble_context"
                        ) as mock_assemble:
                            mock_assemble.return_value = {
                                "query": "test query",
                                "entities": [],
                                "relations": [],
                            }
                            result = run_query("test query", output_json=False, validate_logic=True)

    assert result == 0
    captured = capsys.readouterr()
    assert "[Layer 2] Validating with Z3" in captured.out
    assert "Z3 validation: not implemented" in captured.out


def test_run_query_with_validate_logic_json(capsys: pytest.CaptureFixture[str]) -> None:
    """Test that run_query with validate_logic and JSON output includes validation."""
    with patch("legal_rag.cli.Settings") as mock_settings:
        mock_settings.from_env.return_value = MagicMock(
            neo4j_uri="bolt://localhost:7687",
            neo4j_user="neo4j",
            neo4j_password="test",
            qdrant_url="http://localhost:6333",
        )
        with patch("legal_rag.infrastructure.qdrant_adapter.QdrantAdapter"):
            with patch("legal_rag.infrastructure.neo4j_adapter.Neo4jAdapter"):
                with patch("legal_rag.infrastructure.hybrid_retriever.HybridRetriever"):
                    with patch("legal_rag.infrastructure.graph_expander.Neo4jGraphExpander"):
                        with patch(
                            "legal_rag.infrastructure.context_assembly.assemble_context"
                        ) as mock_assemble:
                            mock_assemble.return_value = {
                                "query": "test query",
                                "entities": [],
                                "relations": [],
                            }
                            result = run_query("test query", output_json=True, validate_logic=True)

    assert result == 0
    captured = capsys.readouterr()
    import json

    data = json.loads(captured.out)
    assert "validation" in data
    assert data["validation"]["layer"] == "z3"
    assert data["validation"]["status"] == "not_implemented"


def test_main_query_command_with_validate_logic(capsys: pytest.CaptureFixture[str]) -> None:
    """Test that main can parse query command with --validate-logic flag."""
    with patch("sys.argv", ["legal_rag", "query", "test query", "--validate-logic"]):
        with patch("legal_rag.cli.Settings") as mock_settings:
            mock_settings.from_env.return_value = MagicMock(
                neo4j_uri="bolt://localhost:7687",
                neo4j_user="neo4j",
                neo4j_password="test",
                qdrant_url="http://localhost:6333",
            )
            with patch("legal_rag.infrastructure.qdrant_adapter.QdrantAdapter"):
                with patch("legal_rag.infrastructure.neo4j_adapter.Neo4jAdapter"):
                    with patch("legal_rag.infrastructure.hybrid_retriever.HybridRetriever"):
                        with patch("legal_rag.infrastructure.graph_expander.Neo4jGraphExpander"):
                            with patch(
                                "legal_rag.infrastructure.context_assembly.assemble_context"
                            ) as mock_assemble:
                                mock_assemble.return_value = {
                                    "query": "test query",
                                    "entities": [],
                                    "relations": [],
                                }
                                result = main()

    assert result == 0
    captured = capsys.readouterr()
    assert "[Layer 2] Validating with Z3" in captured.out


def test_run_ingest_dry_run(sample_ontology: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Test that dry run prints counts without writing."""
    with (
        patch("legal_rag.cli.validate_ontology") as mock_validate,
        patch("legal_rag.cli.parse_ontology") as mock_parse,
    ):
        mock_validate.return_value = MagicMock(
            is_consistent=True, unsatisfiable_classes=[], class_count=2, error=None
        )
        mock_parse.return_value = ([], [])

        result = run_ingest(sample_ontology, dry_run=True, force=False)

    assert result == 0
    captured = capsys.readouterr()
    assert "DRY RUN" in captured.out


def test_run_ingest_validation_failure(
    sample_ontology: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Test that validation failure returns error."""
    with patch("legal_rag.cli.validate_ontology") as mock_validate:
        mock_validate.return_value = MagicMock(
            is_consistent=False, unsatisfiable_classes=[], class_count=0, error="Inconsistent"
        )

        result = run_ingest(sample_ontology, dry_run=True, force=False)

    assert result == 1
    captured = capsys.readouterr()
    assert "ERROR" in captured.out


def test_run_ingest_parse_failure(
    sample_ontology: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Test that parse failure returns error."""
    with (
        patch("legal_rag.cli.validate_ontology") as mock_validate,
        patch("legal_rag.cli.parse_ontology") as mock_parse,
    ):
        mock_validate.return_value = MagicMock(
            is_consistent=True, unsatisfiable_classes=[], class_count=2, error=None
        )
        mock_parse.side_effect = ValueError("Parse error")

        result = run_ingest(sample_ontology, dry_run=True, force=False)

    assert result == 1
    captured = capsys.readouterr()
    assert "ERROR" in captured.out


def test_run_ingest_with_unsatisfiable_classes(
    sample_ontology: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Test that unsatisfiable classes are reported as warnings."""
    with (
        patch("legal_rag.cli.validate_ontology") as mock_validate,
        patch("legal_rag.cli.parse_ontology") as mock_parse,
    ):
        mock_validate.return_value = MagicMock(
            is_consistent=True,
            unsatisfiable_classes=["http://example.org/BadClass"],
            class_count=2,
            error=None,
        )
        mock_parse.return_value = ([], [])

        result = run_ingest(sample_ontology, dry_run=True, force=False)

    assert result == 0
    captured = capsys.readouterr()
    assert "WARNING" in captured.out
    assert "unsatisfiable" in captured.out.lower()


def test_run_ingest_unverified_consistency_warns_and_continues(
    sample_ontology: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """A reasoner failure must warn that consistency is unverified, not claim success."""
    with (
        patch("legal_rag.cli.validate_ontology") as mock_validate,
        patch("legal_rag.cli.parse_ontology") as mock_parse,
    ):
        mock_validate.return_value = MagicMock(
            is_consistent=None,
            unsatisfiable_classes=[],
            class_count=2,
            error="Reasoner failed: simulated reasoner crash",
        )
        mock_parse.return_value = ([], [])

        result = run_ingest(sample_ontology, dry_run=True, force=False)

    assert result == 0
    captured = capsys.readouterr()
    assert "NOT verified" in captured.out
    assert "simulated reasoner crash" in captured.out
    assert "ERROR" not in captured.out
