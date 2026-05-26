from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health_endpoint() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_reports_endpoint_supports_query_params() -> None:
    response = client.get(
        "/reports",
        params={
            "status": "approved",
            "date_from": "2026-01-10T00:00:00Z",
            "date_to": "2026-03-01T00:00:00Z",
            "sort": "amount",
            "descending": "false",
            "offset": 1,
            "limit": 3,
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["offset"] == 1
    assert payload["limit"] == 3
    assert payload["total"] >= 0
    assert len(payload["items"]) <= 3
    assert all(item["status"] == "approved" for item in payload["items"])


def test_reports_endpoint_accepts_date_only_strings() -> None:
    response = client.get(
        "/reports",
        params={"date_from": "2026-01-05", "date_to": "2026-01-10", "limit": 1},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["limit"] == 1
    assert len(payload["items"]) <= 1
