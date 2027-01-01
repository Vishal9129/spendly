import sqlite3
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from threading import Barrier

import pytest
from werkzeug.security import check_password_hash

from database import db


VALID = {"name": "  Ada Lovelace ", "email": " ADA+Test@Example.COM ", "password": " abc123 "}


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("SPENDLY_SECRET_KEY", "registration-tests-only")
    # Importing app initializes and seeds the database on first use.
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "registration.db")
    from app import app

    db.init_db()
    db.seed_db()
    monkeypatch.setitem(app.config, "TESTING", True)
    return app


def snapshot():
    with closing(db.get_db()) as connection:
        users = connection.execute("SELECT * FROM users ORDER BY id").fetchall()
        expenses = connection.execute("SELECT * FROM expenses ORDER BY id").fetchall()
        return users, expenses


def test_registration_link_and_form(client):
    landing = client.get("/")
    assert landing.status_code == 200
    assert b'href="/register"' in landing.data
    response = client.get("/register")
    assert response.status_code == 200
    for field in VALID:
        assert f'name="{field}"' in response.text
    assert 'minlength="8"' in response.text
    assert 'class="auth-error"' not in response.text
    assert response.text.count('value=""') >= 2


def test_register_and_refresh(client):
    users, expenses = snapshot()
    response = client.post("/register", data=VALID)
    assert response.status_code == 302
    assert response.location == "/login"
    for _ in range(2):
        assert client.get(response.location).status_code == 200
    saved, after = snapshot()
    assert saved[:-1] == users
    assert after == expenses
    user = saved[-1]
    assert user["id"] and user["created_at"]
    assert user["name"] == "Ada Lovelace"
    assert user["email"] == "ada+test@example.com"
    assert user["password_hash"] != VALID["password"]
    assert check_password_hash(user["password_hash"], VALID["password"])
    assert not check_password_hash(user["password_hash"], VALID["password"].strip())


@pytest.mark.parametrize("data", [
    {},
    *[{k: v for k, v in VALID.items() if k != missing} for missing in VALID],
    dict(VALID, name="   "),
    dict(VALID, password=""),
    dict(VALID, password="1234567"),
    *[dict(VALID, email=email) for email in (
        "", "  ", "invalid", "@example.com", "a@", "a@@example.com",
        "a b@example.com", "a@example", "a@x..com", "a@-x.com", "a..b@x.com",
    )],
])
def test_invalid_submission(client, data):
    before = snapshot()
    response = client.post("/register", data=data)
    assert response.status_code == 200
    assert 'class="auth-error"' in response.text
    assert snapshot() == before


def test_duplicate_then_correct(client):
    before = snapshot()
    response = client.post("/register", data=dict(VALID, email=" DEMO@Spendly.com "))
    assert response.status_code == 200
    assert "already exists" in response.text
    assert 'value="Ada Lovelace"' in response.text
    assert 'value="demo@spendly.com"' in response.text
    assert VALID["password"] not in response.text
    assert snapshot() == before
    assert client.post("/register", data=VALID).location == "/login"


def test_escaped_values(client):
    data = dict(VALID, name='"><script>', email='"<X>@example.com')
    response = client.post("/register", data=data)
    assert 'value="&#34;&gt;&lt;script&gt;"' in response.text
    assert 'value="&#34;&lt;x&gt;@example.com"' in response.text
    assert VALID["password"] not in response.text


def test_distinct_password_hashes(client):
    for email in ("one@example.com", "two@example.com"):
        assert client.post("/register", data=dict(VALID, email=email)).status_code == 302
    users, _ = snapshot()
    assert users[-1]["password_hash"] != users[-2]["password_hash"]


def test_concurrent_registration(app):
    before, expenses = snapshot()
    ready = Barrier(2, timeout=10)

    def submit(email):
        client = app.test_client()
        ready.wait()
        return client.post("/register", data=dict(VALID, email=email))

    with ThreadPoolExecutor(max_workers=2) as pool:
        responses = pool.map(submit, ["race@example.com", " Race@Example.COM "])
        duplicate, success = sorted(responses, key=lambda r: r.status_code)
    assert duplicate.status_code == 200
    assert "already exists" in duplicate.text
    assert success.status_code == 302
    users, after = snapshot()
    assert users[:-1] == before
    assert users[-1]["email"] == "race@example.com"
    assert after == expenses


@pytest.mark.parametrize("email, error", [
    ("new@example.com", None),
    ("demo@spendly.com", db.DuplicateEmailError),
    (None, sqlite3.IntegrityError),
])
def test_transaction_and_close(app, monkeypatch, email, error):
    connection = db.get_db()
    statements = []
    connection.set_trace_callback(statements.append)
    monkeypatch.setattr(db, "get_db", lambda: connection)
    if error:
        with pytest.raises(error):
            db.create_user("Test", email, "test-hash")
        assert "ROLLBACK" in statements
    else:
        assert db.create_user("Test", email, "test-hash")
        assert "COMMIT" in statements
    with pytest.raises(sqlite3.ProgrammingError, match="closed"):
        connection.execute("SELECT 1")
