import pytest

import database.db as db


EMAIL = "asha@example.com"
PASSWORD = "secret-pass"


@pytest.fixture(autouse=True)
def temp_db(client, tmp_path, monkeypatch):
    # Depends on `client` so app is imported before DB_PATH is redirected.
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "test.db"))
    db.init_db()
    return db.create_user("Asha Rao", EMAIL, PASSWORD)


def login(client, email=EMAIL, password=PASSWORD):
    return client.post("/login", data={"email": email, "password": password})


def session_data(client):
    with client.session_transaction() as session:
        return dict(session)


@pytest.mark.parametrize("email", [EMAIL, "  Asha@Example.COM  "])
def test_login_starts_session_and_redirects(client, temp_db, email):
    response = login(client, email=email)

    assert response.status_code == 302
    assert response.headers["Location"] == "/"
    assert session_data(client) == {"user_id": temp_db, "user_name": "Asha Rao"}


@pytest.mark.parametrize(
    "email, password",
    [
        (EMAIL, "wrong-pass"),
        (EMAIL, PASSWORD + " "),
        ("nobody@example.com", PASSWORD),
    ],
)
def test_bad_credentials_are_rejected(client, email, password):
    response = login(client, email=email, password=password)

    assert response.status_code == 200
    assert b"Invalid email or password." in response.data
    assert session_data(client) == {}


@pytest.mark.parametrize("field", ["email", "password"])
@pytest.mark.parametrize("value", ["", "   "])
def test_blank_fields_are_rejected(client, field, value):
    response = login(client, **{field: value})

    assert response.status_code == 200
    assert b"All fields are required." in response.data
    assert session_data(client) == {}


def test_error_keeps_email_but_not_password(client):
    response = login(client, password="wrong-pass")

    assert f'value="{EMAIL}"'.encode() in response.data
    assert b"wrong-pass" not in response.data


@pytest.mark.parametrize(
    "method, path",
    [("get", "/login"), ("post", "/login"), ("get", "/register"), ("post", "/register")],
)
def test_signed_in_users_are_redirected(client, method, path):
    login(client)
    response = getattr(client, method)(path)

    assert response.status_code == 302
    assert response.headers["Location"] == "/"


def test_navbar_follows_session(client):
    signed_out = client.get("/").data
    assert b"Sign in" in signed_out
    assert b"Sign out" not in signed_out

    login(client)
    signed_in = client.get("/").data
    assert b"Asha Rao" in signed_in
    assert b"Sign out" in signed_in
    assert b"Sign in" not in signed_in
    assert b"Get started" not in signed_in


def test_logout_clears_session(client):
    login(client)
    response = client.get("/logout")

    assert response.headers["Location"] == "/login"
    assert session_data(client) == {}
    assert b"Sign out" not in client.get("/login").data


def test_logout_when_signed_out(client):
    response = client.get("/logout")

    assert response.status_code == 302
    assert response.headers["Location"] == "/login"


def test_new_account_can_sign_in(client):
    client.post(
        "/register",
        data={
            "name": "Ravi",
            "email": "Ravi@Example.com",
            "password": "another-pass",
            "confirm_password": "another-pass",
        },
    )
    response = login(client, email="ravi@example.com", password="another-pass")

    assert response.headers["Location"] == "/"
    assert session_data(client)["user_name"] == "Ravi"
