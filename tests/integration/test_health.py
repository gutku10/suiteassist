def test_gateway_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "healthy"


def test_service_health_aggregation(client):
    response = client.get("/api/v1/health/services")
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "healthy"
    for name in (
        "api_gateway",
        "assistant_service",
        "google_service",
        "memory_service",
        "automation_service",
    ):
        assert payload["services"][name]["status"] == "healthy"
