"""Health endpoint must return the exact JSON specified in the brief."""


def test_health_exact_json(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "message": "API Learning Lab backend is working",
    }
