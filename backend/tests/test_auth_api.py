from datetime import UTC, datetime, timedelta

import jwt
from fastapi import Depends
from fastapi.testclient import TestClient

from app.auth.dependencies import require_roles
from app.auth.passwords import hash_password
from app.auth.tokens import create_access_token
from app.config import Settings
from app.main import create_app
from app.models import User

TEST_SECRET = "synthetic-test-key-only-for-auth-api-tests-at-least-64-bytes-long"


def make_settings(test_database, *, rate_limit=10):
    database, engine = test_database
    return Settings(
        _env_file=None,
        app_env="test",
        database_url=database._settings.database_url,
        auth_jwt_secret=TEST_SECRET,
        auth_login_rate_limit=rate_limit,
    )


def create_user(
    test_database, *, email="student@example.test", role="student", password="test-password"
):
    database, engine = test_database
    with database.transaction() as session:
        user = User(
            name="Synthetic User", email=email, password_hash=hash_password(password), role=role
        )
        session.add(user)
        session.flush()
        return user.id


def test_login_returns_token_and_public_user_for_student_and_admin(test_database):
    student_id = create_user(test_database, email="student@example.com")
    admin_id = create_user(test_database, email="admin@example.com", role="admin")
    client = TestClient(create_app(make_settings(test_database)))

    student = client.post(
        "/api/v1/auth/login", json={"email": " STUDENT@example.com ", "password": "test-password"}
    )
    admin = client.post(
        "/api/v1/auth/login", json={"email": "admin@example.com", "password": "test-password"}
    )

    assert student.status_code == admin.status_code == 200
    assert student.json()["user"] == {
        "id": student_id,
        "name": "Synthetic User",
        "email": "student@example.com",
        "role": "student",
    }
    assert admin.json()["user"]["id"] == admin_id
    assert admin.json()["user"]["role"] == "admin"
    assert student.json()["expires_in"] == 3600
    assert "password_hash" not in student.text
    assert "test-password" not in student.text


def test_unknown_and_wrong_password_have_same_generic_401(test_database):
    create_user(test_database, email="student@example.com")
    client = TestClient(create_app(make_settings(test_database)))

    wrong = client.post(
        "/api/v1/auth/login", json={"email": "student@example.com", "password": "wrong"}
    )
    unknown = client.post(
        "/api/v1/auth/login", json={"email": "unknown@example.com", "password": "wrong"}
    )

    assert wrong.status_code == unknown.status_code == 401
    assert wrong.json() == unknown.json()


def test_invalid_login_fields_use_safe_400(test_database):
    response = TestClient(create_app(make_settings(test_database))).post(
        "/api/v1/auth/login", json={"email": "not-an-email", "password": "secret-value"}
    )

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"
    assert "secret-value" not in response.text


def test_oversized_password_is_rejected_without_echoing_it(test_database):
    password = "x" * 1025
    response = TestClient(create_app(make_settings(test_database))).post(
        "/api/v1/auth/login", json={"email": "user@example.com", "password": password}
    )

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"
    assert password not in response.text


def test_malformed_stored_password_hash_is_a_generic_login_failure(test_database):
    create_user(test_database, email="broken@example.com", password="unused")
    database, engine = test_database
    with database.transaction() as session:
        session.query(User).filter(User.email == "broken@example.com").update(
            {User.password_hash: "not-a-valid-password-hash"}
        )
    response = TestClient(create_app(make_settings(test_database))).post(
        "/api/v1/auth/login", json={"email": "broken@example.com", "password": "guess"}
    )

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "UNAUTHENTICATED"
    assert "not-a-valid-password-hash" not in response.text


def test_me_requires_token_and_returns_database_user(test_database):
    user_id = create_user(test_database, email="student@example.com")
    client = TestClient(create_app(make_settings(test_database)))

    missing = client.get("/api/v1/auth/me")
    malformed = client.get("/api/v1/auth/me", headers={"Authorization": "Bearer not-a-jwt"})
    wrong_scheme = client.get("/api/v1/auth/me", headers={"Authorization": "Basic dXNlcjpwYXNz"})
    token = create_access_token(
        user_id, TEST_SECRET, issuer="reportlink-api", audience="reportlink-client"
    )
    current = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})

    assert missing.status_code == 401
    assert missing.headers["www-authenticate"] == "Bearer"
    assert malformed.status_code == wrong_scheme.status_code == 401
    assert current.status_code == 200
    assert current.json()["email"] == "student@example.com"
    assert "password_hash" not in current.text


