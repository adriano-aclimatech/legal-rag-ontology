"""Tests for post-extraction SHACL validation."""

from pathlib import Path

import pytest

from legal_rag.infrastructure.shacl_validation import (
    SHACLValidationResult,
    SHACLViolation,
    validate_entities_with_shacl,
)


@pytest.fixture
def valid_data(tmp_path: Path) -> Path:
    """Create valid RDF data that conforms to the shapes."""
    data = tmp_path / "data.ttl"
    data.write_text(
        """@prefix : <http://example.org/onto#> .
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .

:alice a :Person ;
    :name "Alice" ;
    :age 30 .

:bob a :Person ;
    :name "Bob" ;
    :age 25 .
""",
        encoding="utf-8",
    )
    return data


@pytest.fixture
def invalid_data(tmp_path: Path) -> Path:
    """Create RDF data that violates the shapes (missing required property)."""
    data = tmp_path / "data.ttl"
    data.write_text(
        """@prefix : <http://example.org/onto#> .
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .

:alice a :Person ;
    :name "Alice" .
    # Missing required :age property
""",
        encoding="utf-8",
    )
    return data


@pytest.fixture
def shapes(tmp_path: Path) -> Path:
    """Create SHACL shapes that require Person to have name and age."""
    shapes = tmp_path / "shapes.ttl"
    shapes.write_text(
        """@prefix : <http://example.org/onto#> .
@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

:PersonShape a sh:NodeShape ;
    sh:targetClass :Person ;
    sh:property [
        sh:path :name ;
        sh:minCount 1 ;
        sh:datatype xsd:string ;
        sh:message "Person must have a name of type string" ;
    ] ;
    sh:property [
        sh:path :age ;
        sh:minCount 1 ;
        sh:datatype xsd:integer ;
        sh:message "Person must have an age of type integer" ;
    ] .
""",
        encoding="utf-8",
    )
    return shapes


def test_validate_conforming_data(valid_data: Path, shapes: Path) -> None:
    """Valid data should conform to the shapes with no violations."""
    result = validate_entities_with_shacl(valid_data, shapes)

    assert isinstance(result, SHACLValidationResult)
    assert result.conforms is True
    assert result.violations == []
    assert result.validated_count >= 2  # At least alice and bob
    assert result.error is None


def test_validate_non_conforming_data(invalid_data: Path, shapes: Path) -> None:
    """Invalid data should not conform and should report violations."""
    result = validate_entities_with_shacl(invalid_data, shapes)

    assert isinstance(result, SHACLValidationResult)
    assert result.conforms is False
    assert len(result.violations) > 0
    # Should have a violation about missing age
    assert any("age" in v.path or "age" in v.message for v in result.violations)
    assert result.error is None


def test_validate_missing_data_file(tmp_path: Path, shapes: Path) -> None:
    """Validating a non-existent data file should raise FileNotFoundError."""
    nonexistent = tmp_path / "does_not_exist.ttl"

    with pytest.raises(FileNotFoundError, match="Data file not found"):
        validate_entities_with_shacl(nonexistent, shapes)


def test_validate_missing_shapes_file(tmp_path: Path, valid_data: Path) -> None:
    """Validating with a non-existent shapes file should raise FileNotFoundError."""
    nonexistent = tmp_path / "does_not_exist.ttl"

    with pytest.raises(FileNotFoundError, match="Shapes file not found"):
        validate_entities_with_shacl(valid_data, nonexistent)


def test_validate_invalid_rdf_data(tmp_path: Path, shapes: Path) -> None:
    """Validating invalid RDF data should raise ValueError."""
    invalid = tmp_path / "invalid.ttl"
    invalid.write_text("This is not valid RDF", encoding="utf-8")

    with pytest.raises(ValueError, match="Failed to parse data file"):
        validate_entities_with_shacl(invalid, shapes)


def test_validate_invalid_rdf_shapes(tmp_path: Path, valid_data: Path) -> None:
    """Validating with invalid RDF shapes should raise ValueError."""
    invalid = tmp_path / "invalid.ttl"
    invalid.write_text("This is not valid RDF", encoding="utf-8")

    with pytest.raises(ValueError, match="Failed to parse shapes file"):
        validate_entities_with_shacl(valid_data, invalid)


def test_violation_dataclass() -> None:
    """SHACLViolation should be a frozen dataclass with expected fields."""
    violation = SHACLViolation(
        focus_node="http://example.org/alice",
        path="http://example.org/age",
        message="Missing required property",
        severity="Violation",
        source_shape="http://example.org/PersonShape",
    )

    assert violation.focus_node == "http://example.org/alice"
    assert violation.path == "http://example.org/age"
    assert violation.message == "Missing required property"
    assert violation.severity == "Violation"
    assert violation.source_shape == "http://example.org/PersonShape"


def test_validation_result_dataclass() -> None:
    """SHACLValidationResult should be a frozen dataclass with expected fields."""
    result = SHACLValidationResult(
        conforms=True,
        violations=[],
        validated_count=5,
        error=None,
    )

    assert result.conforms is True
    assert result.violations == []
    assert result.validated_count == 5
    assert result.error is None
