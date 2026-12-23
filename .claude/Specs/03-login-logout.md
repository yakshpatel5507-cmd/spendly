# Spec: Login and Logout

## Overview

Login lets a registered user sign in to Spendly with their email and password, and logout
ends that session. The form in `login.html` already posts to `/login`, but the route only
accepts `GET`, and `/logout` is still a placeholder. This step introduces Flask's cookie
session, which the profile and expense steps need in order to know who is signed in.

## Depends on

- Step 1 — Database setup (`users` table, `get_db()`, seeded demo user)
- Step 2 — Registration (`create_user()`, lowercase emails, `/login?registered=1`)

## Routes

- `GET /login` — show the sign-in form; redirect to `/` if already signed in — public (modified)
- `POST /login` — check the credentials, start a session, redirect to `/` — public (new method)
- `GET /logout` — clear the session, redirect to `/login` — public, safe to call when signed
  out (replaces the placeholder)
- `GET /register` and `POST /register` — redirect to `/` if already signed in — public (modified)

A successful login goes to the landing page because `/profile` is still a placeholder.
Step 4 can change the target.

Protecting `/profile` and the expense routes from signed-out visitors is out of scope.

## Database changes

No database changes. The `users` table already has `email` (`UNIQUE`) and `password_hash`.

Add one function to `database/db.py`:

- `get_user_by_email(email)` — returns the matching row, or `None`, and always closes the
  connection.

## Login behaviour

| Case | Result |
| --- | --- |
| Email or password blank | `All fields are required.` |
| Email not registered | `Invalid email or password.` |
| Wrong password | `Invalid email or password.` |
| Correct details | Session started, redirect to `/` |

- Trim and lowercase the email before the lookup. Never trim the password.
- On any error, re-render `login.html` with status 200, show the message in the existing
  `error` slot and keep the entered email. Never refill the password.
- On success, call `session.clear()`, then store `user_id` and `user_name`.

## Session key

Sessions need `app.secret_key`. Read it from the `SECRET_KEY` environment variable and fall
back to `secrets.token_hex(32)`. Never commit a key to the repo. With the fallback, everyone
is signed out whenever the server restarts, including debug-mode reloads.

## Templates

- **Create:** none
- **Modify:**
  - `templates/base.html` — when `session.user_id` is set, the navbar shows the user's name
    and a `Sign out` link to `url_for('logout')` in place of `Sign in` and `Get started`
  - `templates/login.html` — refill `email` after an error

## Files to change

- `app.py`
- `database/db.py`
- `templates/base.html`
- `templates/login.html`
- `static/css/style.css` — style the signed-in navbar, and keep `Sign out` visible on narrow
  screens (the current mobile rule hides every nav link except `.nav-cta`)
- `tests/test_routes.py` — remove `/logout` from the placeholder test

## Files to create

- `tests/test_login_logout.py`

## New dependencies

No new dependencies.

## Rules for implementation

- No SQLAlchemy or ORMs
- Parameterised queries only
- Passwords hashed with werkzeug; verify with `check_password_hash`
- Use CSS variables — never hardcode hex values
- All templates extend `base.html`
- Keep the route function names `login`, `logout` and `register` (templates use them in
  `url_for`)
- Use Flask's built-in `session`; do not add Flask-Login
- Use the same error message for an unknown email and a wrong password
- CSRF protection is out of scope for this step
- Tests must point `database.db.DB_PATH` at a temporary file so they never touch
  `expense_tracker.db`

## Definition of done

- [ ] Signing in as `demo@spendly.com` / `demo123` redirects to `/`
- [ ] The navbar then shows the user's name and `Sign out`, not `Sign in` or `Get started`
- [ ] Signing in works with the email typed in any letter case
- [ ] A wrong password and an unknown email show the same error and start no session
- [ ] Blank fields are rejected by the server, even if the browser check is bypassed
- [ ] After an error, the email stays filled and the password field is empty
- [ ] While signed in, `/login` and `/register` redirect to `/`
- [ ] `Sign out` returns to `/login` and the navbar shows the signed-out links again
- [ ] Visiting `/logout` while signed out redirects to `/login` without an error
- [ ] `Sign out` is visible on a narrow (mobile-width) screen
- [ ] A newly registered account can sign in
- [ ] `pytest` passes
