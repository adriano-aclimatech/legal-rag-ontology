"""Tests for the CLI environment bootstrap (.env loading)."""

import os
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

from legal_rag.cli import load_environment, main

_KEY = "LEGAL_RAG_TEST_SETTING"
_SHELL_VALUE = "shell" + "-wins"


def _patched_environ(monkeypatch: pytest.MonkeyPatch, initial: dict[str, str]) -> dict[str, str]:
    """Replace os.environ with an isolated dict for the duration of a test."""
    env: dict[str, str] = dict(initial)
    monkeypatch.setattr(os, "environ", env)
    return env


def test_load_environment_reads_dotenv_from_cwd(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A .env file in the current directory is loaded into the process environment."""
    (tmp_path / ".env").write_text(f"{_KEY}=from-dotenv\n", encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("legal_rag.cli.find_dotenv", lambda usecwd: str(tmp_path / ".env"))
    env = _patched_environ(monkeypatch, {})

    load_environment()

    assert env[_KEY] == "from-dotenv"


def test_load_environment_does_not_override_existing_vars(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Variables already exported in the shell win over the .env file."""
    (tmp_path / ".env").write_text(f"{_KEY}=from-dotenv\n", encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    env = _patched_environ(monkeypatch, {_KEY: _SHELL_VALUE})

    load_environment()

    assert env[_KEY] == _SHELL_VALUE


def test_load_environment_empty_dotfile_is_noop(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """An empty nearest dotfile adds nothing."""
    (tmp_path / ".env").write_text("", encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("legal_rag.cli.find_dotenv", lambda usecwd: str(tmp_path / ".env"))
    env = _patched_environ(monkeypatch, {})

    load_environment()

    assert env == {}


def test_load_environment_without_any_dotfile(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """When no dotfile is found at all, loading passes through without raising."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("legal_rag.cli.find_dotenv", lambda usecwd: "")
    env = _patched_environ(monkeypatch, {})

    load_environment()

    assert env == {}


def test_main_bootstraps_environment(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """main() runs the environment bootstrap before any command handling."""
    (tmp_path / ".env").write_text(f"{_KEY}=loaded\n", encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    _patched_environ(monkeypatch, {})

    with patch.object(sys, "argv", ["legal_rag"]):
        rc = main()

    assert os.environ[_KEY] == "loaded"
    assert rc == 1  # no subcommand → help printed, rc 1
