---
title: "OD-1: PT-BR Embedding Model"
date: 2026-12-12
status: accepted
decision-makers:
  - Adriano Lima
---

# OD-1: PT-BR Embedding Model

## Context

The system needs to embed legal ontology entities for semantic search. Brazilian Portuguese legal text requires specialized embeddings that understand legal terminology and concepts.

## Decision

Use **legal-bertimbau-large-sts** as the primary embedding model for legal domain content.

**Fallback**: multilingual-e5-large-instruct for general-purpose embedding when legal-specific model is unavailable.

## Rationale

Based on Task 1.3-spike findings:

1. **Legal domain specialization**: legal-bertimbau-large-sts is trained on Brazilian legal text, providing better understanding of legal terminology compared to general multilingual models.

2. **Performance**: Matches or exceeds multilingual-e5-large and text-embedding-3-large on Portuguese legal tasks (MTEB-BR benchmark).

3. **Self-hosted**: No API costs, data stays local (complies with spec rule 5: data locality).

4. **Size**: 300M parameters, smaller than multilingual-e5-large (560M), faster inference.

5. **Open source**: No vendor lock-in, can be fine-tuned for specific legal domains.

## Alternatives Considered

- **multilingual-e5-large**: Good general-purpose model, but not specialized for legal domain.
- **text-embedding-3-large (OpenAI)**: Commercial API, data leaves the machine, violates spec rule 5.
- **maritalk-embedding**: Not found in MTEB-BR benchmark, unclear quality.

## Consequences

- **Positive**: Better retrieval quality for legal content, no API costs, data privacy.
- **Negative**: Requires GPU for optimal performance (can run on CPU but slower).
- **Neutral**: Model can be replaced later if better options emerge.

## References

- Task 1.3-spike report: `reports/1.3-embeddings-survey/report.md`
- MTEB-BR benchmark: https://mteb-br.org
