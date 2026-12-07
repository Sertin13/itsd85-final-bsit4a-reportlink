from fastapi.testclient import TestClient

from nlp_service.app.main import create_nlp_app


def test_private_similarity_endpoint_ranks_only_matching_location_unresolved_candidates():
    app = create_nlp_app()
    client = TestClient(app)
    response = client.post(
        "/internal/similarity",
        json={
            "query": {"title": "Broken fan", "description": "Fan does not rotate"},
            "location_id": 10,
            "threshold": 0.70,
            "candidates": [
                {
                    "report_id": 1,
                    "title": "Broken fan",
                    "description": "Fan does not rotate",
                    "location_id": 10,
                    "status": "pending",
                },
                {
                    "report_id": 2,
                    "title": "Broken fan",
                    "description": "Fan does not rotate",
                    "location_id": 10,
                    "status": "resolved",
                },
                {
                    "report_id": 3,
                    "title": "Broken fan",
                    "description": "Fan does not rotate",
                    "location_id": 11,
                    "status": "pending",
                },
            ],
        },
    )

    assert response.status_code == 200
    assert response.json() == {"candidates": [{"report_id": 1, "similarity": 1.0}]}


def test_private_similarity_endpoint_rejects_oversized_candidates():
    client = TestClient(create_nlp_app())
    response = client.post(
        "/internal/similarity",
        json={
            "query": {"title": "Broken fan", "description": "Fan does not rotate"},
            "location_id": 10,
            "threshold": 0.70,
            "candidates": [
                {
                    "report_id": index,
                    "title": "Broken fan",
                    "description": "Fan does not rotate",
                    "location_id": 10,
                    "status": "pending",
                }
                for index in range(101)
            ],
        },
    )

    assert response.status_code == 422
