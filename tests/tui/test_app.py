"""The terminal UI shows the doctor's report and runs installs through the public API."""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable

from textual.pilot import Pilot
from textual.widgets import ListView, Static

from devenv import doctor
from devenv.tui.app import ComponentRow, HelpScreen, TuiApp, build_app
from devenv.tui.theme import DARK, LIGHT
from tests.conftest import ALL, Machine


async def _settle(app: TuiApp, pilot: Pilot[None]) -> None:
    await pilot.pause()
    await app.workers.wait_for_complete()
    await pilot.pause()


def _drive(
    steps: Callable[[TuiApp, Pilot[None]], Awaitable[None]],
    *,
    light: bool = False,
    size: tuple[int, int] = (100, 34),
) -> None:
    """Run ``steps`` against a headless app. Plain asyncio: no test plugin needed."""

    async def go() -> None:
        app = build_app(light=light)
        async with app.run_test(size=size) as pilot:
            await _settle(app, pilot)
            await steps(app, pilot)

    asyncio.run(go())


def _rows(app: TuiApp) -> list[ComponentRow]:
    return list(app.query(ComponentRow))


def _result(app: TuiApp) -> Static:
    return app.query_one("#result", Static)


def test_the_screen_lists_every_component_with_its_state(machine: Machine) -> None:
    machine.installed = {"homebrew"}

    async def steps(app: TuiApp, pilot: Pilot[None]) -> None:
        rows = _rows(app)
        assert [r.check.component.id for r in rows] == list(ALL)
        assert rows[0].has_class("-ok")
        assert rows[1].has_class("-missing")
        assert app.query_one("#components").border_subtitle == doctor().summary
        assert app.focused is app.query_one("#list", ListView)

    _drive(steps)


def test_install_next_installs_the_first_missing_and_refreshes(machine: Machine) -> None:
    machine.installed = {"homebrew"}

    async def steps(app: TuiApp, pilot: Pilot[None]) -> None:
        await pilot.press("ctrl+n")
        await _settle(app, pilot)
        assert machine.ran == ["base-packages"]
        assert machine.paused == 1
        assert str(_result(app).render()) == "Base packages: installed."
        assert _result(app).has_class("-ok")
        assert _result(app).border_title == "Done"
        assert _rows(app)[1].has_class("-ok")

    _drive(steps)


def test_the_install_next_button_does_the_same_as_the_key(machine: Machine) -> None:
    async def steps(app: TuiApp, pilot: Pilot[None]) -> None:
        await pilot.click("#next")
        await _settle(app, pilot)
        assert machine.ran == ["homebrew"]

    _drive(steps)


def test_install_selected_installs_the_highlighted_row(machine: Machine) -> None:
    async def steps(app: TuiApp, pilot: Pilot[None]) -> None:
        await pilot.press("down", "down", "ctrl+s")
        await _settle(app, pilot)
        assert machine.ran == ["python-tools"]
        assert app.query_one("#list", ListView).index == 2

    _drive(steps)


def test_moving_and_clicking_a_row_installs_nothing(machine: Machine) -> None:
    async def steps(app: TuiApp, pilot: Pilot[None]) -> None:
        await pilot.press("down", "enter")
        await pilot.click(ComponentRow)
        await _settle(app, pilot)
        assert machine.ran == []

    _drive(steps)


def test_install_all_runs_every_missing_script(machine: Machine) -> None:
    machine.installed = set(ALL) - {"codex", "iterm2"}

    async def steps(app: TuiApp, pilot: Pilot[None]) -> None:
        await pilot.press("ctrl+a")
        await _settle(app, pilot)
        assert machine.ran == ["codex", "iterm2"]
        assert all(r.has_class("-ok") for r in _rows(app))
        assert str(_result(app).render()) == "Codex CLI: installed.\niTerm2: installed."

    _drive(steps)


def test_a_failed_script_is_an_error_state_and_the_app_keeps_running(machine: Machine) -> None:
    machine.failing = {"homebrew"}

    async def steps(app: TuiApp, pilot: Pilot[None]) -> None:
        await pilot.press("ctrl+n")
        await _settle(app, pilot)
        assert _result(app).has_class("-error")
        assert _result(app).border_title == "Failed"
        assert "the setup script failed (exit 1)" in str(_result(app).render())
        machine.failing = set()
        await pilot.press("ctrl+n")
        await _settle(app, pilot)
        assert _result(app).has_class("-ok")
        assert not _result(app).has_class("-error")

    _drive(steps)


def test_nothing_missing_says_so_and_runs_nothing(machine: Machine) -> None:
    machine.installed = set(ALL)

    async def steps(app: TuiApp, pilot: Pilot[None]) -> None:
        await pilot.press("ctrl+n")
        await _settle(app, pilot)
        assert str(_result(app).render()) == "Everything is already installed."
        assert machine.ran == []

    _drive(steps)


def test_recheck_picks_up_a_change_made_outside_the_app(machine: Machine) -> None:
    async def steps(app: TuiApp, pilot: Pilot[None]) -> None:
        assert _rows(app)[0].has_class("-missing")
        machine.installed = {"homebrew"}
        await pilot.press("ctrl+r")
        await _settle(app, pilot)
        assert _rows(app)[0].has_class("-ok")

    _drive(steps)


def test_a_missing_checkout_is_shown_as_an_error(machine: Machine, monkeypatch) -> None:  # type: ignore[no-untyped-def]
    def broken() -> None:
        raise ValueError("cannot find the setup scripts")

    monkeypatch.setattr("devenv.tui.app.doctor", broken)

    async def steps(app: TuiApp, pilot: Pilot[None]) -> None:
        assert _result(app).has_class("-error")
        assert str(_result(app).render()) == "cannot find the setup scripts"

    _drive(steps)


def test_the_buttons_stay_on_screen_in_a_small_terminal(machine: Machine) -> None:
    async def steps(app: TuiApp, pilot: Pilot[None]) -> None:
        for button in ("#next", "#selected", "#all", "#recheck"):
            region = app.query_one(button).region
            assert region.height == 3
            assert region.y > 0 and region.bottom < 24
        assert app.query_one("#result").region.bottom < 24
        assert not app.query_one("#hero").display

    _drive(steps, size=(80, 24))


def test_the_app_starts_in_the_standard_dark_theme_and_toggles(machine: Machine) -> None:
    async def steps(app: TuiApp, pilot: Pilot[None]) -> None:
        assert app.theme == DARK
        await pilot.press("ctrl+t")
        assert app.theme == LIGHT
        await pilot.press("ctrl+t")
        assert app.theme == DARK

    _drive(steps)


def test_light_flag_starts_in_the_light_theme(machine: Machine) -> None:
    async def steps(app: TuiApp, pilot: Pilot[None]) -> None:
        assert app.theme == LIGHT

    _drive(steps, light=True)


def test_help_opens_as_a_modal_and_escape_closes_it(machine: Machine) -> None:
    async def steps(app: TuiApp, pilot: Pilot[None]) -> None:
        await pilot.press("f1")
        await pilot.pause()
        assert isinstance(app.screen, HelpScreen)
        await pilot.press("escape")
        await pilot.pause()
        assert not isinstance(app.screen, HelpScreen)

    _drive(steps)


def test_every_binding_in_the_footer_has_a_description() -> None:
    assert all(binding.description for binding in TuiApp.BINDINGS)  # type: ignore[union-attr]
