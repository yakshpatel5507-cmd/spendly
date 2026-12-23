# Spec: Registration

## Overview

Registration lets a new visitor create a Spendly account. The form in `register.html`
already posts to `/register`, but the route only accepts `GET`, so submitting it fails.
This step handles the submission: validate the input, hash the password, save the user
and send them to the sign-in page. It is the first feature to write user data, and login,
profile and expense features all depend on real accounts existing.

## Depends on

- Step 1 — Database setup (`users` table, `get_db()`, `init_db()`)

## Routes

- `GET /register` — show the registration form — public (exists)
- `POST /register` — create the account, then redirect to `/login?registered=1` — public (new method)
- `GET /login` — also shows a success message when `registered=1` — public (modified)

Signing in and sessions are out of scope. A successful registration does not log the user in.

## Database changes

No database changes. The `users` table already has `name`, `email` (`UNIQUE`),
`password_hash` and `created_at`.

Add one function to `database/db.py`:

- `create_user(name, email, password)` — hashes the password, inserts the row, returns the
  new user id and always closes the connection. A duplicate email raises
  `sqlite3.IntegrityError`.

## Validation

| Field | Rule | Error message |
| --- | --- | --- |
| all | Required after trimming `name` and `email` | `All fields are required.` |
| email | Contains text on both sides of `@`; stored in lowercase | `Enter a valid email address.` |
| password | At least 8 characters; not trimmed | `Password must be at least 8 characters.` |
| confirm password | Matches the password exactly | `Passwords do not match.` |
| email | Not already registered (ignoring case) | `An account with that email already exists.` |

On any error, re-render `register.html` with status 200, show the message in the existing
`error` slot and keep the entered name and email. Never refill either password field.

## Templates

- **Create:** none
- **Modify:**
  - `templates/register.html` — form action uses `url_for('register')`; refill `name` and
    `email`; add `minlength="8"` to the password input; add a required `confirm_password` field
    and a `scripts` block that blocks submission while the two passwords differ
  - `templates/login.html` — form action uses `url_for('login')`; show
    `Account created. Please sign in.` when registration succeeded

## Files to change

- `app.py`
- `database/db.py`
- `templates/register.html`
- `templates/login.html`
- `static/css/style.css` — add an `.auth-success` style

## Files to create

- `tests/test_registration.py`

## New dependencies

No new dependencies.

## Rules for implementation

- No SQLAlchemy or ORMs
- Parameterised queries only
- Passwords hashed with werkzeug
- Use CSS variables — never hardcode hex values
- All templates extend `base.html`
- Keep the route function names `register` and `login` (templates use them in `url_for`)
- Detect duplicates by catching `sqlite3.IntegrityError`, not by a separate lookup first
- Do not use `flash()` or sessions, so no `SECRET_KEY` is needed yet
- CSRF protection is out of scope for this step
- Tests must point `database.db.DB_PATH` at a temporary file so they never add users to
  `expense_tracker.db`

## Definition of done

- [ ] `/register` loads and shows the form
- [ ] Submitting valid details redirects to `/login` with `Account created. Please sign in.`
- [ ] The new row in `users` has a lowercase email and a hashed password
- [ ] Registering the same email again, in any letter case, shows the duplicate error and adds no row
- [ ] A 7-character password is rejected by the server, even if the browser check is bypassed
- [ ] A confirm password that differs from the password is rejected, in the browser and by the server
- [ ] Blank or whitespace-only fields are rejected
- [ ] After an error, name and email stay filled and both password fields are empty
- [ ] `pytest` passes and leaves `expense_tracker.db` unchanged by the registration tests
