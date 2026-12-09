from pathlib import Path

from architecture_check import find_violations

PACKAGE_ROOT = Path(__file__).parent.parent / "src" / "legal_rag"


def write_module(root: Path, relative: str, source: str) -> None:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(source, encoding="utf-8")


def test_real_package_has_no_violations() -> None:
    assert find_violations(PACKAGE_ROOT) == []


def test_domain_importing_infrastructure_is_a_violation(tmp_path: Path) -> None:
    write_module(tmp_path, "domain/entity.py", "from legal_rag.infrastructure import store\n")

    violations = find_violations(tmp_path)

    assert len(violations) == 1
    assert "domain/entity.py" in violations[0]
    assert "legal_rag.infrastructure" in violations[0]


def test_application_importing_io_library_is_a_violation(tmp_path: Path) -> None:
    write_module(tmp_path, "application/ingest.py", "import rdflib\n")

    violations = find_violations(tmp_path)

    assert len(violations) == 1
    assert "application/ingest.py" in violations[0]
    assert "rdflib" in violations[0]


def test_infrastructure_may_import_io_libraries(tmp_path: Path) -> None:
    write_module(tmp_path, "infrastructure/parser.py", "from rdflib import Graph\n")
    write_module(tmp_path, "infrastructure/store.py", "from qdrant_client import QdrantClient\n")

    assert find_violations(tmp_path) == []


def test_relative_import_of_a_forbidden_layer_is_a_violation(tmp_path: Path) -> None:
    write_module(tmp_path, "application/ingest.py", "from ..infrastructure import store\n")
    write_module(tmp_path, "domain/entity.py", "from .. import infrastructure\n")

    violations = find_violations(tmp_path)

    assert len(violations) == 2
    assert any("application/ingest.py" in line for line in violations)
    assert any("domain/entity.py" in line for line in violations)


def test_relative_import_inside_the_same_layer_is_allowed(tmp_path: Path) -> None:
    write_module(tmp_path, "domain/entity.py", "from .rules import check\n")

    assert find_violations(tmp_path) == []
