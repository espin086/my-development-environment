"""The pure core against known answers: statuses, ordering, messages."""

from __future__ import annotations

import pytest

from devenv.core.catalog import components
from devenv.core.doctor import combine, describe, evaluate
from devenv.core.model import Check, Component, InstallResult, Probe

A = Component(
    "a", "Alpha", "01-a.sh", (Probe("command", "one", "one"), Probe("path", "two", "/two"))
)
B = Component("b", "Beta", "02-b.sh", (Probe("command", "three", "three"),))


def _report(found: set[str], *, macos: bool = True):  # type: ignore[no-untyped-def]
    return evaluate((A, B), lambda probe: probe.label in found, macos=macos)


def test_everything_found_is_ok() -> None:
    report = _report({"one", "two", "three"})
    assert report.ok
    assert [c.status for c in report.checks] == ["ok", "ok"]
    assert report.next_missing is None
    assert report.summary == "2 of 2 components installed."


def test_some_probes_found_is_partial_and_none_is_missing() -> None:
    report = _report({"one"})
    assert [c.status for c in report.checks] == ["partial", "missing"]
    assert report.checks[0].missing == ("two",)
    assert report.checks[0].detail == "Missing: two"
    assert report.checks[1].status_label == "✗ Missing"
    assert not report.ok


def test_next_missing_is_the_first_in_install_order() -> None:
    assert _report({"three"}).next_missing.component.id == "a"  # type: ignore[union-attr]
    assert _report({"one", "two"}).next_missing.component.id == "b"  # type: ignore[union-attr]


def test_summary_names_the_next_component_and_the_platform() -> None:
    assert _report({"one", "two"}).summary == "1 of 2 components installed. Next: Beta."
    assert _report(set(), macos=False).summary.endswith("Installs need macOS.")


def test_every_failing_line_carries_its_fix() -> None:
    report = _report({"one", "two"})
    text = report.to_text()
    assert "Fix: devenv install b" in text
    assert "Fix: devenv install a" not in text
    data = report.to_dict()
    assert data["ok"] is False
    assert data["components"][0]["fix"] is None  # type: ignore[index]
    assert data["components"][1] == {  # type: ignore[index]
        "id": "b",
        "name": "Beta",
        "status": "missing",
        "missing": ["three"],
        "fix": "devenv install b",
    }


def test_find_refuses_an_unknown_id_and_lists_the_known_ones() -> None:
    report = _report(set())
    assert report.find("b").component is B
    with pytest.raises(ValueError, match=r"unknown component 'zzz'\. Choose one of: a, b"):
        report.find("zzz")


def test_describe_needs_exit_zero_and_a_passing_check() -> None:
    assert describe(A, 0, Check(A, ())) == InstallResult(True, "Alpha: installed.", ("a",))
    failed = describe(A, 3, Check(A, ()))
    assert (failed.ok, failed.message) == (False, "Alpha: the setup script failed (exit 3).")
    still = describe(A, 0, Check(A, ("two",)))
    assert not still.ok
    assert "still reports missing: two" in still.message


def test_combine_folds_runs_and_treats_none_as_nothing_to_do() -> None:
    assert combine([]) == InstallResult(True, "Everything is already installed.")
    both = combine([InstallResult(True, "x", ("a",)), InstallResult(False, "y", ("b",))])
    assert both == InstallResult(False, "x\ny", ("a", "b"))


def test_the_catalog_builds_paths_from_the_two_roots() -> None:
    catalog = components("/home/me", "/repo")
    assert len({c.id for c in catalog}) == len(catalog) == 10
    dotfiles = next(c for c in catalog if c.id == "dotfiles")
    assert dotfiles.probes[0] == Probe("symlink", "~/.zshrc", "/home/me/.zshrc", "/repo/zsh/zshrc")
    assert all(c.probes for c in catalog)
