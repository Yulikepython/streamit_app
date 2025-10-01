# Contributing

Thanks for your interest in contributing! Please follow these guidelines to help us keep things running smoothly.

## Development setup

- Python 3.12+ is recommended
- Create a virtualenv and install dependencies:
  - `python -m venv .venv && source .venv/bin/activate`
  - `pip install -U pip && pip install -r requirements.txt`
- Optional dev tools:
  - `ruff` for lint, `black` for format, `pytest` for tests (not mandatory if not present)

## Branch & commit

- Create a feature branch from `main`: `feat/<short-name>` or `fix/<short-name>`
- Use Conventional Commits where possible:
  - `feat:`, `fix:`, `docs:`, `refactor:`, `chore:`, `test:`, `perf:`

## Pull Requests

- Fill out the PR template
- Include a clear description of the change and motivation
- If the change affects behavior, add/update README or comments as needed
- Keep PRs small and focused

## Issues

- Use the provided Issue templates (Bug/Feature)
- For bugs, include steps to reproduce, expected/actual behavior, and environment details

## Code of Conduct

By participating, you agree to abide by the [Code of Conduct](./CODE_OF_CONDUCT.md).
