---
title: "OD-4: Reranker for Legal Ontology Retrieval"
date: 2026-12-12
status: accepted
decision-makers:
  - Adriano Lima
---

# OD-4: Reranker for Legal Ontology Retrieval

## Context

The system uses hybrid search (dense + sparse vectors) for initial retrieval, followed by graph expansion in Neo4j. The question is whether to add a reranker to improve retrieval quality for legal ontology entities.

## Decision

**Yes, add an optional cross-encoder reranker** after hybrid search and graph expansion.

## Rationale

Based on research findings:

1. **Cross-encoders improve legal retrieval**: Studies on UK statutory retrieval show neural reranking consistently improves nDCG and MRR over first-stage retrieval (BM25 or dense bi-encoder).

2. **Legal-specific rerankers exist**: Models like LegalBenchRAG-Ettin (150M parameters) are fine-tuned on legal documents and outperform general-purpose rerankers on legal tasks.

4. **Ontology retrieval benefits from reranking**: Graph expansion can introduce noise (irrelevant entities from multi-hop traversal). A reranker can filter these and promote the most relevant entities.

5. **Optional deployment**: The reranker should be optional (configurable) since it adds latency and computational cost. Users can disable it for fast retrieval or enable it for high-accuracy scenarios.

## Recommended Approach

**Model**: Use a legal-specific cross-encoder reranker:
- **Primary**: LegalBenchRAG-Ettin-150M-Reranker (fine-tuned on legal documents)
- **Fallback**: bge-reranker-v2-m3 (general-purpose, multilingual)

**Integration**:
1. Hybrid search (Qdrant) → top-50 candidates
2. Graph expansion (Neo4j) → add related entities
3. **Reranker** → score all candidates, return top-10
4. Context assembly → format for LLM

**Configuration**:
```python
# In Settings
reranker_enabled: bool = True
reranker_model: str = "lxyuan/LegalBenchRAG-Ettin-150M-Reranker"
reranker_top_k: int = 10
```

## Alternatives Considered

- **No reranker**: Simpler, faster, but lower retrieval quality for complex legal queries.
- **LLM-based reranker** (e.g., RankGPT): Higher quality but much slower and more expensive.
- **Late-interaction models** (e.g., ColBERT): Good balance of speed and quality, but less legal-specific training data available.

## Consequences

- **Positive**: Improved retrieval quality, especially for complex legal queries with multiple relevant entities.
- **Negative**: Added latency (~100-300ms per query), requires GPU for optimal performance.
- **Neutral**: Can be disabled if not needed, making it a flexible addition.

## Implementation Plan

1. **Task 3.3a**: Implement reranker adapter (cross-encoder integration)
2. **Task 3.3b**: Integrate reranker into query pipeline (optional step)
3. **Task 4.2**: Evaluate retrieval quality with and without reranker on evaluation set

## References

- LegalBenchRAG-Ettin: https://huggingface.co/lxyuan/LegalBenchRAG-Ettin-150M-Reranker
- UK Statutory Retrieval Study: https://link.springer.com/article/10.1007/s10506-025-09501-6
- Ontology-RAG: https://arxiv.org/html/2612.05414v1
