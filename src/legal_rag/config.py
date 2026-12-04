"""Environment-based configuration. An entry-point module: it reads the environment only."""

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path


class ConfigError(Exception):
    """Raised when a required setting is missing or invalid."""


@dataclass(frozen=True)
class Settings:
    """Connection settings and input location for Neo4j, Qdrant and the ontology file."""

    neo4j_password: str
    neo4j_uri: str = "bolt://localhost:7687"
    neo4j_user: str = "neo4j"
    qdrant_url: str = "http://localhost:6333"
    ontology_file: Path | None = None

    @classmethod
    def from_env(cls, env: Mapping[str, str]) -> "Settings":
        """Build settings from environment variables.

        Args:
            env: Variable mapping, normally ``os.environ``.

        Returns:
            The settings, with defaults for every variable except ``NEO4J_PASSWORD``.

        Raises:
            ConfigError: If ``NEO4J_PASSWORD`` is missing or empty.
        """
        password = env.get("NEO4J_PASSWORD", "")
        if not password:
            raise ConfigError("NEO4J_PASSWORD is required and must not be empty")
        ontology_file = env.get("ONTOLOGY_FILE")
        return cls(
            neo4j_password=password,
            neo4j_uri=env.get("NEO4J_URI", cls.neo4j_uri),
            neo4j_user=env.get("NEO4J_USER", cls.neo4j_user),
            qdrant_url=env.get("QDRANT_URL", cls.qdrant_url),
            ontology_file=Path(ontology_file) if ontology_file else None,
        )
