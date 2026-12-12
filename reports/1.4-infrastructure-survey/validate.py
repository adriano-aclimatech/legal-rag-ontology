#!/usr/bin/env python
"""Task 1.4 infrastructure validation script.

Validates that Neo4j and Qdrant are running and can be connected to.
Run this after starting the containers with: podman-compose up -d

Usage:
    uv run --with neo4j --with qdrant-client python reports/1.4-infrastructure-survey/validate.py
"""

import os
import sys

def validate_neo4j() -> bool:
    """Validate Neo4j connection."""
    try:
        from neo4j import GraphDatabase
        
        uri = os.environ.get("NEO4J_URI", "bolt://localhost:7687")
        user = os.environ.get("NEO4J_USER", "neo4j")
        password = os.environ.get("NEO4J_PASSWORD", "changeme")
        
        print(f"Connecting to Neo4j at {uri}...")
        driver = GraphDatabase.driver(uri, auth=(user, password))
        
        with driver.session() as session:
            result = session.run("RETURN 1 AS n")
            record = result.single()
            if record and record["n"] == 1:
                print("✓ Neo4j connection successful")
                return True
            else:
                print("✗ Neo4j query failed")
                return False
    except Exception as e:
        print(f"✗ Neo4j connection failed: {e}")
        return False


def validate_qdrant() -> bool:
    """Validate Qdrant connection."""
    try:
        from qdrant_client import QdrantClient
        
        url = os.environ.get("QDRANT_URL", "http://localhost:6333")
        
        print(f"Connecting to Qdrant at {url}...")
        client = QdrantClient(url=url)
        
        # Try to list collections
        collections = client.get_collections()
        print(f"✓ Qdrant connection successful ({len(collections.collections)} collections)")
        return True
    except Exception as e:
        print(f"✗ Qdrant connection failed: {e}")
        return False


def main() -> int:
    """Run all validations."""
    print("=" * 60)
    print("Infrastructure Validation (Task 1.4-spike)")
    print("=" * 60)
    print()
    
    neo4j_ok = validate_neo4j()
    print()
    qdrant_ok = validate_qdrant()
    print()
    
    print("=" * 60)
    if neo4j_ok and qdrant_ok:
        print("✓ All validations passed")
        print("=" * 60)
        return 0
    else:
        print("✗ Some validations failed")
        print("=" * 60)
        print()
        print("Troubleshooting:")
        print("1. Ensure containers are running: podman-compose up -d")
        print("2. Check container logs: podman-compose logs")
        print("3. Verify environment variables are set correctly")
        print("4. Check .env file exists and has correct values")
        return 1


if __name__ == "__main__":
    sys.exit(main())
