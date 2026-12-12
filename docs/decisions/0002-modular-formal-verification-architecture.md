---
title: Modular Layered Architecture for Formal Verification
date: 2026-12-12
status: accepted
deciders:
  - Adriano Lima
---

# Modular Layered Architecture for Formal Verification

## Context

The legal ontology RAG system needs to validate downstream reasoning (LLM-generated premises, queries) against the ontology's type system to prevent errors like treating organizations as persons (e.g., asking for CPF of INSS instead of CNPJ).

The 1.6-spike survey found:
- Z3/SMT is production-ready for legal reasoning (L4M, ContractCheck, Neuro-Symbolic Framework)
- SHACL validates structural constraints (already implemented in Task 2.5)
- Lean provides dependent types but is research-grade and requires manual coding
- OWL → Lean auto-translation is unsolved

The question: how do we architect formal verification to use the right tool for each validation layer?

## Decision

Adopt a **modular layered architecture** with three independent validation layers:

```
Ontology (OWL/RDF)
    ↓
Layer 1: SHACL validation (structural)
    - Validates: cardinality, datatype, value range, class membership
    - Catches: missing required fields, wrong datatypes, invalid values
    - Status: DONE (Task 2.5)
    ↓
Layer 2: Z3/SMT validation (logical)
    - Validates: first-order logic constraints, cross-field validation
    - Catches: conditional constraints, arithmetic constraints, logical consistency
    - Status: BUILD NOW (Tasks 6.1-6.2)
    ↓
Layer 3: Lean validation (dependent types) [OPTIONAL]
    - Validates: type-theoretic constraints, proof certificates
    - Catches: dependent type errors, compile-time validation
    - Status: ADD WHEN NEEDED (Tasks 6.3-6.4)
    ↓
Validated output
```

### Key Architectural Principles

1. **Each layer is independent** — can be added/removed without breaking others
2. **Clear interfaces between layers**:
   - Layer 1→2: RDF graph → Z3 constraints
   - Layer 2→3: Z3 model → Lean types
3. **Start with what's ready** — SHACL (done) + Z3 (ready now)
4. **Add Lean when needed** — only if we identify enough dependent type constraints to justify it

### Why Not Lean First?

- OWL → Lean auto-translation is unsolved
- Lean requires manual coding of types and proofs
- Z3 is production-ready and integrates with OWL ontologies
- Modular architecture allows adding Lean later without rewriting

### Why Not Just SHACL?

- SHACL validates structure but not logical constraints
- Can't express: "if entity_type is Organization, then identifier must be CNPJ"
- Can't detect vocabulary hallucinations (fabricated terms pass if no shape targets them)
- Z3 adds logical validation layer

## Consequences

### Positive

- **Incremental adoption**: Start with SHACL + Z3, add Lean only if needed
- **Tool specialization**: Each tool does what it does best
- **Migration path**: Architecture supports adding Lean later
- **Production-ready**: Z3 is proven in legal reasoning systems

### Negative

- **Complexity**: Multiple validation layers increase system complexity
- **Integration overhead**: Need to define and maintain interfaces between layers
- **Lean uncertainty**: May never need Lean, but architecture keeps the option open

### Neutral

- **Performance**: Each layer adds validation overhead (target: <20% total)
- **Maintenance**: Each layer needs separate maintenance and updates

## Implementation Plan

1. **Task 6.0**: Record this ADR (this document)
2. **Task 6.1**: Implement Z3 constraint generator and validator
3. **Task 6.2**: Integrate Z3 validation into query pipeline
4. **Task 6.3**: Evaluate if Lean is needed (identify dependent type constraints)
5. **Task 6.4**: Implement Lean integration (only if 6.3 decides it's needed)

## Related

- Task 1.6-spike: Formal verification feasibility survey
- Task 2.5: SHACL validation (Layer 1)
- OD-7: Formal verification architecture decision
