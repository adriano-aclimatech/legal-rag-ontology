---
kind: explanation
target: Qdrant adapter
platform_ref: python-repository
status: draft
sources:
  - id: src-1
    kind: code
    ref: "repository @ cd48343, src/legal_rag/infrastructure/qdrant_adapter.py"
last_verified: 2026-12-17
sensitivity: normal
---

# Qdrant Adapter

## What it does

Provides idempotent upsert operations for the Qdrant vector database with dense and sparse vectors, using content hash to detect changes and avoid re-embedding unchanged entities [extracted] (src-1).

## Interactions

| From | Relation | To | Evidence | Source |
|---|---|---|---|---|
| CLI (ingest) | calls | Qdrant adapter | `cli.py:run_ingest` calls adapter | src-1 |
| Qdrant adapter | uses | Qdrant client | Uses `qdrant_client.QdrantClient` | src-1 |
| Qdrant adapter | upserts | entities | `upsert_entity` with dense + sparse vectors | src-1 |
| Qdrant adapter | computes | content hash | SHA-256 of entity + relations for change detection | src-1 |
| Qdrant adapter | stores | payload | uri, label, definition, entity_type, types, parents, relations, source_version, content_hash, neo4j_ref | src-1 |
| Qdrant adapter | ensures | collection exists | `ensure_collection` with dense + sparse config | src-1 |

## Diagram

```mermaid
flowchart LR
  CLI[CLI ingest] -->|calls| Adapter[Qdrant adapter]
  Adapter -->|uses| Client[Qdrant client]
  Adapter -->|computes| Hash[Content hash]
  Adapter -->|upserts| Points[Vector points]
  Client -->|connects| Qdrant[Qdrant database]
  Hash -->|detects| Changes[Entity changes]
```

## Steps

1. CLI creates adapter with `QdrantAdapter.from_config(url, collection_name)`
2. CLI calls `adapter.ensure_collection(vector_size)` to create collection if needed
3. For each entity, CLI calls `adapter.upsert_entity(entity, dense_vector, sparse_vector, relations, source_version)`
4. Adapter computes content hash from entity + relations
5. Adapter checks if entity exists with same hash (skip if unchanged)
6. Adapter builds payload per spec §6 (uri, label, definition, entity_type, etc.)
7. Adapter upserts point with dense vector, sparse vector, and payload
8. Adapter returns True if updated, False if unchanged
9. CLI closes adapter with `adapter.close()`

## Unknowns

- Embedding generation not implemented (placeholder in CLI) [extracted] (src-1)
- Optimal vector dimensions for legal ontologies not determined [inferred]
- Sparse vector generation strategy not specified [inferred]
