---
kind: explanation
target: Hybrid retriever
platform_ref: python-repository
status: draft
sources:
  - id: src-1
    kind: code
    ref: "repository @ cd48343, src/legal_rag/infrastructure/hybrid_retriever.py"
last_verified: 2026-12-17
sensitivity: normal
---

# Hybrid Retriever

## What it does

Combines dense (semantic) and sparse (lexical) search in Qdrant for improved retrieval quality, returning top-k results with separate scores for each modality [extracted] (src-1).

## Interactions

| From | Relation | To | Evidence | Source |
|---|---|---|---|---|
| Query CLI | calls | Hybrid retriever | `cli.py:run_query` calls retriever | src-1 |
| Hybrid retriever | queries | Qdrant (dense) | Uses `query_points` with `using="dense"` | src-1 |
| Hybrid retriever | queries | Qdrant (sparse) | Uses `query_points` with `using="sparse"` | src-1 |
| Hybrid retriever | combines | results | Merges dense and sparse results by URI | src-1 |
| Hybrid retriever | sorts | by combined score | Average of dense and sparse scores | src-1 |
| Hybrid retriever | supports | entity_type filter | Optional filter on entity_type field | src-1 |
| Hybrid retriever | supports | types filter | Optional filter on types field (list of URIs) | src-1 |

## Diagram

```mermaid
flowchart LR
  CLI[Query CLI] -->|calls| Retriever[Hybrid retriever]
  Retriever -->|dense search| QdrantDense[Qdrant dense]
  Retriever -->|sparse search| QdrantSparse[Qdrant sparse]
  QdrantDense -->|results| Retriever
  QdrantSparse -->|results| Retriever
  Retriever -->|combined & sorted| Results[Top-k results]
```

## Steps

1. Query CLI calls `retriever.retrieve(query_dense, query_sparse, top_k, filters)`
2. Retriever builds optional filter from entity_type and types parameters
3. Retriever performs dense search in Qdrant with `top_k * 2` limit
4. Retriever performs sparse search in Qdrant with `top_k * 2` limit
5. Retriever combines results by URI, tracking dense and sparse scores separately
6. Retriever sorts by combined score (average of dense and sparse)
7. Retriever returns top-k results as `(payload, dense_score, sparse_score)` tuples

## Unknowns

- Optimal weighting between dense and sparse scores not determined [inferred]
- Performance characteristics with large result sets not measured [inferred]
