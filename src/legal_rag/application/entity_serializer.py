"""Entity serializer for embedding.

Converts OntologyEntity instances into text suitable for embedding.
The serialization is deterministic and includes:
- Labels (primary and alternative)
- Descriptions (rdfs:comment, definitions, etc.)
- Parent classes (from subClassOf edges)
- Relations (from edges)
"""

from legal_rag.domain.entities import Edge, OntologyEntity


def serialize_entity(
    entity: OntologyEntity,
    parents: list[str] | None = None,
    relations: list[Edge] | None = None,
) -> str:
    """Serialize an entity into embeddable text.

    Args:
        entity: The entity to serialize.
        parents: List of parent class labels (from subClassOf edges).
        relations: List of edges where this entity is the source.

    Returns:
        A deterministic text representation suitable for embedding.
    """
    parts = []

    # Entity URI and kinds
    kinds_str = ", ".join(sorted(entity.kinds))
    parts.append(f"Entity: {entity.uri}")
    parts.append(f"Type: {kinds_str}")

    # Labels
    if entity.labels:
        label_strs = []
        for label in entity.labels:
            if label.language:
                label_strs.append(f"{label.value} ({label.language})")
            else:
                label_strs.append(label.value)
        parts.append(f"Labels: {'; '.join(label_strs)}")

    # Alternative labels
    if entity.alt_labels:
        alt_label_strs = []
        for alt_label in entity.alt_labels:
            if alt_label.language:
                alt_label_strs.append(f"{alt_label.value} ({alt_label.language})")
            else:
                alt_label_strs.append(alt_label.value)
        parts.append(f"Alternative labels: {'; '.join(alt_label_strs)}")

    # Descriptions
    for pred_uri, texts in sorted(entity.descriptions.items()):
        pred_name = pred_uri.split("#")[-1].split("/")[-1]
        text_strs = []
        for text in texts:
            if text.language:
                text_strs.append(f"{text.value} ({text.language})")
            else:
                text_strs.append(text.value)
        parts.append(f"{pred_name}: {'; '.join(text_strs)}")

    # Parent classes
    if parents:
        parts.append(f"Parent classes: {', '.join(sorted(parents))}")

    # Relations
    if relations:
        relation_strs = []
        for edge in sorted(relations, key=lambda e: (e.predicate, e.target)):
            relation_strs.append(f"{edge.predicate} -> {edge.target}")
        if relation_strs:
            parts.append(f"Relations: {'; '.join(relation_strs)}")

    # Constraints
    if entity.constraints:
        constraint_strs = []
        for prop_uri, kind, count in sorted(entity.constraints):
            prop_name = prop_uri.split("#")[-1].split("/")[-1]
            constraint_strs.append(f"{prop_name} {kind} {count}")
        parts.append(f"Constraints: {', '.join(constraint_strs)}")

    # Deprecated flag
    if entity.is_deprecated:
        parts.append("Deprecated: true")

    # Stub flag
    if entity.is_stub:
        parts.append("Stub: true (referenced but not declared)")

    return "\n".join(parts)
