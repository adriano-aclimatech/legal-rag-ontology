"""Pre-ingestion OWL ontology validation using HermiT reasoner."""

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ValidationResult:
    """Result of validating an OWL ontology.

    Attributes:
        is_consistent: True if the reasoner verified consistency, False if it found a
            contradiction, None if consistency could not be checked (reasoner failure).
        unsatisfiable_classes: List of class URIs that cannot have instances.
        class_count: Total number of classes in the ontology.
        error: Error message if validation failed catastrophically, None otherwise.
    """

    is_consistent: bool | None
    unsatisfiable_classes: list[str]
    class_count: int
    error: str | None = None


def validate_ontology(ontology_path: Path) -> ValidationResult:
    """Validate an OWL ontology using the HermiT reasoner.

    Checks for logical consistency and unsatisfiable classes before ingestion.

    Args:
        ontology_path: Path to the OWL/RDF ontology file.

    Returns:
        ValidationResult with consistency status, unsatisfiable classes, and class count.

    Raises:
        FileNotFoundError: If the ontology file does not exist.
        ValueError: If the file cannot be parsed as OWL/RDF.
    """
    import tempfile

    from owlready2 import get_ontology  # type: ignore[import-untyped]
    from rdflib import Graph

    if not ontology_path.exists():
        raise FileNotFoundError(f"Ontology file not found: {ontology_path}")

    # Parse with rdflib first (handles Turtle, RDF/XML, etc.)
    try:
        g = Graph()
        # Auto-detect format from extension
        suffix = ontology_path.suffix.lower()
        format_map = {
            ".ttl": "turtle",
            ".owl": "xml",
            ".rdf": "xml",
            ".xml": "xml",
            ".n3": "n3",
            ".nt": "nt",
        }
        fmt = format_map.get(suffix, "turtle")  # Default to turtle
        g.parse(str(ontology_path), format=fmt)
    except Exception as e:
        raise ValueError(f"Failed to parse ontology: {e}") from e

    # Count classes
    from rdflib import OWL, RDF

    class_count = len(list(g.subjects(RDF.type, OWL.Class)))

    # Convert to RDF/XML for owlready2 (which has better reasoning support)
    with tempfile.NamedTemporaryFile(suffix=".owl", delete=False, mode="w") as tmp:
        g.serialize(destination=tmp.name, format="xml")
        tmp_path = Path(tmp.name)

    try:
        onto = get_ontology(str(tmp_path))
        onto.load()

        # Run HermiT reasoner to check consistency and find unsatisfiable classes
        try:
            from owlready2 import sync_reasoner_hermit

            with onto:
                sync_reasoner_hermit()
        except Exception as e:
            # The reasoner could not run: consistency is unknown, not proven.
            return ValidationResult(
                is_consistent=None,
                unsatisfiable_classes=[],
                class_count=class_count,
                error=f"Reasoner failed: {e}",
            )

        # Check for unsatisfiable classes (subclasses of owl:Nothing)
        unsatisfiable = []
        for cls in onto.classes():
            # Skip owl:Nothing itself
            if cls.name == "Nothing" and "owl" in str(cls.namespace):
                continue
            # Check if class is equivalent to owl:Nothing (unsatisfiable)
            for eq in cls.equivalent_to:
                eq_str = str(eq)
                if "Nothing" in eq_str and "owl" in eq_str:
                    unsatisfiable.append(str(cls.iri))
                    break

        return ValidationResult(
            is_consistent=True,  # If we got here, ontology is consistent
            unsatisfiable_classes=unsatisfiable,
            class_count=class_count,
            error=None,
        )
    finally:
        # Clean up temp file
        tmp_path.unlink(missing_ok=True)
