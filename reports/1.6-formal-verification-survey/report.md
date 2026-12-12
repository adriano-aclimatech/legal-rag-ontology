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
- Pipeline: statute formalization → dual fact/statute extraction → solver-centric adjudication
- Uses Z3 for Chinese Criminal Law, surpasses GPT-o4-mini, DeepSeek-V3, Claude 4
- **Key insight**: LLMs extract rules, Z3 verifies logical consistency

**ContractCheck** — Springer 2025
- Automated consistency analysis for legal contracts (share purchase agreements)
- Translates contracts to first-order logic, checks with Z3
- Returns satisfying models or unsatisfiability cores (conflicting clauses)
- **Key insight**: Ontology + Z3 for contract validation, production-ready

**Neuro-Symbolic Framework (FAccT 2026)**
- OWL ontologies + Z3/SMT formal verification + LLM reasoning
- 97.7% accuracy against judicial rulings for CalFresh eligibility
- **Key insight**: OWL + Z3 is a proven combination for legal reasoning

**Neuro-Symbolic Compliance** — GitHub shiayongshen
- LLM-assisted pipeline: statute parsing → Z3 validation → structured output
- 10-step pipeline with Z3 for formal validation and satisfiability checking
- **Key insight**: LLM + Z3 pipeline is a working pattern

**Deo-SMT** — Springer 2025
- SMT-based deontic reasoning for Åqvist logics using Z3
- Validity checking and countermodel generation
- **Key insight**: Z3 handles deontic logic (obligations, permissions, prohibitions)

**ODRL-UFO-L Grounding** — FOIS 2026
- UFO + ODRL mechanized reasoning with Z3 automation
- 39/39 problems pass with Z3, Vampire, E provers
- **Key insight**: Z3 integrates with ontological frameworks

### SHACL-based systems (ready now)

**NL2SHACL-Bench** — arxiv 2608.07530
- Benchmark for natural language to SHACL translation
- LLMs achieve high syntactic validity but struggle with complex patterns
- **Key insight**: LLMs can generate SHACL shapes, but need validation

**PolicyKG** — arxiv 2608.09028
- LLM pipeline translating institutional policies to SHACL
- 86.9% deontic-type classification accuracy, F1 = .866 on SHACL correctness
- **Key insight**: NL → SHACL is feasible at scale

**OntoCast** — growgraph.github.io
- SHACL validation with LLM repair loop
- Extracts facts, validates against shapes, repairs violations
- **Key insight**: SHACL + LLM repair is a working pattern

**xpSHACL** — arxiv 2507.08432
- Explainable SHACL validation using RAG + LLMs
- Justification trees + natural language explanations
- **Key insight**: SHACL violations can be explained to humans

**DataSense: SHACL validates shapes, not vocabulary**
- SHACL catches structural violations but not vocabulary hallucinations
- Need closed-world companion to catch fabricated terms
- **Key insight**: SHACL is necessary but not sufficient; need vocabulary check

### Lean-based systems (research-grade, not production-ready)

**LegalLean** — GitHub edu-ap/legal-lean, March 2026
- Lean 4 framework for verified legal reasoning
- `FormalisationBoundary` type encodes Hart's open texture
- 87 verified theorems, 4 case studies
- **Limitation**: Uses custom IR, not OWL directly

**MetaPCR-LLM** — arxiv 2609.0849
- Proof-carrying reasoning across heterogeneous logics
- Each step certified by appropriate validator (SMT, Lean, probabilistic, etc.)
- **Key insight**: Heterogeneous validation is the right architecture

**Proof-Carrying Certificates for LLM Pipelines** — arxiv 2605.16407
- Lean 4 trust-boundary architecture for LLM pipelines
- Certificate validity = kernel type-check + axiom audit
- **Key insight**: Trust boundary between probabilistic ML and deterministic verification

**FOL-Proof** — arxiv 2611.33078
- Validates LLM FOL translations using SMT solver
- Deterministic semantic analysis → SMT equivalence check
- **Key insight**: SMT can validate LLM translations

