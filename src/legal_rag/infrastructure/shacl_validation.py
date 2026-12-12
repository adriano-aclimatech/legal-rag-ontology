"""Post-extraction SHACL validation for ontology entities.

Validates that extracted entities conform to ontology constraints
(cardinality, value types, required properties) before upsert.
"""

from dataclasses import dataclass
from pathlib import Path

from rdflib import Graph


@dataclass(frozen=True)
class SHACLViolation:
    """A single SHACL validation violation.

    Attributes:
        focus_node: The RDF node that violated the constraint.
        path: The property path that was violated.
        message: Human-readable description of the violation.
        severity: Severity level (Violation, Warning, Info).
        source_shape: The SHACL shape that was violated.
    """

    focus_node: str
    path: str
    message: str
    severity: str
    source_shape: str


@dataclass(frozen=True)
class SHACLValidationResult:
    """Result of SHACL validation.

    Attributes:
        conforms: Whether the data conforms to the shapes.
        violations: List of violations found.
        validated_count: Number of entities validated.
        error: Error message if validation failed catastrophically, None otherwise.
    """

    conforms: bool
    violations: list[SHACLViolation]
    validated_count: int
    error: str | None = None


def validate_entities_with_shacl(
    data_path: Path,
    shapes_path: Path,
) -> SHACLValidationResult:
    """Validate RDF data against SHACL shapes.

    Args:
        data_path: Path to the RDF data file (extracted entities).
        shapes_path: Path to the SHACL shapes file (constraints).

    Returns:
        SHACLValidationResult with conformance status and violations.

    Raises:
        FileNotFoundError: If either file does not exist.
        ValueError: If the files cannot be parsed.
    """
    from pyshacl import validate

    if not data_path.exists():
        raise FileNotFoundError(f"Data file not found: {data_path}")
    if not shapes_path.exists():
        raise FileNotFoundError(f"Shapes file not found: {shapes_path}")

    # Load data graph
    try:
        data_graph = Graph()
        data_graph.parse(str(data_path))
    except Exception as e:
        raise ValueError(f"Failed to parse data file: {e}") from e

    # Load shapes graph
    try:
        shapes_graph = Graph()
        shapes_graph.parse(str(shapes_path))
    except Exception as e:
        raise ValueError(f"Failed to parse shapes file: {e}") from e

    # Run SHACL validation
    try:
        conforms, results_graph, results_text = validate(
            data_graph,
            shacl_graph=shapes_graph,
            inference="none",
            abort_on_first=False,
        )
    except Exception as e:
        return SHACLValidationResult(
            conforms=False,
            violations=[],
            validated_count=0,
            error=f"SHACL validation failed: {e}",
        )

    # Parse violations from results graph
    violations = _parse_violations(results_graph)

    # Count validated entities (subjects in data graph)
    from rdflib import RDF

    validated_count = len(set(data_graph.subjects(RDF.type, None)))

    return SHACLValidationResult(
        conforms=conforms,
        violations=violations,
        validated_count=validated_count,
        error=None,
    )


def _parse_violations(results_graph: Graph) -> list[SHACLViolation]:
    """Parse SHACL violations from the results graph.

    Args:
        results_graph: The SHACL validation results graph.

    Returns:
        List of SHACLViolation objects.
    """
    from rdflib import RDF, RDFS, SH, Literal, URIRef

    violations = []

    # Find all validation reports
    for report in results_graph.subjects(RDF.type, SH.ValidationReport):
        # Find all validation results
        for result in results_graph.objects(report, SH.result):
            focus_node = str(results_graph.value(result, SH.focusNode, default=URIRef("unknown")))
            path = str(results_graph.value(result, SH.resultPath, default=URIRef("unknown")))
            message = str(results_graph.value(result, RDFS.label, default=Literal("No message")))
            severity = str(results_graph.value(result, SH.resultSeverity, default=SH.Violation))
            # Extract just the local name from the severity URI
            severity_name = severity.split("#")[-1].split("/")[-1]
            source_shape = str(
                results_graph.value(result, SH.sourceShape, default=URIRef("unknown"))
            )

            violations.append(
                SHACLViolation(
                    focus_node=focus_node,
                    path=path,
                    message=message,
                    severity=severity_name,
                    source_shape=source_shape,
                )
            )

    return violations
