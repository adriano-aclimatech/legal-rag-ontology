"""Run the CI commands. A non-zero exit blocks the commit."""

import subprocess
import sys
from pathlib import Path

COMMANDS = (
    ("ruff", "check", "."),
    ("ruff", "format", "--check", "."),
    ("mypy",),
    ("pytest", "-q"),
)


def _executable(name: str) -> str:
    """Use the project venv so the check cannot rewrite uv.lock."""
    for folder in (Path(".venv/Scripts"), Path(".venv/bin")):
        for candidate in (folder / f"{name}.exe", folder / name):
            if candidate.exists():
                return str(candidate)
    return name


def main() -> int:
    """Run each CI command. Stop at the first failure."""
    for command in COMMANDS:
        argv = (_executable(command[0]), *command[1:])
        print(f"+ uv run {' '.join(command)}", flush=True)
        completed = subprocess.run(argv, check=False)
        if completed.returncode != 0:
            sys.stderr.write(f"pre-check failed: uv run {' '.join(command)}\n")
            return completed.returncode
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
