import pytest
from werkzeug.security import check_password_hash

import database.db as db


VALID = {
    "name": "Asha Rao",
    "email": "asha@example.com",
    "password": "secret-pass",
    "confirm_password": "secret-pass",
}


@pytest.fixture(autouse=True)
def temp_db(client, tmp_path, monkeypatch):
    # Depends on `client` so app is imported before DB_PATH is redirected.
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "test.db"))
    db.init_db()


def users():
    conn = db.get_db()
    try:
        return conn.execute("SELECT * FROM users").fetchall()
    finally:
        conn.close()


def register(client, **overrides):
    # A changed password is confirmed with the same value unless a test says otherwise.
    if "password" in overrides:
        overrides.setdefault("confirm_password", overrides["password"])
    return client.post("/register", data={**VALID, **overrides})


def test_register_form_renders(client):
    assert client.get("/register").status_code == 200


def test_valid_registration_redirects_with_message(client):
    response = register(client)
    assert response.status_code == 302
    assert response.headers["Location"] == "/login?registered=1"

    page = client.get(response.headers["Location"])
    assert b"Account created. Please sign in." in page.data


def test_login_has_no_message_by_default(client):
    assert b"Account created" not in client.get("/login").data


def test_stored_user_is_normalised_and_hashed(client):
    register(client, name="  Asha Rao  ", email="  Asha@Example.COM ")

    [user] = users()
    assert user["name"] == "Asha Rao"
    assert user["email"] == "asha@example.com"
    assert user["password_hash"] != VALID["password"]
    assert check_password_hash(user["password_hash"], VALID["password"])


def test_duplicate_email_in_other_case_is_rejected(client):
    register(client)
    response = register(client, email="ASHA@EXAMPLE.COM")

    assert response.status_code == 200
    assert b"An account with that email already exists." in response.data
    assert len(users()) == 1


def test_password_length_boundary(client):
    response = register(client, password="1234567")
    assert b"Password must be at least 8 characters." in response.data
    assert users() == []

    assert register(client, password="12345678").status_code == 302


@pytest.mark.parametrize("field", ["name", "email", "password", "confirm_password"])
@pytest.mark.parametrize("value", ["", "          "])
def test_blank_fields_are_rejected(client, field, value):
    response = register(client, **{field: value})

    assert response.status_code == 200
    assert b"All fields are required." in response.data
    assert users() == []


def test_missing_fields_are_rejected(client):
    response = client.post("/register", data={})

    assert b"All fields are required." in response.data
    assert users() == []


@pytest.mark.parametrize("email", ["abc", "@x.com", "abc@"])
def test_invalid_email_is_rejected(client, email):
    response = register(client, email=email)

    assert b"Enter a valid email address." in response.data
    assert users() == []


@pytest.mark.parametrize("confirm", ["secret-pasz", "Secret-pass", "secret-pass "])
def test_mismatched_passwords_are_rejected(client, confirm):
    response = register(client, confirm_password=confirm)

    assert response.status_code == 200
    assert b"Passwords do not match." in response.data
    assert users() == []


def test_error_keeps_name_and_email_but_not_password(client):
    response = register(client, password="short-1")

    assert b'value="Asha Rao"' in response.data
    assert b'value="asha@example.com"' in response.data
    assert b"short-1" not in response.data
