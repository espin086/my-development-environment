"""The public functions against a fake machine."""

from __future__ import annotations

import pytest

from devenv import doctor, install, install_missing, install_next
from tests.conftest import ALL, Machine


def test_doctor_reports_every_component_in_install_order(machine: Machine) -> None:
    machine.installed = {"homebrew"}
    report = doctor()
    assert tuple(c.component.id for c in report.checks) == ALL
    assert report.next_missing.component.id == "base-packages"  # type: ignore[union-attr]


def test_install_runs_one_script_and_checks_again(machine: Machine) -> None:
    result = install("codex")
    assert machine.ran == ["codex"]
    assert (result.ok, result.message) == (True, "Codex CLI: installed.")
    assert doctor().find("codex").ok


def test_install_refuses_an_unknown_component_before_running_anything(machine: Machine) -> None:
    with pytest.raises(ValueError, match="unknown component"):
        install("nope")
    assert machine.ran == []


def test_install_next_takes_the_first_missing_component(machine: Machine) -> None:
    machine.installed = {"homebrew", "base-packages"}
    assert install_next().component_ids == ("python-tools",)
    assert machine.ran == ["python-tools"]


def test_install_next_with_nothing_missing_runs_nothing(machine: Machine) -> None:
    machine.installed = set(ALL)
    result = install_next(interactive=True)
    assert (result.ok, result.message) == (True, "Everything is already installed.")
    assert machine.ran == []
    assert machine.paused == 0


def test_install_missing_runs_every_missing_script_in_order(machine: Machine) -> None:
    machine.installed = {"homebrew", "claude"}
    result = install_missing()
    assert machine.ran == [c for c in ALL if c not in {"homebrew", "claude"}]
    assert result.ok
    assert doctor().ok


def test_install_missing_stops_at_the_first_failure(machine: Machine) -> None:
    machine.failing = {"base-packages"}
    result = install_missing()
    assert machine.ran == ["homebrew", "base-packages"]
    assert not result.ok
    assert result.message.splitlines() == [
        "Homebrew: installed.",
        "Base packages: the setup script failed (exit 1).",
    ]


def test_interactive_pauses_once_after_the_scripts(machine: Machine) -> None:
    install_missing(interactive=True)
    assert machine.paused == 1
    install("codex", interactive=True)
    assert machine.paused == 2
    install("codex")
    assert machine.paused == 2
