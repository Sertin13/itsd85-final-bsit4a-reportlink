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
        "/api/v1/reports",
        "/api/v1/reports/groups",
        "/api/v1/reports/groups/{location_id}/categories/{category}",
        "/api/v1/reports/{id}",
        "/api/v1/reports/{id}/status",
        "/api/v1/reports/{id}/history",
        "/api/v1/reports/duplicate-check",
        "/api/v1/detection-logs",
        "/api/v1/locations",
        "/api/v1/locations/{id}",
    }
    assert set(openapi["paths"]["/api/v1/reports"]) == {"get", "post"}
    assert set(openapi["paths"]["/api/v1/reports/{id}"]) == {"get", "patch"}
    assert openapi["paths"]["/api/v1/reports"]["get"]["operationId"] == "list_reports"
    assert openapi["paths"]["/api/v1/reports"]["post"]["operationId"] == "create_report"
    assert openapi["paths"]["/api/v1/reports/{id}"]["get"]["operationId"] == "get_report"
    assert openapi["paths"]["/api/v1/reports/{id}"]["patch"]["operationId"] == "edit_report"
    for path, methods in (
        ("/api/v1/reports", ("get", "post")),
        ("/api/v1/reports/{id}", ("get", "patch")),
    ):
        for method in methods:
            assert "422" not in openapi["paths"][path][method]["responses"]
            assert openapi["paths"][path][method]["security"]
    expected_responses = {
        ("/api/v1/reports", "get"): {"200", "400", "401", "500", "503"},
        ("/api/v1/reports", "post"): {"201", "400", "401", "403", "404", "409", "500", "503"},
        ("/api/v1/reports/{id}", "get"): {"200", "400", "401", "404", "500", "503"},
        ("/api/v1/reports/{id}", "patch"): {"200", "400", "401", "404", "409", "500", "503"},
    }
    for (path, method), responses in expected_responses.items():
        assert set(openapi["paths"][path][method]["responses"]) == responses
    create_description = openapi["paths"]["/api/v1/reports"]["post"]["description"]
    assert "provisional" in create_description.lower()
    assert "detection_log_id" in create_description

    duplicate_check = openapi["paths"]["/api/v1/reports/duplicate-check"]["post"]
    assert duplicate_check["operationId"] == "duplicate_check"
    assert duplicate_check["security"]
    detection_logs = openapi["paths"]["/api/v1/detection-logs"]["get"]
    assert detection_logs["operationId"] == "list_detection_logs"
    assert detection_logs["security"]

    search = next(
        parameter
        for parameter in openapi["paths"]["/api/v1/reports"]["get"]["parameters"]
        if parameter["name"] == "search"
    )
    assert search["schema"]["anyOf"][0]["maxLength"] == 2000
    patch_schema = openapi["paths"]["/api/v1/reports/{id}"]["patch"]["requestBody"]
    assert patch_schema["required"] is True
    patch_model = openapi["components"]["schemas"]["ReportUpdate"]
    assert patch_model["minProperties"] == 1
    assert all("anyOf" not in field for field in patch_model["properties"].values())


def test_location_openapi_matches_location_routes_and_validation_contract():
    client = TestClient(create_app(Settings(_env_file=None, app_version="test-version")))
    openapi = client.get("/api/openapi.json").json()
    assert set(openapi["paths"]["/api/v1/locations"]) == {"get", "post"}
    assert set(openapi["paths"]["/api/v1/locations/{id}"]) == {"get", "patch", "delete"}

    expected = {
        ("/api/v1/locations", "get"): {"200", "400", "401", "500", "503"},
        ("/api/v1/locations", "post"): {"201", "400", "401", "403", "409", "500", "503"},
        ("/api/v1/locations/{id}", "get"): {"200", "400", "401", "404", "500", "503"},
        ("/api/v1/locations/{id}", "patch"): {
            "200",
            "400",
            "401",
            "403",
            "404",
            "409",
            "500",
            "503",
        },
        ("/api/v1/locations/{id}", "delete"): {
            "204",
            "400",
            "401",
            "403",
            "404",
            "409",
            "500",
            "503",
        },
    }
    for (path, method), response_codes in expected.items():
        operation = openapi["paths"][path][method]
        assert set(operation["responses"]) == response_codes
        assert "422" not in operation["responses"]
        assert operation["security"]

    assert openapi["paths"]["/api/v1/locations"]["get"]["operationId"] == "list_locations"
    assert openapi["paths"]["/api/v1/locations"]["post"]["operationId"] == "create_location"
    assert openapi["paths"]["/api/v1/locations/{id}"]["get"]["operationId"] == "get_location"
    assert openapi["paths"]["/api/v1/locations/{id}"]["patch"]["operationId"] == "edit_location"
    assert openapi["paths"]["/api/v1/locations/{id}"]["delete"]["operationId"] == "delete_location"
    location_schemas = openapi["components"]["schemas"]
    assert location_schemas["LocationUpdate"]["minProperties"] == 1
    assert all(
        "anyOf" not in prop for prop in location_schemas["LocationUpdate"]["properties"].values()
    )
    assert location_schemas["LocationCreate"]["additionalProperties"] is False
    assert location_schemas["LocationUpdate"]["additionalProperties"] is False
    page_parameter = next(
        parameter
        for parameter in openapi["paths"]["/api/v1/locations"]["get"]["parameters"]
        if parameter["name"] == "page_size"
    )
    search_parameter = next(
        parameter
        for parameter in openapi["paths"]["/api/v1/locations"]["get"]["parameters"]
        if parameter["name"] == "search"
    )
    assert page_parameter["schema"]["maximum"] == 100
    search_schema = search_parameter["schema"]
    search_type = next(
        variant
        for variant in search_schema.get("anyOf", [search_schema])
        if variant.get("type") == "string"
    )
    assert search_type["maxLength"] == 200
    for path in ("/api/v1/locations/{id}",):
        for method in ("get", "patch", "delete"):
            path_parameter = openapi["paths"][path][method]["parameters"][0]
            assert path_parameter["schema"]["maximum"] == 9223372036854775807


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
