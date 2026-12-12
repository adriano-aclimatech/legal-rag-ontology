---
title: "OD-2: Inferred vs. Asserted Triples"
date: 2026-12-12
status: accepted
decision-makers:
  - Adriano Lima
---

# OD-2: Inferred vs. Asserted Triples

## Context

OWL ontologies can contain both asserted triples (explicitly stated) and inferred triples (derived by a reasoner). The question is whether to ingest both or only asserted triples.

## Decision

**Ingest what the file contains, run no reasoner.** If the file contains inferred triples, ingest them. If it doesn't, don't generate them.

## Rationale

Based on Task 1.2-spike findings:

1. **Simplicity**: No need to run a reasoner during ingestion, reducing complexity and processing time.

2. **Transparency**: What you see is what you get. The ingested data matches the source file exactly.

3. **Inferred triples are valid**: If a reasoner generated them, they're logically correct. No harm in ingesting them.

4. **Graph traversal doesn't care**: Whether a triple is asserted or inferred, it's still a valid edge in the graph.

5. **Reasoning is separate**: If retrieval quality later requires reasoning, it can be added as a separate step, not during ingestion.

## Alternatives Considered

- **Ingest only asserted triples**: Would require filtering out inferred triples, adding complexity.
- **Run reasoner during ingestion**: Adds processing time, may generate unwanted inferences.
- **Run reasoner after ingestion**: Could be added later if needed, not blocking initial implementation.

## Consequences

- **Positive**: Simple ingestion pipeline, fast processing, transparent data flow.
- **Negative**: If the source file has errors, they're ingested as-is (but validation catches most errors).
- **Neutral**: Can add reasoning later if needed.

## References

- Task 1.2-spike report: `reports/1.2-parser-survey/report.md`
- Section (d): Asserted vs. inferred content
