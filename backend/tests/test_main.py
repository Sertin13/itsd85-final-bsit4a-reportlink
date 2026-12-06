from fastapi import HTTPException
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app


def make_client():
    app = create_app(Settings(_env_file=None, app_version="test-version"))

    @app.get("/_test/validation")
    def validation_fixture(value: int):
        return {"value": value}

    @app.get("/_test/unauthorized")
    def unauthorized_fixture():
        raise HTTPException(
            status_code=401,
            detail="private token material",
            headers={"WWW-Authenticate": "Bearer"},
        )

    @app.get("/_test/forbidden")
    def forbidden_fixture():
        raise HTTPException(status_code=403, detail="private permission detail")

    @app.get("/_test/rate-limited")
    def rate_limited_fixture():
        raise HTTPException(
            status_code=429,
            detail="private rate-limit detail",
            headers={"Retry-After": "30"},
        )

    @app.get("/_test/business-rule")
    def business_rule_fixture():
        raise HTTPException(status_code=422, detail="private business detail")

    return TestClient(app, raise_server_exceptions=False)


def test_health_stays_unhealthy_until_database_is_configured():
    client = make_client()

    response = client.get("/api/health")

    assert response.status_code == 503
    assert response.json() == {
        "status": "unhealthy",
        "version": "test-version",
        "database": "not_configured",
    }


def test_app_keeps_debug_tracebacks_disabled_in_all_environments():
    for environment in ("development", "test", "production"):
        overrides = (
            {"auth_jwt_secret": "synthetic-production-config-test-secret"}
            if environment == "production"
            else {}
        )
        app = create_app(Settings(_env_file=None, app_env=environment, **overrides))

        assert app.debug is False
        assert app.state.environment == environment


def test_documentation_routes_and_openapi_are_available():
    client = TestClient(create_app(Settings(_env_file=None, app_version="test-version")))

    assert client.get("/api/docs").status_code == 200
    assert client.get("/api/redoc").status_code == 200
    response = client.get("/api/openapi.json")
    assert response.status_code == 200
    openapi = response.json()
    assert openapi["info"]["title"] == "ReportLink API"
    assert openapi["info"]["version"] == "test-version"
    assert set(openapi["paths"]) == {
        "/api/health",
        "/api/v1/auth/login",
        "/api/v1/auth/me",
    }


def test_request_validation_maps_to_safe_400():
    response = make_client().get("/_test/validation?value=private-user-input")

    assert response.status_code == 400
    assert response.json() == {
        "error": {
            "code": "VALIDATION_ERROR",
            "message": "The request contains invalid data.",
            "details": [{"field": "query.value", "message": "Invalid value."}],
        }
    }
    assert "private-user-input" not in response.text


def test_http_401_and_403_use_generic_error_envelopes():
    client = make_client()

    unauthorized = client.get("/_test/unauthorized")
    forbidden = client.get("/_test/forbidden")

    assert unauthorized.status_code == 401
    assert unauthorized.json()["error"]["code"] == "UNAUTHENTICATED"
    assert unauthorized.headers["www-authenticate"] == "Bearer"
    assert forbidden.status_code == 403
    assert forbidden.json()["error"]["code"] == "FORBIDDEN"
    assert "private" not in unauthorized.text + forbidden.text


def test_http_exception_preserves_retry_headers_and_sanitizes_details():
    response = make_client().get("/_test/rate-limited")

    assert response.status_code == 429
    assert response.headers["retry-after"] == "30"
    assert response.json() == {
        "error": {
            "code": "RATE_LIMITED",
            "message": "Too many requests.",
            "details": [],
        }
    }
    assert "private rate-limit detail" not in response.text


def test_not_found_uses_the_shared_error_envelope():
    response = make_client().get("/missing-resource")

    assert response.status_code == 404
    assert response.json() == {
        "error": {
            "code": "NOT_FOUND",
            "message": "Resource not found.",
            "details": [],
        }
    }


def test_unexpected_errors_do_not_escape_to_response_or_logs(caplog):
    app = create_app(Settings(_env_file=None, app_version="test-version"))

    @app.get("/_test/failure")
    def failure_fixture():
        raise RuntimeError("private internal value")

    response = TestClient(app).get("/_test/failure")

    assert response.status_code == 500
    assert response.json() == {
        "error": {
            "code": "INTERNAL_ERROR",
            "message": "An unexpected error occurred.",
            "details": [],
        }
    }
    assert "private internal value" not in response.text
    assert "Traceback" not in response.text
    assert "private internal value" not in caplog.text
    assert "Traceback" not in caplog.text
    assert "Unhandled application error" in caplog.text


def test_business_rule_validation_remains_422():
    response = make_client().get("/_test/business-rule")

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "BUSINESS_RULE_VIOLATION"
    assert "private business detail" not in response.text
