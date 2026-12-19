"""The local pre-check must run the same commands as CI, or it does not block anything."""

from pathlib import Path

from ci_check import COMMANDS


def test_pre_check_runs_every_ci_command() -> None:
    workflow = Path(".github/workflows/ci.yml").read_text(encoding="utf-8")
    ci_commands = [
        line.split("run: ", 1)[1].strip()
        for line in workflow.splitlines()
        if "run: uv run " in line
    ]
    rendered = ["uv run " + " ".join(command) for command in COMMANDS]
    assert rendered == ci_commands
