import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr

from app.config import Settings
from app.database import Database, DatabaseNotConfigured
from app.main import create_app
from app.models import Base, Location, User


def test_database_url_is_secret_and_rejects_missing_configuration():
    configured = Settings(
        _env_file=None, database_url=SecretStr("postgresql+psycopg://user:pass@localhost/db")
    )

    assert "pass" not in repr(configured.database_url)
    with pytest.raises(DatabaseNotConfigured):
        Database(Settings(_env_file=None)).check_ready()


def test_model_metadata_contains_five_entities_and_required_integrity_objects():
    assert set(Base.metadata.tables) == {
        "users",
        "locations",
        "reports",
        "report_history",
        "detection_logs",
    }
    assert {constraint.name for constraint in User.__table__.constraints} >= {
        "ck_users_role",
    }
    assert {index.name for index in User.__table__.indexes} >= {"uq_users_email_normalized"}
    assert {constraint.name for constraint in Location.__table__.constraints} >= {
        "uq_locations_building_room",
    }


def test_user_email_is_trimmed_and_lowercased():
    user = User(name="Synthetic", email="  Mae.Example@Example.Test ", password_hash="synthetic")

    assert user.email == "mae.example@example.test"


def test_location_names_are_trimmed_without_case_folding():
    location = Location(building="  North Hall ", room="  A-101  ")

    assert location.building == "North Hall"
    assert location.room == "A-101"


def test_health_reports_unavailable_database_without_exposing_configuration():
    secret_url = "postgresql+psycopg://synthetic-user:synthetic-password@127.0.0.1:1/test"
    application = create_app(
        Settings(
            _env_file=None, database_url=SecretStr(secret_url), app_version="synthetic-version"
        )
    )

    with TestClient(application) as client:
        response = client.get("/api/health")

    assert response.status_code == 503
    assert response.json() == {
        "status": "unhealthy",
        "version": "synthetic-version",
        "database": "unavailable",
    }
    assert "synthetic-password" not in response.text


def test_openapi_documents_unavailable_health_response():
    health = create_app(Settings(_env_file=None)).openapi()["paths"]["/api/health"]["get"]

    assert "200" in health["responses"]
    assert "503" in health["responses"]
