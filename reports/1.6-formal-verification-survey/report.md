# Task 1.6 Spike Report: Formal Verification Feasibility

Scope: Can Lean 4 or Z3 validate downstream reasoning (LLM premises, queries) against an OWL ontology's type system? This is a feasibility survey, not an implementation.

## (a) What exists

### LegalLean (edu-ap/legal-lean, March 2026, MIT)
- **What**: Lean 4 framework for verified legal reasoning
- **Architecture**: English → Legal Semantic IR → Lean 4 → proof obligations
- **Key types**: `FormalisationBoundary` (Hart's open texture as first-class type), `RequiresHumanDetermination`, `DefeasiblyHolds`, `LegalRule`
- **Case studies**: US tax (IRC §163(h)), O-1 visa, Australian telecom code
- **Status**: 87 verified theorems, targeting RuleML+RR 2026 / JURIX 2026
- **Limitation**: Uses custom IR, not OWL ontologies directly. Bridging OWL → Lean is unsolved.

### L4M Framework (2026)
- **What**: Combines adversarial LLM agents with Z3 SMT-solver-backed proofs
- **Pipeline**: Statute formalization → dual fact/statute extraction → solver-centric adjudication
- **Uses**: Z3 (not Lean), more mature for legal
- **Result**: Surpasses GPT-o4-mini, DeepSeek-V3, Claude 4 on legal benchmarks
- **Limitation**: Closed architecture, not open source

### Yale Prototype (2026)
- **What**: Z3 theorem prover + LLMs for legal reasoning
- **Approach**: LLM translates legal text to first-order logic, Z3 checks it
- **Key insight**: "LLMs aren't good at reasoning, but they are very good at translation between languages"
- **Limitation**: First-order logic only, no dependent types

### Proof-Carrying Neuro-Symbolic Method (2026)
- **What**: LLM restricted to extraction, deterministic symbolic engine computes conclusions
- **Result**: 86.7% accuracy vs 75.8% for direct LLM (statistically significant)
- **Uses**: Defeasible logic compiled into Dung-style argumentation frameworks
- **Limitation**: 86.7% accuracy means 13.3% of premises are still wrong

### ARc (AWS, commercial, 2026)
- **What**: Automated Reasoning checks — LLM formalizes policies, SMT solver validates
- **Result**: 99%+ soundness, near-zero false positive rate
- **Limitation**: Closed source, commercial product

### LogicTrack (2026)
- **What**: Audits reasoning trajectories by auto-formalizing each step and verifying with theorem provers
- **Approach**: Step-wise verification during reasoning, not post-hoc
- **Limitation**: Research prototype, not production-ready

### Frontiers in AI Paper: "Modeling legal ontologies with a validation based LLM pipeline" (2026)
- **What**: LLM generates OWL fragments from legal norms, validates with syntax → SHACL → HermiT → competency questions → OOPS!
- **Result**: Validation layers detect distinct errors, feedback helps correct structural issues
- **Relevance**: This is exactly the layered validation approach we're implementing in Tasks 2.0 and 2.5

## (b) OWL → Lean/Z3 Translation Feasibility

### What can be translated
- **Classes** → Lean inductive types or Z3 sort declarations
- **Properties** → Lean functions or Z3 uninterpreted functions
- **Restrictions** (someValuesFrom, allValuesFrom, hasValue) → Lean propositions or Z3 constraints
- **Disjointness** → Lean `Disjoint` typeclass or Z3 `distinct` constraints
- **Cardinality** → Lean `Fin` types or Z3 integer constraints

### What cannot be translated (or is hard)
- **Open texture**: Vague legal concepts ("reasonable", "substantial") cannot be formally defined without losing meaning. LegalLean handles this with `FormalisationBoundary` type.
- **Defeasibility**: Legal rules can be overridden by exceptions. Requires non-monotonic logic, which Lean doesn't natively support (needs custom encoding).
- **Cross-references**: Legal texts reference other laws, articles, sections. Requires a knowledge graph, not just types.
- **Temporal reasoning**: Laws change over time. Requires temporal logic, which adds complexity.

### The hard problem: Autoformalization
Translating natural language to formal logic is where accuracy drops:
- **LegalLean**: Doesn't autoformalize — requires human to write Lean code
- **L4M / Yale**: 86-90% accuracy on autoformalization
- **ARc**: 99%+ but uses redundant formalization (k LLMs, compare results)

**Key finding**: The bottleneck is not verification (Lean/Z3 are deterministic and correct). The bottleneck is autoformalization (getting the LLM to translate NL to formal logic correctly).

## (c) What Can Be Validated

### Type correctness
- **Example**: "Give me the CPF of INSS" fails because INSS is an Organization, Organizations have CNPJ not CPF
- **How**: Dependent types in Lean or sort constraints in Z3
- **Feasibility**: High, if the ontology encodes the type system correctly

### Logical validity
- **Example**: If thesis requires checks A, B, C, and the LLM generates premises that check A and B but not C, the validator catches the missing check
- **How**: Lean proofs or Z3 satisfiability checking
- **Feasibility**: High, if the requirements are formally specified

### Completeness
- **Example**: For "unrecognized discount" thesis, the system must verify: (1) discount exists, (2) discount was not authorized, (3) amount matches, (4) beneficiary identity
- **How**: Lean typeclass instances or Z3 constraints that enumerate required checks
- **Feasibility**: Medium, requires encoding the legal requirements formally

### Consistency
- **Example**: LLM generates premises that contradict each other (e.g., "person is employed" and "person is retired")
- **How**: Lean proof of contradiction or Z3 unsatisfiability
- **Feasibility**: High

## (d) What Cannot Be Validated

### Semantic correctness
- **Example**: Whether the ontology correctly represents Brazilian law
- **Why**: This is a legal/semantic question, not a formal one. The validator can check internal consistency, but not whether the model matches reality.
- **Mitigation**: Human review of the ontology, competency questions

### Domain-specific rules
- **Example**: Brazilian bureaucratic requirements (specific document formats, specific entity types)
- **Why**: These are domain knowledge, not formal logic. They must be encoded in the ontology, not the validator.
- **Mitigation**: The ontology encodes domain rules; the validator checks reasoning against the ontology

### Open-textured concepts
- **Example**: "Reasonable time", "substantial evidence", "good faith"
- **Why**: These concepts are deliberately vague in law. Formalizing them loses their legal meaning.
- **Mitigation**: LegalLean's `FormalisationBoundary` type marks where human judgment is required

## (e) Recommendation

### Build: No (not yet)
The formal verification layer (Phase 6) is **research-grade, not production-ready**. The key blockers:

1. **OWL → Lean translation is unsolved**. LegalLean uses a custom IR, not OWL. Bridging the gap requires significant research.
2. **Autoformalization accuracy is 86-90%**, not 99%+. The validator will catch type errors, but 10-14% of premises will still be wrong (just with explicit error messages instead of silent hallucinations).
3. **Brazilian law is untested**. All existing work is on US/UK/Australian law. Brazilian legal reasoning is complex and domain-specific.
4. **Portuguese NLP is harder than English**. Most legal AI research is in English. PT-BR adds another layer of complexity.

### Defer: Yes
The validation layers we're already building (Tasks 2.0 and 2.5) provide immediate value:
- **Task 2.0**: OWL reasoner validates the ontology itself (consistency, satisfiability)
- **Task 2.5**: SHACL validates extracted data against ontology constraints

These are generic, work for any OWL file, and don't require formal verification research.

### Drop: No (keep as future work)
Formal verification is the right long-term solution for the legal application, but it's a separate research project, not part of the generic RAG system.

### Concrete next steps
1. **Complete Tasks 2.0 and 2.5** (OWL reasoner + SHACL validation) — these are buildable now
2. **Monitor LegalLean and related research** — the field is moving fast (2024-2026 papers)
3. **Revisit Phase 6 in 6-12 months** — when OWL → Lean translation is more mature
4. **If the legal application becomes a separate project**, formal verification can be a research component there, not part of the generic RAG

### Open Decision
**OD-7**: Formal verification — defer to future work. Phase 6 tasks (6.0-6.3) remain in Plans.md but are not scheduled. Revisit after Tasks 2.0 and 2.5 are complete and the legal application requirements are clearer.

## References

- LegalLean: https://github.com/edu-ap/legal-lean
- LegalLean paper: https://legal-lean.aguilar-pelaez.co.uk/paper.html
- L4M framework: https://arxiv.org/html/2511.21033v1
- Yale prototype: https://yaledailynews.com/articles/law-professors-develop-prototype-for-ai-model-to-provide-legal-advice
- Proof-carrying neuro-symbolic: https://doi.org/10.3390/bdcc10090295
- ARc (AWS): https://link.springer.com/chapter/10.1007/978-3-032-32526-6_28
- LogicTrack: https://arxiv.org/html/2609.21492
- Frontiers paper: https://www.frontiersin.org/journals/artificial-intelligence/articles/10.3389/frai.2026.1931148/full
- Legal Ontologies Foundry: https://legal-ontologies-foundry.github.io/sop/tools
