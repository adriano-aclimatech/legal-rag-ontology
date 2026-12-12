# Task 1.6 Spike Report: Formal Verification Feasibility

Scope: Can we validate downstream reasoning (LLM premises, queries) against an OWL ontology's type system? This is a feasibility survey and architecture analysis.

## Executive Summary

**We can build this now.** The answer is not "wait for Lean to mature" — it's "use a modular layered architecture where each tool does what it does best."

- **Layer 1 (SHACL)**: Structural validation — DONE (Task 2.5)
- **Layer 2 (Z3/SMT)**: Logical constraint validation — READY NOW, build next
- **Layer 3 (Lean)**: Dependent type validation — OPTIONAL, add when needed

The architecture must be modular enough to add Lean later without rewriting. The interfaces between layers are the key architectural decision.

## (a) What exists (production-ready, 2024-2026)

### Z3/SMT-based systems (ready now)

**L4M (Legal Logic LLM)** — arxiv 2511.21033
- Combines adversarial LLM agents with Z3 SMT-solver-backed proofs
- Uses Z3 for Chinese Criminal Law, surpasses GPT-o4-mini, DeepSeek-V3, Claude 4

**ContractCheck** — Springer 2025
- Automated consistency analysis for legal contracts
- Translates contracts to first-order logic, checks with Z3

**Neuro-Symbolic Framework (FAccT 2026)**
- OWL ontologies + Z3/SMT formal verification + LLM reasoning
- 97.7% accuracy against judicial rulings

### SHACL-based systems (ready now)

**PolicyKG** — arxiv 2608.09028
- LLM pipeline translating institutional policies to SHACL
- 86.9% accuracy

### Lean-based systems (research-grade)

**LegalLean** — GitHub edu-ap/legal-lean
- Lean 4 framework for verified legal reasoning
- 87 verified theorems

**MetaPCR-LLM** — arxiv 2609.0849
- Proof-carrying reasoning across heterogeneous logics

## (b) What each tool does

### SHACL (Layer 1)
- Does: Cardinality, datatype, value range, class membership
- Doesn't: Conditional types, cross-field validation, vocabulary hallucination

### Z3/SMT (Layer 2)
- Does: First-order logic, satisfiability, unsatisfiability cores
- Doesn't: Dependent types, proof certificates

### Lean (Layer 3)
- Does: Dependent types, proof certificates, compile-time validation
- Doesn't: Autoformalization, scalability

## (c) Modular architecture

```
Ontology → Layer 1 (SHACL) → Layer 2 (Z3) → Layer 3 (Lean) [optional]
```

Each layer independent. Start with SHACL + Z3, add Lean when needed.

## (d) Recommendation

Build Z3 now. Add Lean when needed. Don't wait.

## (e) OD-7

Modular layered architecture. Layer 1 done. Layer 2 build now. Layer 3 add when needed.
