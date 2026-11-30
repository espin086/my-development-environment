"""Terminal UI adapter over Textual. One control per public callable; no logic here.

Colors live in ``theme.py`` and layout in ``app.tcss``.
"""

from __future__ import annotations

from collections.abc import Callable
from functools import partial
from typing import ClassVar

from textual import on, work
from textual.app import App, ComposeResult, SuspendNotSupported
from textual.binding import Binding, BindingType
from textual.containers import Horizontal, Vertical
from textual.screen import ModalScreen
from textual.widgets import Button, Footer, Header, Label, ListItem, ListView, Static

from devenv import (
    Check,
    InstallResult,
    Report,
    __version__,
    doctor,
    install,
    install_missing,
    install_next,
)
from devenv.tui.theme import DARK, HOUSE_DARK, HOUSE_LIGHT, LIGHT

HELP = """\
Up / Down  Move between components
Ctrl+N     Install the next missing component
Ctrl+S     Install the selected component
Ctrl+A     Install every missing component
Ctrl+R     Check the machine again
Ctrl+T     Switch between the dark and light theme
Ctrl+P     Open the command palette
F1         Show this help
Ctrl+Q     Quit

An install leaves this screen and runs the setup script
in the terminal. Press Enter there to come back."""

READY = "Pick a component, or install the next missing one."


class HelpScreen(ModalScreen[None]):
    """The key list, over the page. Escape closes it."""

    BINDINGS: ClassVar[list[BindingType]] = [Binding("escape,f1", "dismiss", "Close")]

    def compose(self) -> ComposeResult:
        yield Static(HELP, id="help", markup=False)

    def on_mount(self) -> None:
        panel = self.query_one("#help", Static)
        panel.border_title = "Keys"
        panel.border_subtitle = "Esc to close"


class Hero(Vertical):
    """The block that names the app. One per screen."""

    def compose(self) -> ComposeResult:
        yield Label(TuiApp.TITLE, id="hero-title")
        yield Label("Check and install this Mac's development setup.", id="hero-tagline")


class Actions(Horizontal):
    """One button per action. Each has a key in the footer that does the same."""

    def compose(self) -> ComposeResult:
        yield Button("Install next", id="next", variant="primary")
        yield Button("Install selected", id="selected")
        yield Button("Install all", id="all")
        yield Button("Re-check", id="recheck")


class ComponentRow(ListItem):
    """One doctor line: status, name and what is missing. The CSS class carries the state."""

    def __init__(self, check: Check) -> None:
        super().__init__(
            Label(check.status_label, classes="status", markup=False),
            Label(check.component.name, classes="name", markup=False),
            Label(check.detail, classes="detail", markup=False),
            classes=f"-{check.status}",
        )
        self.check = check


class TuiApp(App[None]):
    """The doctor report with an install action for every line."""

    TITLE = "devenv"
    SUB_TITLE = f"v{__version__}"
    CSS_PATH = "app.tcss"
    AUTO_FOCUS = "#list"
    # Under 30 rows the screen gets the -short class, which hides the hero.
    VERTICAL_BREAKPOINTS = [(0, "-short"), (30, "-tall")]  # noqa: RUF012
    BINDINGS: ClassVar[list[BindingType]] = [
        Binding("ctrl+n", "install_next", "Install next"),
        Binding("ctrl+s", "install_selected", "Install selected"),
        Binding("ctrl+a", "install_all", "Install all"),
        Binding("ctrl+r", "recheck", "Re-check"),
        Binding("ctrl+t", "toggle_theme", "Theme"),
        Binding("f1", "help", "Help"),
    ]

    def __init__(self) -> None:
        super().__init__()
        self.register_theme(HOUSE_DARK)
        self.register_theme(HOUSE_LIGHT)
        self.theme = DARK

    def compose(self) -> ComposeResult:
        yield Header()
        with Vertical(id="page"):
            yield Hero(id="hero")
            with Vertical(id="components", classes="card"):
                yield Actions(classes="actions")
                yield ListView(id="list")
        with Vertical(id="status"):
            yield Static(READY, id="result", classes="card", markup=False)
        yield Footer()

    def on_mount(self) -> None:
        self.query_one("#components").border_title = "Components"
        self.query_one("#components").border_subtitle = "Checking..."
        self.query_one("#result").border_title = "Result"
        self.run_doctor()

    @work(thread=True, exclusive=True)
    def run_doctor(self) -> None:
        """Call the public API off the event loop and post the report back to it."""
        try:
            report = doctor()
        except ValueError as exc:
            self.call_from_thread(self.show_result, str(exc), "-error", "Error")
        else:
            # Textual awaits a coroutine function here; its type hint cannot express that.
            self.call_from_thread(self.show_report, report)  # type: ignore[arg-type]

    async def show_report(self, report: Report) -> None:
        """Replace the rows with a fresh report and keep the cursor where it was."""
        rows = self.query_one("#list", ListView)
        index = rows.index
        await rows.clear()
        await rows.extend(map(ComponentRow, report.checks))
        rows.index = index or 0
        self.query_one("#components").border_subtitle = report.summary

    def in_terminal(self, job: Callable[[], InstallResult]) -> InstallResult:
        """Hand the terminal to a setup script, which may print and ask for a password."""
        try:
            with self.suspend():
                return job()
        except SuspendNotSupported:
            return job()

    def run_install(self, job: Callable[[], InstallResult]) -> None:
        """Run one install, show what it did, then check the machine again."""
        try:
            result = self.in_terminal(job)
        except ValueError as exc:
            self.show_result(str(exc), "-error", "Error")
        else:
            self.show_result(
                result.message,
                "-ok" if result.ok else "-error",
                "Done" if result.ok else "Failed",
            )
        self.run_doctor()

    def show_result(self, text: str, state: str, title: str) -> None:
        """Put one answer in the result card. ``state`` is the CSS class that colors it."""
        result = self.query_one("#result", Static)
        result.remove_class("-ok", "-error")
        result.add_class(state)
        result.border_title = title
        result.update(text)

    @on(Button.Pressed, "#next")
    def action_install_next(self) -> None:
        """Install the first missing component."""
        self.run_install(partial(install_next, interactive=True))

    @on(Button.Pressed, "#selected")
    def action_install_selected(self) -> None:
        """Install the highlighted component, installed already or not."""
        row = self.query_one("#list", ListView).highlighted_child
        if isinstance(row, ComponentRow):
            self.run_install(partial(install, row.check.component.id, interactive=True))

    @on(Button.Pressed, "#all")
    def action_install_all(self) -> None:
        """Install every missing component, in order."""
        self.run_install(partial(install_missing, interactive=True))

    @on(Button.Pressed, "#recheck")
    def action_recheck(self) -> None:
        """Run the doctor again."""
        self.query_one("#components").border_subtitle = "Checking..."
        self.run_doctor()

    def action_toggle_theme(self) -> None:
        """Switch between the two standard themes."""
        self.theme = LIGHT if self.theme == DARK else DARK

    def action_help(self) -> None:
        """Open the key list."""
        self.push_screen(HelpScreen())


def build_app(*, light: bool = False) -> TuiApp:
    """Build the app. Nothing runs until the caller calls ``run()``."""
    app = TuiApp()
    app.theme = LIGHT if light else DARK
    return app
