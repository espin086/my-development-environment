"""Turn probe answers into a report, and install outcomes into messages. Pure."""

from __future__ import annotations

from collections.abc import Callable, Sequence

from devenv.core.model import Check, Component, InstallResult, Probe, Report


def evaluate(
    components: Sequence[Component], present: Callable[[Probe], bool], *, macos: bool = True
) -> Report:
    """Ask ``present`` about every probe and collect the labels it answers False for."""
    checks = tuple(
        Check(component, tuple(p.label for p in component.probes if not present(p)))
        for component in components
    )
    return Report(checks, macos=macos)


def describe(component: Component, exit_code: int, after: Check) -> InstallResult:
    """Describe one script run. Success needs exit 0 and a passing check afterwards."""
    ids = (component.id,)
    if exit_code != 0:
        return InstallResult(
            False, f"{component.name}: the setup script failed (exit {exit_code}).", ids
        )
    if not after.ok:
        return InstallResult(
            False,
            f"{component.name}: the script finished, but the doctor still reports "
            f"{after.detail.lower()}.",
            ids,
        )
    return InstallResult(True, f"{component.name}: installed.", ids)


def combine(results: Sequence[InstallResult]) -> InstallResult:
    """Fold several runs into one result. No runs means nothing was missing."""
    if not results:
        return InstallResult(True, "Everything is already installed.")
    return InstallResult(
        all(r.ok for r in results),
        "\n".join(r.message for r in results),
        tuple(i for r in results for i in r.component_ids),
    )
