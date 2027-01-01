import re

import pytest

from database import db


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("SPENDLY_SECRET_KEY", "login-tests-only")
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "login.db")
    from app import app

    db.init_db()
    db.seed_db()
    monkeypatch.setitem(app.config, "TESTING", True)
    return app


def token(response):
    return re.search(r'name="csrf_token" value="([^"]+)"', response.text)[1]


def login(client, email=" DEMO@Spendly.com ", password="demo123"):
    return client.post("/login", data={
        "csrf_token": token(client.get("/login")),
        "email": email,
        "password": password,
    })


def test_guest_form_and_cookie(client):
    response = client.get("/login")
    assert response.status_code == 200
    assert 'name="email"' in response.text and 'name="password"' in response.text
    cookie = response.headers["Set-Cookie"]
    assert "HttpOnly" in cookie and "SameSite=Lax" in cookie
    assert "Secure" not in cookie


def test_https_cookie(client):
    response = client.get("/login", base_url="https://localhost")
    assert "Secure" in response.headers["Set-Cookie"]


def test_login_and_navigation(app, client):
    response = login(client)
    assert response.status_code == 302 and response.location == "/"
    with client.session_transaction() as state:
        assert set(state) == {"user_id", "csrf_token"}
        assert state["user_id"] == db.get_user_by_email("demo@spendly.com")["id"]
    for path in ("/", "/", "/terms", "/privacy"):
        page = client.get(path)
        assert page.status_code == 200
        assert "Sign out" in page.text and 'href="/register"' not in page.text
    assert client.get("/login").location == "/"
    assert "Sign in" in app.test_client().get("/").text


@pytest.mark.parametrize("fields", [
    {}, {"email": "demo@spendly.com"}, {"password": "demo123"},
    {"email": "demo@spendly.com", "password": "wrong-password"},
    {"email": "unknown@example.com", "password": "demo123"},
    {"email": '"><script>', "password": "secret-password"},
])
def test_rejected_login(client, fields):
    response = client.post("/login", data=dict(fields, csrf_token=token(client.get("/login"))))
    assert response.status_code == 200
    assert "Invalid email or password." in response.text
    if "password" in fields:
        assert fields["password"] not in response.text
    if fields.get("email") == '"><script>':
        assert 'value="&#34;&gt;&lt;script&gt;"' in response.text
    else:
        assert f'value="{fields.get("email", "")}"' in response.text
    with client.session_transaction() as state:
        assert "user_id" not in state


def test_registration_and_no_account_switch(client):
    data = {"name": "Ada", "email": "ada@example.com", "password": " abc123 "}
    assert client.post("/register", data=data).location == "/login"
    assert login(client, data["email"], data["password"]).location == "/"
    response = client.post("/login", data={
        "csrf_token": token(client.get("/")), "email": "demo@spendly.com", "password": "demo123",
    })
    assert response.location == "/"
    with client.session_transaction() as state:
        assert state["user_id"] == db.get_user_by_email(data["email"])["id"]


@pytest.mark.parametrize("path", ["/login", "/logout"])
@pytest.mark.parametrize("fields", [{}, {"csrf_token": "bad"}, {"csrf_token": "é"}])
def test_csrf_preserves_session(client, path, fields):
    assert client.post(path, data=fields).status_code == 400
    login(client)
    assert client.post(path, data=fields).status_code == 400
    assert "Sign out" in client.get("/").text


def test_logout_and_token_rotation(client):
    old = token(client.get("/login"))
    login(client)
    assert client.get("/logout").status_code == 405
    assert client.post("/logout", data={"csrf_token": old}).status_code == 400
    response = client.post("/logout", data={"csrf_token": token(client.get("/"))})
    assert response.status_code == 302 and response.location == "/login"
    with client.session_transaction() as state:
        assert not state
    assert client.get("/").text.count("Create free account") == 2
    assert login(client).location == "/"


def test_guest_logout(client):
    response = client.post("/logout", data={"csrf_token": token(client.get("/login"))})
    assert response.location == "/login"
