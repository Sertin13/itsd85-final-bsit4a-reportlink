import json
from pathlib import Path

from app.config import Settings
from app.main import create_app


def test_static_openapi_document_matches_backend_routes():
    static_path = Path(__file__).parents[2] / "docs" / "api" / "openapi.yaml"
    static_document = json.loads(static_path.read_text(encoding="utf-8"))
    runtime_document = create_app(Settings(_env_file=None)).openapi()

    assert static_document == runtime_document
    assert "/api/v1/reports/duplicate-check" in static_document["paths"]
    assert "/api/v1/detection-logs" in static_document["paths"]
    assert "/internal/similarity" not in static_document["paths"]