def test_me_rejects_expired_tampered_and_deleted_user_tokens(test_database):
    user_id = create_user(test_database, email="student@example.com")
    client = TestClient(create_app(make_settings(test_database)))
    expired = create_access_token(
        user_id,
        TEST_SECRET,
        issuer="reportlink-api",
        audience="reportlink-client",
        now=datetime.now(UTC) - timedelta(hours=2),
    )
    valid = create_access_token(
        user_id, TEST_SECRET, issuer="reportlink-api", audience="reportlink-client"
    )
    tampered = valid[:-1] + ("a" if valid[-1] != "a" else "b")
    for token in (expired, tampered):
        assert (
            client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"}).status_code
            == 401
        )

    database, engine = test_database
    with database.transaction() as session:
        session.query(User).filter(User.id == user_id).delete()
    assert (
        client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {valid}"}).status_code
        == 401
    )


def test_login_rate_limit_is_enforced_with_retry_after(test_database):
    create_user(test_database, email="student@example.com")
    client = TestClient(create_app(make_settings(test_database, rate_limit=1)))
    payload = {"email": "student@example.com", "password": "wrong"}

    first = client.post("/api/v1/auth/login", json=payload)
    limited = client.post("/api/v1/auth/login", json=payload)

    assert first.status_code == 401
    assert limited.status_code == 429
    assert int(limited.headers["retry-after"]) > 0
    assert limited.json()["error"]["code"] == "RATE_LIMITED"


def test_role_dependency_uses_current_database_role_and_probe_is_test_only(test_database):
    student_id = create_user(test_database, email="student@example.com")
    app = create_app(make_settings(test_database))
    app.get("/_test/admin", dependencies=[Depends(require_roles("admin"))])(
        lambda: {"allowed": True}
    )
    client = TestClient(app)
    student_token = create_access_token(
        student_id, TEST_SECRET, issuer="reportlink-api", audience="reportlink-client"
    )
    forged_admin = jwt.encode(
        {
            "sub": str(student_id),
            "iat": 1,
            "nbf": 1,
            "exp": 9_999_999_999,
            "iss": "reportlink-api",
            "aud": "reportlink-client",
            "token_use": "access",
            "role": "admin",
        },
        TEST_SECRET,
        algorithm="HS256",
    )

    assert (
        client.get("/_test/admin", headers={"Authorization": f"Bearer {student_token}"}).status_code
        == 403
    )
    assert (
        client.get("/_test/admin", headers={"Authorization": f"Bearer {forged_admin}"}).status_code
        == 403
    )

    database, engine = test_database
    with database.transaction() as session:
        session.query(User).filter(User.id == student_id).update({User.role: "admin"})
    assert (
        client.get("/_test/admin", headers={"Authorization": f"Bearer {student_token}"}).status_code
        == 200
    )
    with database.transaction() as session:
        session.query(User).filter(User.id == student_id).update({User.role: "student"})
    assert (
        client.get("/_test/admin", headers={"Authorization": f"Bearer {student_token}"}).status_code
        == 403
    )

    production = TestClient(create_app(make_settings(test_database)))
    production_paths = set(production.get("/api/openapi.json").json()["paths"])
    assert "/_test/admin" not in production_paths


def test_client_cannot_supply_account_role(test_database):
    response = TestClient(create_app(make_settings(test_database))).post(
        "/api/v1/auth/login",
        json={"email": "user@example.com", "password": "test-password", "role": "admin"},
    )

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_login_missing_database_configuration_returns_503_without_secret(test_database):
    client = TestClient(create_app(Settings(_env_file=None, auth_jwt_secret=TEST_SECRET)))
    response = client.post(
        "/api/v1/auth/login", json={"email": "user@example.com", "password": "x"}
    )

    assert response.status_code == 503
    assert TEST_SECRET not in response.text
