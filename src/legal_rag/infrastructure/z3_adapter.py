"""Z3/SMT integration for logical validation of ontology constraints.

Generates Z3 constraints from OWL ontology entities and edges, then validates
LLM-generated reasoning against those constraints.

This is Layer 2 of the formal verification architecture (ADR 0002).
"""

from typing import Protocol

import z3  # type: ignore[import-untyped]

from legal_rag.domain.entities import Edge, OntologyEntity


class Z3Port(Protocol):
    """Port for Z3 validation operations."""

    def generate_constraints(self, entities: list[OntologyEntity], edges: list[Edge]) -> z3.Solver:
        """Generate Z3 constraints from entities and edges."""
        ...

    def validate_reasoning(
        self, solver: z3.Solver, premises: list[str], conclusion: str
    ) -> tuple[bool, str]:
        """Validate reasoning: does conclusion follow from premises?"""
        ...


class Z3Adapter:
    """Z3 adapter implementing the Z3Port."""

    def __init__(self) -> None:
        """Initialize the Z3 adapter."""
        self.solver = z3.Solver()

    def generate_constraints(self, entities: list[OntologyEntity], edges: list[Edge]) -> z3.Solver:
        """Generate Z3 constraints from entities and edges.

        Creates Z3 variables and constraints representing:
        - Entity types (class, individual, property)
        - Relationships between entities
        - Cardinality constraints
        - Deprecated entity flags

        Args:
            entities: List of ontology entities.
            edges: List of ontology edges.

        Returns:
            A Z3 solver with all constraints added.
        """
        solver = z3.Solver()

        # Create Z3 variables for each entity
        entity_vars: dict[str, z3.BoolRef] = {}
        for entity in entities:
            # Entity exists
            entity_var = z3.Bool(f"entity_{self._sanitize_uri(entity.uri)}")
            entity_vars[entity.uri] = entity_var
            solver.add(entity_var)  # Entity must exist

            # Entity kind constraints
            if "class" in entity.kinds:
                kind_var = z3.Bool(f"is_class_{self._sanitize_uri(entity.uri)}")
                solver.add(kind_var)
            if "individual" in entity.kinds:
                kind_var = z3.Bool(f"is_individual_{self._sanitize_uri(entity.uri)}")
                solver.add(kind_var)

            # Deprecated flag
            if entity.is_deprecated:
                dep_var = z3.Bool(f"deprecated_{self._sanitize_uri(entity.uri)}")
                solver.add(dep_var)

            # Cardinality constraints from entity
            for prop_uri, _kind, count in entity.constraints:
                card_var = z3.Int(f"card_{self._sanitize_uri(prop_uri)}")
                solver.add(card_var == count)

        # Create constraints for edges
        for edge in edges:
            if edge.source in entity_vars and edge.target in entity_vars:
                # Relationship exists
                rel_var = z3.Bool(
                    f"rel_{self._sanitize_uri(edge.source)}_{self._sanitize_uri(edge.predicate)}_{self._sanitize_uri(edge.target)}"
                )
                solver.add(rel_var)

                # Cardinality constraints
                if edge.kind == "qualified_cardinality" and edge.cardinality:
                    prop_uri, count = edge.cardinality
                    card_var = z3.Int(f"card_{self._sanitize_uri(prop_uri)}")
                    solver.add(card_var == count)

        return solver

    def validate_reasoning(
        self, solver: z3.Solver, premises: list[str], conclusion: str
    ) -> tuple[bool, str]:
        """Validate reasoning: does conclusion follow from premises?

        Uses Z3 to check if the conclusion is satisfiable given the premises
        and ontology constraints.

        Args:
            solver: Z3 solver with ontology constraints.
            premises: List of premise strings (Z3 expressions).
            conclusion: Conclusion string (Z3 expression).

        Returns:
            Tuple of (is_valid, explanation).
        """
        # Create a copy of the solver to avoid modifying the original
        check_solver = z3.Solver()
        check_solver.add(solver.assertions())

        # Add premises
        for premise in premises:
            try:
                prem_expr = z3.parse_smt2_string(f"(assert {premise})")
                check_solver.add(prem_expr)
            except Exception as e:
                return False, f"Failed to parse premise '{premise}': {e}"

        # Add negation of conclusion (to check for validity)
        try:
            concl_expr = z3.parse_smt2_string(f"(assert (not {conclusion}))")
            check_solver.add(concl_expr)
        except Exception as e:
            return False, f"Failed to parse conclusion '{conclusion}': {e}"

        # Check satisfiability
        result = check_solver.check()

        if result == z3.unsat:
            # Negation is unsatisfiable, so conclusion follows from premises
            return True, "Conclusion follows from premises (valid reasoning)"
        elif result == z3.sat:
            # Negation is satisfiable, so conclusion doesn't follow
            model = check_solver.model()
            return False, f"Conclusion does not follow from premises. Counterexample: {model}"
        else:
            return False, f"Z3 returned unknown: {result}"

    def _sanitize_uri(self, uri: str) -> str:
        """Sanitize URI for use as Z3 variable name.

        Replaces invalid characters with underscores.

        Args:
            uri: The URI to sanitize.

        Returns:
            Sanitized string safe for use as Z3 variable name.
        """
        # Replace common URI characters with underscores
        sanitized = uri.replace(":", "_").replace("/", "_").replace("#", "_")
        sanitized = sanitized.replace(".", "_").replace("-", "_")
        # Remove any remaining invalid characters
        sanitized = "".join(c if c.isalnum() or c == "_" else "_" for c in sanitized)
        return sanitized
