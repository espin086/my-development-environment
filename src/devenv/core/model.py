"""Plain data for the doctor and the installer. Pure: no I/O, no paths resolved here."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

ProbeKind = Literal["command", "path", "symlink"]
Status = Literal["ok", "partial", "missing"]

STATUS_LABEL: dict[Status, str] = {
    "ok": "✓ Installed",
    "partial": "~ Incomplete",
    "missing": "✗ Missing",
}


@dataclass(frozen=True)
class Probe:
    """One fact to look for on the machine.

    ``command``: ``target`` is a program name that must be on the PATH.
    ``path``: ``target`` is a file or folder that must exist.
    ``symlink``: ``target`` must be a link that points at ``source``.
    """

    kind: ProbeKind
    label: str
    target: str
    source: str = ""


@dataclass(frozen=True)
class Component:
    """One installable piece: the setup script that installs it and the probes that prove it."""

    id: str
    name: str
    script: str
    probes: tuple[Probe, ...]


@dataclass(frozen=True)
class Check:
    """A component and the labels of its probes that were not found."""

    component: Component
    missing: tuple[str, ...]

    @property
    def status(self) -> Status:
        """``ok`` with nothing missing, ``missing`` with everything missing, else ``partial``."""
        if not self.missing:
            return "ok"
        if len(self.missing) == len(self.component.probes):
            return "missing"
        return "partial"

    @property
    def ok(self) -> bool:
        return not self.missing

    @property
    def status_label(self) -> str:
        return STATUS_LABEL[self.status]

    @property
    def detail(self) -> str:
        """What a person needs to know about this line: nothing, or what is absent."""
        if self.ok:
            return "All set"
        return "Missing: " + ", ".join(self.missing)

    @property
    def fix_hint(self) -> str:
        """Every failing line carries its fix."""
        return f"devenv install {self.component.id}"


@dataclass(frozen=True)
class Report:
    """The doctor's answer: one check per component, in install order."""

    checks: tuple[Check, ...]
    macos: bool = True

    @property
    def ok(self) -> bool:
        return all(check.ok for check in self.checks)

    @property
    def missing(self) -> tuple[Check, ...]:
        return tuple(check for check in self.checks if not check.ok)

    @property
    def next_missing(self) -> Check | None:
        """The first component, in install order, that is not fully installed."""
        return next(iter(self.missing), None)

    @property
    def summary(self) -> str:
        """One line for the whole machine."""
        total = len(self.checks)
        done = total - len(self.missing)
        line = f"{done} of {total} components installed."
        nxt = self.next_missing
        if nxt is not None:
            line += f" Next: {nxt.component.name}."
        if not self.macos:
            line += " Installs need macOS."
        return line

    def find(self, component_id: str) -> Check:
        """Return the check for ``component_id``. Raises ``ValueError`` on an unknown id."""
        for check in self.checks:
            if check.component.id == component_id:
                return check
        known = ", ".join(check.component.id for check in self.checks)
        raise ValueError(f"unknown component '{component_id}'. Choose one of: {known}")

    def to_text(self) -> str:
        """The report as aligned plain text, with the fix under every failing line."""
        width = max(len(check.component.name) for check in self.checks)
        lines: list[str] = []
        for check in self.checks:
            lines.append(
                f"{check.status_label:<13} {check.component.name:<{width}}  {check.detail}"
            )
            if not check.ok:
                lines.append(f"{'':<13} {'':<{width}}  Fix: {check.fix_hint}")
        lines.append("")
        lines.append(self.summary)
        return "\n".join(lines)

    def to_dict(self) -> dict[str, object]:
        """The report as plain data for ``--format json``."""
        return {
            "ok": self.ok,
            "macos": self.macos,
            "summary": self.summary,
            "components": [
                {
                    "id": check.component.id,
                    "name": check.component.name,
                    "status": check.status,
                    "missing": list(check.missing),
                    "fix": None if check.ok else check.fix_hint,
                }
                for check in self.checks
            ],
        }


@dataclass(frozen=True)
class InstallResult:
    """What an install did. ``ok`` means the scripts ran and the doctor now passes them."""

    ok: bool
    message: str
    component_ids: tuple[str, ...] = ()
