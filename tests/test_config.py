from pathlib import Path

import pytest

from legal_rag.config import ConfigError, Settings


def test_defaults_apply_when_only_the_required_variable_is_set() -> None:
    settings = Settings.from_env({"NEO4J_PASSWORD": "secret"})

    assert settings.neo4j_uri == "bolt://localhost:7687"
    assert settings.neo4j_user == "neo4j"
    assert settings.neo4j_password == "secret"
    assert settings.qdrant_url == "http://localhost:6333"
    assert settings.ontology_file is None


def test_variables_override_defaults() -> None:
    settings = Settings.from_env(
        {
            "NEO4J_URI": "bolt://db:7687",
            "NEO4J_USER": "admin",
            "NEO4J_PASSWORD": "secret",
            "QDRANT_URL": "http://vectors:6333",
            "ONTOLOGY_FILE": "data/onto.owl",
        }
    )

    assert settings.neo4j_uri == "bolt://db:7687"
    assert settings.neo4j_user == "admin"
    assert settings.qdrant_url == "http://vectors:6333"
    assert settings.ontology_file == Path("data/onto.owl")


def test_missing_password_names_the_variable() -> None:
    with pytest.raises(ConfigError, match="NEO4J_PASSWORD"):
        Settings.from_env({})


def test_empty_password_is_rejected() -> None:
    with pytest.raises(ConfigError, match="NEO4J_PASSWORD"):
        Settings.from_env({"NEO4J_PASSWORD": ""})
