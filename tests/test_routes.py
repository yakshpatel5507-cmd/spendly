import pytest


@pytest.mark.parametrize("path", ["/", "/register", "/login"])
def test_public_pages_render(client, path):
    response = client.get(path)
    assert response.status_code == 200
    assert b"<html" in response.data.lower()


@pytest.mark.parametrize(
    "path",
    [
        "/logout",
        "/profile",
        "/expenses/add",
        "/expenses/1/edit",
        "/expenses/1/delete",
    ],
)
def test_placeholder_routes_respond(client, path):
    # These are stubs until later steps; they should at least not error.
    response = client.get(path)
    assert response.status_code == 200
    assert response.data


def test_unknown_route_returns_404(client):
    assert client.get("/does-not-exist").status_code == 404


def test_expense_id_must_be_integer(client):
    assert client.get("/expenses/abc/edit").status_code == 404
    assert client.get("/expenses/abc/delete").status_code == 404
