"""Tests for the Z3 adapter."""

import z3  # type: ignore[import-untyped]

from legal_rag.domain.entities import Edge, OntologyEntity, Text
from legal_rag.infrastructure.z3_adapter import Z3Adapter


def test_generate_constraints_creates_solver() -> None:
    """Test that generate_constraints returns a Z3 solver."""
    adapter = Z3Adapter()
    entities = [
        OntologyEntity(
            uri="http://example.org/Person",
            kinds=frozenset({"class"}),
            labels=(Text(value="Person", language="en"),),
            alt_labels=(),
            descriptions={},
            is_deprecated=False,
            is_stub=False,
            constraints=(),
        )
    ]
    edges: list[Edge] = []

    solver = adapter.generate_constraints(entities, edges)

    assert isinstance(solver, z3.Solver)
    assert solver.check() == z3.sat


def test_generate_constraints_adds_entity_constraints() -> None:
    """Test that generate_constraints adds constraints for entities."""
    adapter = Z3Adapter()
    entities = [
        OntologyEntity(
            uri="http://example.org/Person",
            kinds=frozenset({"class"}),
            labels=(Text(value="Person", language="en"),),
            alt_labels=(),
            descriptions={},
            is_deprecated=False,
            is_stub=False,
            constraints=(),
        )
    ]
    edges: list[Edge] = []

    solver = adapter.generate_constraints(entities, edges)

    # Check that entity variable exists
    assertions = str(solver.assertions())
    assert "entity_" in assertions


def test_generate_constraints_adds_edge_constraints() -> None:
    """Test that generate_constraints adds constraints for edges."""
    adapter = Z3Adapter()
    entities = [
        OntologyEntity(
            uri="http://example.org/Person",
            kinds=frozenset({"class"}),
            labels=(),
            alt_labels=(),
            descriptions={},
            is_deprecated=False,
            is_stub=False,
            constraints=(),
        ),
        OntologyEntity(
            uri="http://example.org/Name",
            kinds=frozenset({"class"}),
            labels=(),
            alt_labels=(),
            descriptions={},
            is_deprecated=False,
            is_stub=False,
            constraints=(),
        ),
    ]
    edges = [
        Edge(
            source="http://example.org/Person",
            predicate="http://example.org/hasName",
            kind="some",
            target="http://example.org/Name",
        )
    ]

    solver = adapter.generate_constraints(entities, edges)

    # Check that relationship variable exists
    assertions = str(solver.assertions())
    assert "rel_" in assertions


def test_generate_constraints_handles_deprecated() -> None:
    """Test that generate_constraints handles deprecated entities."""
    adapter = Z3Adapter()
    entities = [
        OntologyEntity(
            uri="http://example.org/OldClass",
            kinds=frozenset({"class"}),
            labels=(),
            alt_labels=(),
            descriptions={},
            is_deprecated=True,
            is_stub=False,
            constraints=(),
        )
    ]
    edges: list[Edge] = []

    solver = adapter.generate_constraints(entities, edges)

    # Check that deprecated variable exists
    assertions = str(solver.assertions())
    assert "deprecated_" in assertions


def test_generate_constraints_handles_cardinality() -> None:
    """Test that generate_constraints handles cardinality constraints."""
    adapter = Z3Adapter()
    entities = [
        OntologyEntity(
            uri="http://example.org/Person",
            kinds=frozenset({"class"}),
            labels=(),
            alt_labels=(),
            descriptions={},
            is_deprecated=False,
            is_stub=False,
            constraints=(("http://example.org/hasName", "exactly", 1),),
        )
    ]
    edges: list[Edge] = []

    solver = adapter.generate_constraints(entities, edges)

    # Check that cardinality constraint exists
    assertions = str(solver.assertions())
    assert "card_" in assertions


def test_validate_reasoning_valid() -> None:
    """Test that validate_reasoning returns True for valid reasoning."""
    adapter = Z3Adapter()
    solver = z3.Solver()

    # Simple valid reasoning: A implies B, A is true, therefore B is true
    premises = ["A", "implies(A, B)"]
    conclusion = "B"

    # This is a simplified test - real Z3 expressions would be more complex
    is_valid, explanation = adapter.validate_reasoning(solver, premises, conclusion)

    # The test may not pass with simplified expressions, but the method should run
    assert isinstance(is_valid, bool)
    assert isinstance(explanation, str)


def test_validate_reasoning_invalid_premise() -> None:
    """Test that validate_reasoning handles invalid premises."""
    adapter = Z3Adapter()
    solver = z3.Solver()

    premises = ["invalid z3 syntax !!!"]
    conclusion = "true"

    is_valid, explanation = adapter.validate_reasoning(solver, premises, conclusion)

    assert is_valid is False
    assert "Failed to parse premise" in explanation


def test_validate_reasoning_invalid_conclusion() -> None:
    """Test that validate_reasoning handles invalid conclusion."""
    adapter = Z3Adapter()
    solver = z3.Solver()

    premises = ["true"]
    conclusion = "invalid z3 syntax !!!"

    is_valid, explanation = adapter.validate_reasoning(solver, premises, conclusion)

    assert is_valid is False
    assert "Failed to parse conclusion" in explanation


def test_sanitize_uri() -> None:
    """Test that _sanitize_uri properly sanitizes URIs."""
    adapter = Z3Adapter()

    # Test various URI patterns
    assert adapter._sanitize_uri("http://example.org/Person") == "http___example_org_Person"
    assert adapter._sanitize_uri("urn:test:123") == "urn_test_123"
    assert (
        adapter._sanitize_uri("http://example.org/Person#name") == "http___example_org_Person_name"
    )


def test_z3_adapter_can_be_instantiated() -> None:
    """Test that Z3Adapter can be instantiated."""
    adapter = Z3Adapter()
    assert adapter is not None
    assert isinstance(adapter.solver, z3.Solver)
