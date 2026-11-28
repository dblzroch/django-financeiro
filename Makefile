.PHONY: install run test lint fmt

install:
	uv sync --dev

run:
	uv run python manage.py runserver

test:
	uv run pytest

lint:
	uv run ruff check
	uv run ruff format --check
	uv run mypy .

fmt:
	uv run ruff format
	uv run ruff check --fix
