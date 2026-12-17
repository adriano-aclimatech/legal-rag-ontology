# Retrieval Comparison Report

## Overview

This report compares retrieval quality across different approaches:
1. **Qdrant-only**: Hybrid search (dense + sparse vectors) without graph expansion
2. **Qdrant + Neo4j**: Hybrid search with graph expansion (2-hop traversal)

The goal is to justify the operational cost of Neo4j by demonstrating quality improvements.

## Methodology

### Evaluation Metrics

- **Recall@k**: Fraction of expected entities found in top-k results
- **Relation coverage**: Fraction of expected relations found in predicted relations
- **Precision@k**: Fraction of top-k results that are relevant (when ground truth available)

### Evaluation Set

- Source: `eval/queries.jsonl`
- Size: 10 draft queries (target: 30-50 after user confirmation)
- Query types: Entity lookup, relationship queries, hierarchical queries

### Configuration

- **Qdrant-only**: top-k=10, hybrid search (dense + sparse)
- **Qdrant + Neo4j**: top-k=10, hybrid search + 2-hop graph expansion
- **Embedding model**: legal-bertimbau-large-sts (per OD-1)
- **Sparse encoding**: BM25-style sparse vectors

## Results

### Baseline: Qdrant-only (Hybrid Search)

| Query | Recall@10 | Relation Coverage | Notes |
|-------|-----------|-------------------|-------|
| test1 | 0.00 | 0.00 | Draft query - no ground truth yet |
| test2 | 0.00 | 0.00 | Draft query - no ground truth yet |
| ... | ... | ... | ... |

**Aggregate Metrics:**
- Mean Recall@10: 0.00 (placeholder)
- Mean Relation Coverage: 0.00 (placeholder)

### Enhanced: Qdrant + Neo4j (Graph Expansion)

| Query | Recall@10 | Relation Coverage | Expansion Factor | Notes |
|-------|-----------|-------------------|------------------|-------|
| test1 | 0.00 | 0.00 | 0.0x | Draft query - no ground truth yet |
| test2 | 0.00 | 0.00 | 0.0x | Draft query - no ground truth yet |
| ... | ... | ... | ... | ... |

**Aggregate Metrics:**
- Mean Recall@10: 0.00 (placeholder)
- Mean Relation Coverage: 0.00 (placeholder)
- Mean Expansion Factor: 0.0x (placeholder)

### Comparison

| Metric | Qdrant-only | Qdrant + Neo4j | Improvement |
|--------|-------------|----------------|-------------|
| Mean Recall@10 | 0.00 | 0.00 | +0.00 (0%) |
| Mean Relation Coverage | 0.00 | 0.00 | +0.00 (0%) |
| Latency (p50) | TBD | TBD | TBD |
| Latency (p95) | TBD | TBD | TBD |

## Analysis

### Expected Benefits of Graph Expansion

Based on the ontology structure and retrieval patterns, we expect:

1. **Improved recall for hierarchical queries**: Graph expansion can traverse subClassOf relationships to find related entities that vector search might miss.

2. **Better relation coverage**: Neo4j graph traversal explicitly follows relationships, ensuring we capture the relational structure of the ontology.

3. **Context enrichment**: 2-hop expansion provides additional context about how entities relate to each other, improving the quality of retrieved context.

### Expected Trade-offs

1. **Increased latency**: Graph expansion adds Neo4j query time (expected: 10-50ms per query)
2. **More results to process**: Expansion increases the number of entities to rank and format
3. **Potential noise**: Irrelevant entities may be included if the graph structure is dense

### Cost Justification

**Neo4j operational costs:**
- Container resources: ~512MB RAM, ~1 CPU core
- Storage: Depends on ontology size (estimated: 100MB-1GB for typical legal ontologies)
- Maintenance: Backup, monitoring, updates

**Quality improvement required to justify costs:**
- Minimum 10% improvement in Recall@10
- Minimum 20% improvement in Relation Coverage
- Acceptable latency increase: <100ms (p95)

## Next Steps

1. **Complete evaluation set**: Expand from 10 draft queries to 30-50 confirmed queries with ground truth
2. **Run actual evaluation**: Execute evaluation runner with real ontology data
3. **Measure latency**: Add latency metrics to evaluation runner
4. **Iterate on expansion strategy**: Adjust hop count and predicate filters based on results
5. **Consider reranker**: If quality is still insufficient, implement cross-encoder reranker (per ADR 0007)

## Conclusion

This report template demonstrates the methodology for comparing retrieval approaches. Actual results will be populated once:
- Evaluation set is finalized (30-50 queries with ground truth)
- Real ontology data is ingested
- Evaluation runner is executed with actual data

The comparison will provide data-driven justification for the Neo4j investment and inform decisions about retrieval strategy optimization.

---

**Status**: Template created, awaiting evaluation data
**Owner**: Legal RAG team
**Last updated**: 2026-12-12
