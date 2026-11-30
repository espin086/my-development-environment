"""The system layer against a temporary folder, and the catalog against the real scripts."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from devenv import system
from devenv.core.catalog import components
from devenv.core.model import Probe

ROOT = Path(__file__).resolve().parents[1]


def test_repo_root_is_this_checkout() -> None:
    assert system.repo_root() == ROOT


def test_repo_root_explains_itself_outside_a_checkout(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(system, "MARKER", Path("no") / "such-file")
    with pytest.raises(ValueError, match="cannot find the setup scripts"):
        system.repo_root()


def test_a_command_probe_looks_on_the_path() -> None:
    assert system.present(Probe("command", "bash", "bash"))
    assert not system.present(Probe("command", "nope", "no-such-program-xyz"))


def test_a_path_probe_needs_the_path_to_exist(tmp_path: Path) -> None:
    (tmp_path / "there").mkdir()
    assert system.present(Probe("path", "there", str(tmp_path / "there")))
    assert not system.present(Probe("path", "gone", str(tmp_path / "gone")))


def test_a_symlink_probe_needs_a_link_to_the_right_file(tmp_path: Path) -> None:
    source, other, link = tmp_path / "source", tmp_path / "other", tmp_path / "link"
    source.write_text("x")
    other.write_text("y")
    probe = Probe("symlink", "link", str(link), str(source))
    assert not system.present(probe)
    link.write_text("a plain file, not a link")
    assert not system.present(probe)
    link.unlink()
    link.symlink_to(other)
    assert not system.present(probe)
    link.unlink()
    link.symlink_to(source)
    assert system.present(probe)


def test_run_script_returns_the_exit_code(tmp_path: Path) -> None:
    script = tmp_path / "s.sh"
    script.write_text("exit 7\n")
    assert system.run_script(script) == 7


def test_pause_waits_for_enter(monkeypatch: pytest.MonkeyPatch) -> None:
    asked: list[str] = []
    monkeypatch.setattr("builtins.input", lambda prompt: asked.append(prompt) or "")
    system.pause()
    assert "Press Enter" in asked[0]


def test_every_component_has_its_script_and_setup_macos_runs_them_in_the_same_order() -> None:
    catalog = components("/home/me", str(ROOT))
    scripts = [c.script for c in catalog]
    assert all((ROOT / "scripts" / s).is_file() for s in scripts)
    listed = re.findall(r'"(\d\d-[\w-]+\.sh)"', (ROOT / "scripts" / "setup-macos.sh").read_text())
    assert scripts == listed


def test_every_linked_dotfile_exists_in_the_repo() -> None:
    sources = [
        p.source for c in components("/home/me", str(ROOT)) for p in c.probes if p.kind == "symlink"
    ]
    assert sources
    assert all(Path(s).is_file() for s in sources)
