"""The public functions: ask the machine, then let the pure core decide."""

from __future__ import annotations

from devenv import system
from devenv.core.catalog import components
from devenv.core.doctor import combine, describe, evaluate
from devenv.core.model import InstallResult, Report


def doctor() -> Report:
    """Check every component on this machine."""
    catalog = components(str(system.home()), str(system.repo_root()))
    return evaluate(catalog, system.present, macos=system.is_macos())


def _run(component_id: str) -> InstallResult:
    component = doctor().find(component_id).component
    code = system.run_script(system.repo_root() / "scripts" / component.script)
    return describe(component, code, doctor().find(component_id))


def _finish(result: InstallResult, interactive: bool) -> InstallResult:
    if interactive and result.component_ids:
        system.pause()
    return result


def install(component_id: str, *, interactive: bool = False) -> InstallResult:
    """Run the setup script for one component, then check it again.

    Raises ``ValueError`` on an unknown id. ``interactive`` waits for Enter afterwards, so a
    full-screen app can show the script output before it redraws.
    """
    return _finish(_run(component_id), interactive)


def install_next(*, interactive: bool = False) -> InstallResult:
    """Install the first missing component, in install order."""
    nxt = doctor().next_missing
    return _finish(combine([] if nxt is None else [_run(nxt.component.id)]), interactive)


def install_missing(*, interactive: bool = False) -> InstallResult:
    """Install every missing component in order. Stops at the first failure."""
    results: list[InstallResult] = []
    for check in doctor().missing:
        results.append(_run(check.component.id))
        if not results[-1].ok:
            break
    return _finish(combine(results), interactive)
