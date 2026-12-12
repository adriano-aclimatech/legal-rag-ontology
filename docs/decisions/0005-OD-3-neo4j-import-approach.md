---
title: "OD-3: Neo4j Import Approach"
date: 2026-12-12
status: accepted
decision-makers:
  - Adriano Lima
---

# OD-3: Neo4j Import Approach

## Context

Neo4j can be populated via n10s (Neosemantics) plugin or generated Cypher queries. The question is which approach to use for importing the ontology.

## Decision

**Use generated Cypher queries** via the Neo4j Python driver.

## Rationale

Based on Task 1.4-spike findings and architecture considerations:

1. **Control**: Generated Cypher gives full control over how entities and edges are created, allowing custom property mapping and constraint enforcement.

2. **Idempotency**: MERGE statements ensure no duplicates on re-ingestion, critical for the repeatable ingestion pipeline.

3. **No plugin dependency**: n10s requires installing and configuring the Neosemantics plugin, adding operational complexity. Generated Cypher works with standard Neo4j.

4. **Performance**: For our use case (thousands of entities, not millions), generated Cypher is fast enough. n10s is optimized for very large ontologies.

5. **Flexibility**: Can easily adjust the import logic to handle edge cases (punning, deprecated entities, stubs) without being constrained by n10s's mapping rules.

## Alternatives Considered

- **n10s (Neosemantics)**: Good for large ontologies, but adds plugin dependency and less control over mapping.
- **CSV import**: Fast for bulk loads, but less flexible for incremental updates.
- **Direct RDF storage**: Neo4j can store RDF directly, but loses the ability to optimize for our query patterns.

## Consequences

- **Positive**: Full control, no plugin dependency, easy to customize, idempotent.
- **Negative**: Slower than n10s for very large ontologies (not a concern for our scale).
- **Neutral**: Can switch to n10s later if performance becomes an issue.

## References

- Task 1.4-spike: compose.yml draft
- Neo4j Python driver documentation
