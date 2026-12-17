---
kind: explanation
target: Neo4j adapter
platform_ref: python-repository
status: draft
sources:
  - id: src-1
    kind: code
    ref: "repository @ cd48343, src/legal_rag/infrastructure/neo4j_adapter.py"
last_verified: 2026-12-17
sensitivity: normal
---

# Neo4j Adapter

## What it does

Provides idempotent upsert operations for the Neo4j graph database using MERGE statements to ensure no duplicates on re-ingestion [extracted] (src-1).

## Interactions

| From | Relation | To | Evidence | Source |
|---|---|---|---|---|
| CLI (ingest) | calls | Neo4j adapter | `cli.py:run_ingest` calls adapter | src-1 |
| Neo4j adapter | uses | Neo4j driver | Uses `neo4j.GraphDatabase.driver` | src-1 |
| Neo4j adapter | upserts | entities | `upsert_entity` uses MERGE on URI | src-1 |
| Neo4j adapter | upserts | edges | `upsert_edge` uses MERGE on source/predicate/kind/target | src-1 |
| Neo4j adapter | stores | entity properties | uri, kinds, labels, alt_labels, descriptions, is_deprecated, is_stub, constraints | src-1 |
| Neo4j adapter | stores | edge properties | predicate, kind, group, cardinality | src-1 |

## Diagram

```mermaid
flowchart LR
  CLI[CLI ingest] -->|calls| Adapter[Neo4j adapter]
  Adapter -->|uses| Driver[Neo4j driver]
  Adapter -->|MERGE| Entities[Entity nodes]
  Adapter -->|MERGE| Edges[Relationship edges]
  Driver -->|connects| Neo4j[Neo4j database]
```

## Steps

1. CLI creates adapter with `Neo4jAdapter.from_config(uri, user, password)`
2. CLI calls `adapter.upsert_entities(entities)` for each entity
3. For each entity, adapter executes MERGE query:
   - Matches or creates node with `uri` property
   - Sets all entity properties (kinds, labels, descriptions, etc.)
4. CLI calls `adapter.upsert_edges(edges)` for each edge
5. For each edge, adapter executes MERGE query:
   - Matches source and target entities by URI
   - Matches or creates RELATIONSHIP edge with predicate and kind
   - Sets edge properties (group, cardinality)
6. CLI closes adapter with `adapter.close()`

## Unknowns

- Query performance with large graphs not benchmarked [inferred]
- Index strategy for URI lookups not specified [inferred]
