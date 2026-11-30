"""A fake machine: a set of installed component ids that fake setup scripts add to."""

from __future__ import annotations

from pathlib import Path

import pytest

from devenv import system
from devenv.core.model import Probe

LABEL_OWNER = {
    "brew": "homebrew",
    "codex": "codex",
    "claude": "claude",
}


class Machine:
    """Tracks which scripts ran and which probes pass."""

    def __init__(self) -> None:
        self.installed: set[str] = set()
        self.ran: list[str] = []
        self.failing: set[str] = set()
        self.paused = 0

    def present(self, probe: Probe) -> bool:
        return self.owner(probe) in self.installed

    def owner(self, probe: Probe) -> str:
        from devenv.core.catalog import components

        for component in components(str(system.home()), str(system.repo_root())):
            if probe in component.probes:
                return component.id
        raise AssertionError(probe)

    def run_script(self, script: Path) -> int:
        from devenv.core.catalog import components

        component = next(
            c
            for c in components(str(system.home()), str(system.repo_root()))
            if c.script == script.name
        )
        self.ran.append(component.id)
        if component.id in self.failing:
            return 1
        self.installed.add(component.id)
        return 0

    def pause(self) -> None:
        self.paused += 1


@pytest.fixture
def machine(monkeypatch: pytest.MonkeyPatch) -> Machine:
    fake = Machine()
    monkeypatch.setattr(system, "present", fake.present)
    monkeypatch.setattr(system, "run_script", fake.run_script)
    monkeypatch.setattr(system, "pause", fake.pause)
    monkeypatch.setattr(system, "is_macos", lambda: True)
    return fake


ALL = (
    "homebrew",
    "base-packages",
    "python-tools",
    "oh-my-zsh",
    "zsh-plugins",
    "codex",
    "claude",
    "dotfiles",
    "tmux-plugins",
    "iterm2",
)
