# Local parity with CI. `make check` is the whole gate.
.PHONY: install lint typecheck test check tui

install:
	uv sync --locked

lint:
	uv run ruff check . && uv run ruff format --check .

typecheck:
	uv run mypy

test:
	uv run pytest --cov --cov-report=term-missing --cov-fail-under=85

check: lint typecheck test

tui:
	uv run devenv tui
