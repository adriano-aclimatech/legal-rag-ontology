# Task 6.3: Layer 3 Decision — Do We Need Lean?

## Question

Do we need dependent types (Lean) for validating LLM reasoning against the ontology, or is Z3 (Layer 2) sufficient?

## Analysis

### What Lean Provides (That Z3 Doesn't)

1. **Dependent types**: Types that depend on values
   - Example: "If entity_type is Organization, then identifier must be CNPJ (14 digits), not CPF (11 digits)"
   - Z3 can express this as a constraint, but Lean enforces it at the type level

2. **Proof certificates**: Machine-checkable proofs of correctness
   - Lean can generate proofs that reasoning is valid
   - Z3 can check satisfiability but doesn't produce proofs

3. **Compile-time validation**: Errors caught before runtime
   - Lean catches type errors during compilation
   - Z3 checks are runtime

### What We Actually Need

Looking at the legal ontology use case:

1. **Type correctness**: "INSS is an Organization, not a Person"
   - **Z3 can handle this**: `entity_type(INSS) = Organization → identifier_format(INSS) = CNPJ`
   - **Lean advantage**: Catch at compile time, but we're validating LLM output at runtime anyway

2. **Logical validity**: "If A implies B, and B implies C, then A implies C"
   - **Z3 handles this well**: First-order logic is Z3's strength
   - **Lean advantage**: None for this use case

3. **Completeness**: "Did the LLM check all required conditions?"
   - **Z3 can handle this**: Enumerate required checks as constraints
   - **Lean advantage**: None for this use case

4. **Consistency**: "Are the LLM's premises contradictory?"
   - **Z3 handles this well**: Satisfiability checking
   - **Lean advantage**: None for this use case

### The Real Question

Do we have enough **dependent type constraints** to justify the complexity of Lean?

**Dependent type constraints** are constraints where the *type* of something depends on its *value*. Examples:
- "A Document issuedBy an Organization must have a CNPJ field"
- "A Person bornBefore 1900 cannot have a digitalSignature"
- "A Law enactedBy FederalGovernment appliesTo AllStates"

**For the legal ontology RAG system:**
- Most constraints are **logical** (if-then rules), not **type-dependent**
- The ontology already encodes type information (entity_type, kinds)
- Z3 can express all the constraints we need

### Cost-Benefit Analysis

**Lean:**
- **Benefits**: Compile-time type safety, proof certificates
- **Costs**: 
  - Requires manual Lean coding (no auto-translation from OWL)
  - Steep learning curve
  - Slower development
  - Overkill for our use case

**Z3:**
- **Benefits**: 
  - Production-ready for legal reasoning
  - Handles all our constraint types
  - Well-documented, widely used
  - Fast satisfiability checking
- **Costs**: 
  - Runtime checking (not compile-time)
  - No proof certificates (but we don't need them)

## Decision

**No, we don't need Lean.** Z3 (Layer 2) is sufficient for our use case.

**Rationale:**
1. Our constraints are mostly logical, not type-dependent
2. Z3 handles all the validation we need
3. Lean adds complexity without proportional benefit
4. We can always add Lean later if we identify specific use cases that require dependent types

## Recommendation

**Close Layer 3** and focus on implementing and validating Layer 2 (Z3).

If we later identify specific constraints that require dependent types (e.g., complex type-dependent validation rules), we can revisit this decision and add Lean as Layer 3.

## Next Steps

1. Mark Task 6.3 as DONE
2. Close Task 6.4 (Lean integration) as NOT_NEEDED
3. Focus on Task 6.2 (Z3 integration with query pipeline)