**PCAA (Proof-Carrying Agent Actions)** — Nature 2026
- Typed Action Certificates for LLM agent actions
- Checker validates reasoning status before execution
- **Key insight**: Proof-carrying architecture for agent actions

**Open Ontologies** — GitHub fabio-rovai
- Rust platform with Lean 4 proof-carrying inference
- OWL reasoning + SHACL validation + proof certificates
- **Key insight**: OWL + SHACL + Lean is a working combination

## (b) What each tool does (and doesn't do)

### SHACL (Layer 1 — structural validation)

**Does:**
- Cardinality constraints (minCount, maxCount)
- Datatype validation (string, integer, date)
- Value range constraints (pattern, minInclusive, maxInclusive)
- Class membership (sh:class)
- Property existence (sh:path)

**Doesn't:**
- Conditional type constraints ("if type is X, then field must be Y")
- Cross-field validation ("field A must match field B")
- Vocabulary hallucination detection (fabricated terms pass if no shape targets them)
- Logical consistency checking

**Example it catches:**
```turtle
# SHACL shape requires Person to have name
:PersonShape sh:property [ sh:path :name ; sh:minCount 1 ] .

# This fails: Person without name
:alice a :Person .  # VIOLATION: missing name
```

**Example it misses:**
```turtle
# SHACL can't express: "if type is Organization, identifier must be CNPJ"
# It can only check: "identifier exists" and "type exists"
:inss a :Organization ;
    :identifier "12345678901" .  # PASSES SHACL (identifier exists)
                                 # BUT should fail (Organization needs CNPJ, not CPF)
```

### Z3/SMT (Layer 2 — logical validation)

**Does:**
- First-order logic constraints
- Satisfiability checking (is this set of constraints consistent?)
- Model generation (show me a valid assignment)
- Unsatisfiability cores (show me which constraints conflict)
- Arithmetic constraints (linear real arithmetic, integers)
- String constraints (length, pattern)

