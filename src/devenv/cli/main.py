"""Command-line entry point. Parses arguments, calls the package root, prints the answer."""

from __future__ import annotations

import json
from enum import StrEnum
from typing import Optional

import typer

from devenv import InstallResult, __version__, doctor, install, install_missing, install_next

app = typer.Typer(no_args_is_help=True, add_completion=False)


class Format(StrEnum):
    text = "text"
    json = "json"


def _version_callback(value: bool) -> None:
    if value:
        typer.echo(__version__)
        raise typer.Exit


@app.callback()
def main(
    version: bool = typer.Option(
        False,
        "--version",
        callback=_version_callback,
        is_eager=True,
        help="Print the version and exit.",
    ),
) -> None:
    """Check and install the macOS development environment in this repo."""


@app.command("doctor")
def doctor_cmd(
    fmt: Format = typer.Option(Format.text, "--format", help="Output format."),  # noqa: B008
) -> None:
    """Check every component. Exits 0 when all are installed, 1 otherwise."""
    report = doctor()
    typer.echo(json.dumps(report.to_dict(), indent=2) if fmt is Format.json else report.to_text())
    raise typer.Exit(code=int(not report.ok))


def _install(component: Optional[str], everything: bool) -> InstallResult:  # noqa: UP045
    if everything:
        return install_missing()
    if component:
        return install(component)
    return install_next()


@app.command("install")
def install_cmd(
    component: Optional[str] = typer.Argument(  # noqa: UP045
        None, help="Component id from `devenv doctor --format json`. Default: the next missing one."
    ),
    everything: bool = typer.Option(False, "--all", help="Install every missing component."),
) -> None:
    """Install the next missing component, one named component, or all missing ones."""
    try:
        result = _install(component, everything)
    except ValueError as exc:
        typer.echo(f"error: {exc}", err=True)
        raise typer.Exit(code=2) from exc
    typer.echo(result.message)
    raise typer.Exit(code=int(not result.ok))


@app.command()
def tui(
    light: bool = typer.Option(False, "--light", help="Start in the light theme."),
) -> None:
    """Open the terminal UI."""
    from devenv.tui.app import build_app

    build_app(light=light).run()


if __name__ == "__main__":
    app()
