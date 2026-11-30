"""The only module that touches the machine: the PATH, the filesystem and the setup scripts."""

from __future__ import annotations

import os
import platform
import shutil
import subprocess
from pathlib import Path

from devenv.core.model import Probe

# Homebrew and pipx put programs here; a fresh shell may not have them on the PATH yet.
EXTRA_PATH = ("/opt/homebrew/bin", "/usr/local/bin", "~/.local/bin")
MARKER = Path("scripts") / "setup-macos.sh"


def home() -> Path:
    return Path.home()


def is_macos() -> bool:
    return platform.system() == "Darwin"


def repo_root() -> Path:
    """Find the checkout that holds the setup scripts, walking up from this file."""
    for parent in Path(__file__).resolve().parents:
        if (parent / MARKER).is_file():
            return parent
    raise ValueError(
        "cannot find the setup scripts. Run devenv from a checkout of "
        "my-development-environment (./devenv or uv run devenv)."
    )


def search_path() -> str:
    extra = [str(Path(p).expanduser()) for p in EXTRA_PATH]
    return os.pathsep.join([os.environ.get("PATH", ""), *extra])


def present(probe: Probe) -> bool:
    """Answer one probe against this machine."""
    if probe.kind == "command":
        return shutil.which(probe.target, path=search_path()) is not None
    target = Path(probe.target)
    if probe.kind == "symlink":
        return target.is_symlink() and target.resolve() == Path(probe.source).resolve()
    return target.exists()


def run_script(script: Path) -> int:
    """Run one setup script with the terminal attached, so it can print and ask for a password."""
    return subprocess.run(["bash", str(script)], check=False).returncode  # noqa: S603, S607


def pause() -> None:
    """Hold the script output on screen until the user is ready to go back to the app."""
    input("\nPress Enter to return to devenv... ")