**Doesn't:**
- Dependent types (type depends on value)
- Higher-order logic (quantifying over predicates)
- Proof certificates (doesn't produce machine-checkable proofs)

**Example it catches:**
```python
# Z3 can check: "if type is Organization, identifier length must be 14"
entity_type = String('entity_type')
identifier = String('identifier')

solver.add(
    Implies(entity_type == "Organization", Length(identifier) == 14),
    Implies(entity_type == "Person", Length(identifier) == 11)
)

# This fails: Organization with 11-digit identifier
solver.add(entity_type == "Organization", Length(identifier) == 11)
assert solver.check() == unsat  # UNSAT: constraints conflict
```

**Example it misses:**
```python
# Z3 can't express: "the type of identifier depends on entity_type"
# It can check constraints, but types are static
# Can't say: "if entity_type is Organization, then identifier has type CNPJ"
```

### Lean (Layer 3 — dependent type validation)

**Does:**
- Dependent types (type depends on value)
- Proof certificates (machine-checkable proofs of correctness)
- Higher-order logic
- Compile-time validation (errors caught before runtime)

**Doesn't:**
- Autoformalization (can't translate NL to Lean automatically)
- Scalability (proofs can be slow for large constraint sets)
- Ease of use (requires Lean expertise)

**Example it catches (that Z3 can't):**
```lean
-- Dependent type: identifier type depends on entity type
inductive Entity where
  | person (cpf : Fin 11)           -- CPF is 11 digits
  | organization (cnpj : Fin 14)    -- CNPJ is 14 digits

-- This compiles:
let inss := Entity.organization 12345678901234

-- This fails to compile:
let inss := Entity.organization 12345678901  -- TYPE ERROR: wrong size

-- This fails to compile:
let cpf := inss.cpf  -- TYPE ERROR: organizations don't have CPF
```

The type system *itself* enforces the constraint. You can't even construct an invalid entity.

## (c) The modular architecture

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
    - Status: BUILD NEXT
    ↓
Layer 3: Lean validation (dependent types) [OPTIONAL]
    - Validates: type-theoretic constraints, proof certificates
    - Catches: dependent type errors, compile-time validation
    - Status: ADD WHEN NEEDED
    ↓
Validated output
```

**Key architectural decisions:**

1. **Each layer is independent** — can be added/removed without breaking others
2. **Clear interfaces between layers** — Layer 1→2: RDF graph → Z3 constraints; Layer 2→3: Z3 model → Lean types
3. **Start with what's ready** — SHACL (done) + Z3 (ready now)
4. **Add Lean when needed** — only if we identify enough dependent type constraints to justify it

**The interface between Layer 2 and Layer 3:**

This is the key architectural decision. We need to define:
- How Z3 output feeds into Lean
- What the Lean types look like
- How proof certificates are generated and checked

This can be designed now, even if Lean is added later.

## (d) Recommendation

### Build Layer 2 (Z3) now

**Why:**
- Z3 is production-ready for legal reasoning (L4M, ContractCheck, Neuro-Symbolic Framework)
- Solves real problems (conditional constraints, logical consistency)
- Doesn't block Lean later
- Integrates with OWL ontologies

**What to build:**
- Z3 constraint generator: OWL ontology → Z3 constraints
- Z3 validator: validate LLM outputs against Z3 constraints
- Interface: RDF graph → Z3 constraints → validation result

**Effort:** 1-2 weeks

### Add Layer 3 (Lean) when needed

**Why:**
- Only if we identify enough dependent type constraints
- Requires Lean expertise
- More complex than Z3

**When to add:**
- After Layer 2 is working
- After we identify specific constraints that require dependent types
- Example: "if entity_type is Organization, then identifier has type CNPJ" (not just "length is 14")

**What to build:**
- Lean type definitions: OWL ontology → Lean types
- Lean validator: validate LLM outputs against Lean types
- Proof certificates: machine-checkable proofs of correctness

**Effort:** 2-4 weeks (if needed)

### Do NOT wait

The "wait 6-12 months for OWL → Lean" was wrong. Z3 is ready now. The modular architecture lets us add Lean later without rewriting.

## (e) Open Decision

**OD-7**: Formal verification architecture — modular layered approach.
- Layer 1 (SHACL): DONE
- Layer 2 (Z3): BUILD NOW
- Layer 3 (Lean): ADD WHEN NEEDED

Decision: Build Z3 integration now, keep architecture modular for Lean migration.

## References

### Z3/SMT systems
- L4M: https://arxiv.org/html/2511.21033v1
- ContractCheck: https://link.springer.com/10.1007/s10506-025-09456-8
- Neuro-Symbolic Framework (FAccT 2026): https://github.com/Allen-1242/FAccT_NeuroSymbolicFramework
- Neuro-Symbolic Compliance: https://github.com/shiayongshen/Neuro-symbolic-compliance
- Deo-SMT: https://link.springer.com/content/pdf/10.1007/978-3-032-32589-1_27
- ODRL-UFO-L: https://github.com/Daham-Mustaf/odrl-ufol-grounding

### SHACL systems
- NL2SHACL-Bench: https://arxiv.org/pdf/2608.07530
- PolicyKG: https://arxiv.org/html/2608.09028v1
- OntoCast: https://growgraph.github.io/ontocast/guides/validation
- xpSHACL: https://arxiv.org/html/2507.08432v1
- SHACL shapes not vocabulary: https://tesseractsemantics.com/research/shacl-shapes-not-vocabulary

### Lean systems (research)
- LegalLean: https://github.com/edu-ap/legal-lean
- MetaPCR-LLM: https://preprints.org/manuscript/202609.0849
- Proof-Carrying Certificates: https://arxiv.org/abs/2605.16407
- FOL-Proof: https://arxiv.org/html/2611.33078
- PCAA: https://nature.com/articles/s41598-026-74900-x_reference.pdf
- Open Ontologies: https://github.com/fabio-rovai/open-ontologies
