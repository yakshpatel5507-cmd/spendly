# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

Spendly — a Flask + SQLite expense tracker (amounts in rupees). The repo is a step-by-step teaching scaffold: much of the app is intentionally stubbed, with comments marking which "Step" implements each piece. Planned steps referenced in the code:

- Step 1 — `database/db.py`: `get_db()` (SQLite connection with `row_factory` and foreign keys enabled), `init_db()` (`CREATE TABLE IF NOT EXISTS`), `seed_db()` (sample data). Currently an empty placeholder; the DB file `expense_tracker.db` is gitignored.
- Step 3 — logout, Step 4 — profile, Steps 7/8/9 — add/edit/delete expense. These routes in `app.py` currently return placeholder strings.

## Commands

A Windows virtualenv lives in `venv/` (Python 3.11).

```bash
# Setup
python -m venv venv
venv/Scripts/activate          # PowerShell: venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Run dev server (debug mode, port 5001 — not Flask's default 5000)
python app.py

# Tests
pytest
pytest tests/test_routes.py::test_unknown_route_returns_404
pytest -k "placeholder"
```

There is no linter or build step configured.

## Architecture

- `app.py` — single module holding the Flask `app` object and all routes (no blueprints, no app factory). Tests import it directly via `from app import app`; `tests/conftest.py` adds the repo root to `sys.path` and provides `app`/`client` fixtures (pytest-flask).
- `templates/` — Jinja templates extending `base.html`, which defines the navbar/footer and the blocks `title`, `head` (page-specific CSS), `content`, and `scripts` (page-specific inline JS). Links use `url_for('<endpoint>')`, so route function names are load-bearing.
- `static/css/style.css` — global styles and design tokens as CSS variables on `:root` (`--ink*`, `--paper*`, `--accent*`, etc.); fonts are DM Serif Display / DM Sans from Google Fonts. Page-specific styles go in their own file (e.g. `landing.css`) loaded via the `head` block.
- `static/js/main.js` — global JS, currently empty.

Things to know when implementing the stubbed steps:

- `login.html` and `register.html` already render an `{{ error }}` slot and `POST` to `/login` / `/register`, but those routes are currently GET-only.
- `tests/test_routes.py` asserts the placeholder routes return 200 and that `/expenses/<id>/...` rejects non-integer ids with 404. Expect to update these tests as placeholders become real (e.g. auth redirects).

## Conventions

Commit messages use an `Area:Description` prefix, e.g. `Landing:Add privacy policy page and route`.
