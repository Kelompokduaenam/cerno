from datetime import timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.auth.models import LoginSession, User
from app.db import Base, get_db, utcnow
from app.main import app
from app.rate_limit import _events
from app.security import hash_password, hash_token, session_csrf_token


@pytest.fixture
def client_db():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)

    def override():
        with Session(engine) as db:
            yield db

    app.dependency_overrides[get_db] = override
    _events.clear()
    with Session(engine) as db:
        db.add(User(email="csrf@example.test", password_hash=hash_password("Password123!"), role="user"))
        db.commit()
    try:
        with TestClient(app) as client:
            yield client, engine
    finally:
        app.dependency_overrides.pop(get_db, None)
        _events.clear()
        engine.dispose()


def login(client):
    result = client.post("/api/v1/auth/login", json={"email": "csrf@example.test", "password": "Password123!"})
    assert result.status_code == 200
    return result.json()["csrf_token"]


def test_refresh_and_tabs_preserve_csrf_and_logout_revokes(client_db):
    client, engine = client_db
    csrf = login(client)
    with Session(engine) as db:
        session = db.scalar(select(LoginSession))
        assert session.token_hash != client.cookies.get("cerno_session")
        assert session.csrf_hash == hash_token(csrf)
    for _ in range(3):
        recovered = client.get("/api/v1/auth/csrf", headers={"Origin": "http://localhost:5173"})
        assert recovered.status_code == 200
        assert recovered.json()["csrf_token"] == csrf
        assert recovered.headers["cache-control"] == "no-store"
    assert client.post("/api/v1/auth/logout").status_code == 403
    old_session_cookie = client.cookies.get("cerno_session")
    assert client.post("/api/v1/auth/logout", headers={"X-CSRF-Token": csrf}).status_code == 200
    client.cookies.set("cerno_session", old_session_cookie)
    assert client.get("/api/v1/auth/csrf").status_code == 401
    assert client.get("/api/v1/auth/me").status_code == 401


@pytest.mark.parametrize("headers", [
    {"Origin": "https://untrusted.example"},
    {"Origin": "null"},
    {"Origin": "http://localhost:5173.evil.example"},
    {"Origin": "http://localhost:5173", "Sec-Fetch-Site": "cross-site"},
    {"Referer": "https://untrusted.example/page"},
])
def test_cross_origin_cannot_login_register_or_recover(client_db, headers):
    client, _ = client_db
    csrf = login(client)
    for path in ["/api/v1/auth/login", "/api/v1/auth/register"]:
        denied = client.post(path, headers=headers, json={"email": "x@example.test", "password": "Password123!"})
        assert denied.status_code == 403
        assert denied.headers["content-type"] == "application/problem+json"
    assert client.get("/api/v1/auth/csrf", headers=headers).status_code == 403
    assert client.post("/api/v1/auth/logout", headers={**headers, "X-CSRF-Token": csrf}).status_code == 403
    assert client.get("/api/v1/auth/csrf").json()["csrf_token"] == csrf


def test_cookie_alone_cannot_mutate_and_tokens_are_session_bound(client_db):
    client, _ = client_db
    old_csrf = login(client)
    new_csrf = login(client)
    assert old_csrf != new_csrf
    assert client.post("/api/v1/auth/logout", headers={"X-CSRF-Token": old_csrf}).status_code == 403
    assert client.post("/api/v1/auth/logout", headers={"X-CSRF-Token": new_csrf, "Referer": "http://localhost:5173/"}).status_code == 200


def test_missing_and_expired_session_cannot_recover(client_db):
    client, engine = client_db
    assert client.get("/api/v1/auth/csrf").status_code == 401
    login(client)
    with Session(engine) as db:
        session = db.scalar(select(LoginSession))
        session.expires_at = utcnow() - timedelta(seconds=1)
        db.commit()
    assert client.get("/api/v1/auth/csrf").status_code == 401


def test_legacy_session_upgraded_once_without_changing_cookie(client_db):
    client, engine = client_db
    with Session(engine) as db:
        user = db.scalar(select(User))
        db.add(LoginSession(user_id=user.id, token_hash=hash_token("legacy-session"), csrf_hash=hash_token("old-csrf"), expires_at=utcnow() + timedelta(hours=1)))
        db.commit()
    client.cookies.set("cerno_session", "legacy-session")
    expected = session_csrf_token("legacy-session")
    assert client.get("/api/v1/auth/csrf").json()["csrf_token"] == expected
    assert client.get("/api/v1/auth/csrf").json()["csrf_token"] == expected
    assert client.post("/api/v1/auth/logout", headers={"X-CSRF-Token": expected}).status_code == 200
