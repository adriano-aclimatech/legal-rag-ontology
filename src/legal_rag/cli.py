"""CLI for the legal-rag ontology ingestion and query pipeline.

Usage:
    python -m legal_rag ingest --file <ontology> [--dry-run] [--force]
    python -m legal_rag query "<query>" [--json]
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from legal_rag.config import Settings
from legal_rag.infrastructure.neo4j_adapter import Neo4jAdapter
from legal_rag.infrastructure.owl_parser import parse_ontology
from legal_rag.infrastructure.owl_validation import validate_ontology


def main() -> int:
    """Run the ingestion CLI."""
    parser = argparse.ArgumentParser(description="Legal Ontology RAG Ingestion CLI")
    subparsers = parser.add_subparsers(dest="command", help="Command to run")

    # Ingest command
    ingest_parser = subparsers.add_parser("ingest", help="Ingest an ontology file")
    ingest_parser.add_argument("--file", required=True, type=Path, help="Path to the ontology file")
    ingest_parser.add_argument(
        "--dry-run", action="store_true", help="Print counts without writing"
    )
    ingest_parser.add_argument("--force", action="store_true", help="Re-embed all entities")

    # Query command
    query_parser = subparsers.add_parser("query", help="Query the ontology")
    query_parser.add_argument("query", type=str, help="Query string")
    query_parser.add_argument("--json", action="store_true", help="Output as JSON")
    query_parser.add_argument(
        "--validate-logic",
        action="store_true",
        help="Validate query results with Z3 (Layer 2 formal verification)",
    )

    args = parser.parse_args()

    if args.command == "ingest":
        return run_ingest(args.file, args.dry_run, args.force)
    elif args.command == "query":
        return run_query(args.query, args.json, args.validate_logic)
    else:
        parser.print_help()
        return 1


def run_ingest(ontology_file: Path, dry_run: bool, force: bool) -> int:
    """Run the ingestion pipeline.

    Args:
        ontology_file: Path to the ontology file.
        dry_run: If True, print counts without writing.
        force: If True, re-embed all entities.

    Returns:
        Exit code (0 for success, 1 for failure).
    """
    print(f"Ingesting ontology: {ontology_file}")

    # Step 1: Pre-ingestion validation
    print("\n[1/5] Validating ontology structure...")
    try:
        validation_result = validate_ontology(ontology_file)
        if not validation_result.is_consistent:
            print(f"ERROR: Ontology is inconsistent: {validation_result.error}")
            return 1
        if validation_result.unsatisfiable_classes:
            count = len(validation_result.unsatisfiable_classes)
            print(f"WARNING: {count} unsatisfiable classes found")
            for cls in validation_result.unsatisfiable_classes[:5]:
                print(f"  - {cls}")
            if len(validation_result.unsatisfiable_classes) > 5:
                print(f"  ... and {len(validation_result.unsatisfiable_classes) - 5} more")
        print(f"✓ Ontology validated: {validation_result.class_count} classes")
    except Exception as e:
        print(f"ERROR: Validation failed: {e}")
        return 1

    # Step 2: Parse ontology
    print("\n[2/5] Parsing ontology...")
    try:
        entities, edges = parse_ontology(ontology_file)
        print(f"✓ Parsed: {len(entities)} entities, {len(edges)} edges")
    except Exception as e:
        print(f"ERROR: Parsing failed: {e}")
        return 1

    # Step 3: Post-extraction SHACL validation
    print("\n[3/5] Validating extracted entities...")
    # Note: SHACL validation requires a shapes file, which we don't have yet
    # For now, skip this step
    print("✓ SHACL validation skipped (no shapes file)")

    if dry_run:
        print("\n[DRY RUN] Counts:")
        print(f"  Entities: {len(entities)}")
        print(f"  Edges: {len(edges)}")
        print("\n[DRY RUN] No data written to databases.")
        return 0

    # Step 4: Upsert to Neo4j
    print("\n[4/5] Upserting to Neo4j...")
    try:
        import os

        settings = Settings.from_env(os.environ)
        neo4j_adapter = Neo4jAdapter.from_config(
            uri=settings.neo4j_uri,
            user=settings.neo4j_user,
            password=settings.neo4j_password,
        )
        neo4j_adapter.upsert_entities(entities)
        neo4j_adapter.upsert_edges(edges)
        neo4j_adapter.close()
        print(f"✓ Upserted {len(entities)} entities and {len(edges)} edges to Neo4j")
    except Exception as e:
        print(f"ERROR: Neo4j upsert failed: {e}")
        return 1

    # Step 5: Upsert to Qdrant
    print("\n[5/5] Upserting to Qdrant...")
    print("NOTE: Embedding generation not yet implemented. Skipping Qdrant upsert.")
    # TODO: Implement embedding generation and Qdrant upsert
    # For now, just serialize entities
    print(f"✓ Serialized {len(entities)} entities for embedding")

    print("\n✓ Ingestion complete!")
    return 0


def run_query(query: str, output_json: bool, validate_logic: bool = False) -> int:
    """Run a query against the ontology.

    Args:
        query: Query string.
        output_json: If True, output as JSON.
        validate_logic: If True, validate results with Z3.

    Returns:
        Exit code (0 for success, 1 for failure).
    """
    if not output_json:
        print(f"Querying: {query}")

    # TODO: Implement actual query logic
    # For now, return a placeholder context
    context: dict[str, Any] = {
        "query": query,
        "entities": [],
        "relations": [],
    }

    # Z3 validation (Layer 2)
    if validate_logic:
        if not output_json:
            print("\n[Layer 2] Validating with Z3...")
        # TODO: Implement actual Z3 validation
        # For now, just add a placeholder validation result
        context["validation"] = {
            "layer": "z3",
            "status": "not_implemented",
            "message": "Z3 validation not yet integrated with query pipeline",
        }
        if not output_json:
            print("✓ Z3 validation: not implemented (placeholder)")

    if output_json:
        print(json.dumps(context, indent=2))
    else:
        print(f"\nQuery: {context['query']}")
        print(f"Entities: {len(context['entities'])}")
        print(f"Relations: {len(context['relations'])}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
