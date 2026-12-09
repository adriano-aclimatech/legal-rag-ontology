"""Import-rule checker for the layered architecture in guides/architecture.md."""

import ast
from pathlib import Path

PACKAGE = "legal_rag"

# Third-party libraries that perform I/O; only the infrastructure layer may import them.
IO_LIBRARIES = {"rdflib", "neo4j", "qdrant_client", "sentence_transformers", "openai", "httpx"}

# Layers a module in each layer may import from inside the project.
ALLOWED_PROJECT_LAYERS: dict[str, set[str]] = {
    "domain": {"domain"},
    "application": {"domain", "application"},
    "infrastructure": {"domain", "application", "infrastructure"},
}


def _layer_of(root: Path, file: Path) -> str | None:
    """Return the layer a file belongs to, or None for entry points at the package root."""
    parts = file.relative_to(root).parts
    if len(parts) > 1 and parts[0] in ALLOWED_PROJECT_LAYERS:
        return parts[0]
    return None


def _imported_modules(root: Path, file: Path) -> list[str]:
    """List the absolute module names a file imports, resolving relative imports."""
    package_parts = [PACKAGE, *file.relative_to(root).parent.parts]
    tree = ast.parse(file.read_text(encoding="utf-8"))
    modules: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            if node.level == 0:
                if node.module is not None:
                    modules.append(node.module)
                continue
            base = package_parts[: len(package_parts) - (node.level - 1)]
            if node.module is not None:
                modules.append(".".join([*base, node.module]))
            else:
                modules.extend(".".join([*base, alias.name]) for alias in node.names)
    return modules


def find_violations(root: Path) -> list[str]:
    """Scan every module under ``root`` and describe each import that breaks the rules.

    Args:
        root: Directory of the ``legal_rag`` package (or a copy of its layout).

    Returns:
        One human-readable line per violation; empty when the architecture is respected.
    """
    violations: list[str] = []
    for file in sorted(root.rglob("*.py")):
        layer = _layer_of(root, file)
        if layer is None:
            continue
        for module in _imported_modules(root, file):
            segments = module.split(".")
            relative = file.relative_to(root).as_posix()
            if segments[0] in IO_LIBRARIES and layer != "infrastructure":
                violations.append(f"{relative}: {layer} must not import {module}")
                continue
            if segments[0] != PACKAGE or len(segments) < 2:
                continue
            target = segments[1]
            if target in ALLOWED_PROJECT_LAYERS and target not in ALLOWED_PROJECT_LAYERS[layer]:
                violations.append(f"{relative}: {layer} must not import {module}")
    return violations
