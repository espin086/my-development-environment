"""The CLI prints what the public API returns and maps it to exit codes."""

from __future__ import annotations

import json

from typer.testing import CliRunner

from devenv import __version__
from devenv.cli.main import app
from tests.conftest import ALL, Machine

runner = CliRunner()


def test_version() -> None:
    result = runner.invoke(app, ["--version"])
    assert (result.exit_code, result.output.strip()) == (0, __version__)


def test_doctor_exits_one_and_prints_the_fix_when_something_is_missing(machine: Machine) -> None:
    machine.installed = set(ALL) - {"codex"}
    result = runner.invoke(app, ["doctor"])
    assert result.exit_code == 1
    assert "Fix: devenv install codex" in result.output
    assert "9 of 10 components installed. Next: Codex CLI." in result.output


def test_doctor_exits_zero_when_everything_is_installed(machine: Machine) -> None:
    machine.installed = set(ALL)
    result = runner.invoke(app, ["doctor"])
    assert result.exit_code == 0
    assert "Fix:" not in result.output


def test_doctor_json_is_machine_readable(machine: Machine) -> None:
    result = runner.invoke(app, ["doctor", "--format", "json"])
    data = json.loads(result.output)
    assert data["ok"] is False
    assert [c["id"] for c in data["components"]] == list(ALL)


def test_install_without_arguments_installs_the_next_missing(machine: Machine) -> None:
    machine.installed = {"homebrew"}
    result = runner.invoke(app, ["install"])
    assert result.exit_code == 0
    assert machine.ran == ["base-packages"]
    assert "Base packages: installed." in result.output


def test_install_one_component_by_id(machine: Machine) -> None:
    result = runner.invoke(app, ["install", "iterm2"])
    assert (result.exit_code, machine.ran) == (0, ["iterm2"])


def test_install_all_exits_one_when_a_script_fails(machine: Machine) -> None:
    machine.failing = {"homebrew"}
    result = runner.invoke(app, ["install", "--all"])
    assert result.exit_code == 1
    assert machine.ran == ["homebrew"]
    assert "the setup script failed" in result.output


def test_an_unknown_component_is_a_usage_error(machine: Machine) -> None:
    result = runner.invoke(app, ["install", "nope"])
    assert result.exit_code == 2
    assert "unknown component 'nope'" in result.output
    assert machine.ran == []
