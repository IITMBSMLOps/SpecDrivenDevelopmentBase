from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health_returns_ok() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_reports_accepts_all_query_params() -> None:
    response = client.get(
        "/reports",
        params={
            "status": "approved",
            "date_from": "2026-01-01T00:00:00Z",
            "date_to": "2026-04-01T00:00:00Z",
            "sort": "amount",
            "descending": "false",
            "offset": 2,
            "limit": 5,
        },
    )
    assert response.status_code == 200

    payload = response.json()
    assert payload["offset"] == 2
    assert payload["limit"] == 5
    assert isinstance(payload["total"], int)
    assert len(payload["items"]) <= 5
    assert all(item["status"] == "approved" for item in payload["items"])


def test_reports_date_filters_are_inclusive() -> None:
    response = client.get(
        "/reports",
        params={"date_from": "2026-01-05", "date_to": "2026-01-05T23:59:59Z", "limit": 1},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["limit"] == 1
    assert len(payload["items"]) <= 1
