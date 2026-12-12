---
title: "OD-6: Deprecated Entities and Shared Labels"
date: 2026-12-12
status: accepted
decision-makers:
  - Adriano Lima
---

# OD-6: Deprecated Entities and Shared Labels

## Context

Ontologies may contain deprecated entities (marked with owl:deprecated) and entities with shared labels (multiple entities with the same rdfs:label). The question is how to handle these during ingestion and retrieval.

## Decision

**Keep deprecated entities with a flag. Keep all entities with shared labels, using URI as the unique identifier.**

## Rationale

Based on Task 1.2-spike findings:

1. **Deprecated entities**: 
   - Still part of the ontology, may be referenced by other entities
   - Flagging them allows filtering during retrieval if needed
   - Removing them would lose information and break references

2. **Shared labels**:
   - Labels are not unique identifiers; URIs are
   - Multiple entities can legitimately have the same label (e.g., "Bank" as financial institution vs. river bank)
   - Retrieval should return all matching entities, let the consumer disambiguate

3. **URI as identity**:
   - URIs are globally unique and stable
   - Labels can change, URIs don't
   - All internal references use URIs, not labels

## Alternatives Considered

- **Exclude deprecated entities**: Would lose information and break references.
- **Deduplicate by label**: Would merge distinct entities, losing information.
- **Require unique labels**: Not enforceable, labels are human-readable and often reused.

## Consequences

- **Positive**: Preserves all information, allows filtering deprecated entities if needed, handles shared labels correctly.
- **Negative**: Retrieval may return multiple entities with the same label, requiring disambiguation.
- **Neutral**: Deprecated flag can be used in retrieval filtering if needed.

## Implementation

- `OntologyEntity.is_deprecated`: Boolean flag for deprecated entities
- `OntologyEntity.uri`: Unique identifier, used for all references
- Retrieval returns all matching entities, consumer disambiguates using URI, labels, and context

## References

- Task 1.2-spike report: `reports/1.2-parser-survey/report.md`
- Section (d): Deprecated entities and shared labels
