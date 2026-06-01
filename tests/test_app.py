from fastapi.testclient import TestClient

from app.core.config import Settings
from app.routes import health
from main import create_app


def test_health_endpoint_returns_ok_without_database() -> None:
    app = create_app(Settings(jwt_secret_key="test-secret"))

    with TestClient(app) as client:
        response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_root_endpoint_returns_human_links() -> None:
    app = create_app(Settings(jwt_secret_key="test-secret"))

    with TestClient(app) as client:
        response = client.get("/")

    assert response.status_code == 200
    assert response.json()["docs"] == "/docs"
    assert response.json()["readiness"] == "/api/v1/ready"


def test_readiness_endpoint_rejects_unavailable_database(monkeypatch) -> None:
    async def unavailable_database() -> bool:
        return False

    monkeypatch.setattr(health, "ping_database", unavailable_database)
    app = create_app(Settings(jwt_secret_key="test-secret"))

    with TestClient(app) as client:
        response = client.get("/api/v1/ready")

    assert response.status_code == 503


def test_readiness_endpoint_accepts_connected_database(monkeypatch) -> None:
    async def connected_database() -> bool:
        return True

    monkeypatch.setattr(health, "ping_database", connected_database)
    app = create_app(Settings(jwt_secret_key="test-secret"))

    with TestClient(app) as client:
        response = client.get("/api/v1/ready")

    assert response.status_code == 200
    assert response.json()["database"] == "connected"


def test_auth_routes_are_registered() -> None:
    app = create_app(Settings(jwt_secret_key="test-secret"))

    with TestClient(app) as client:
        schema = client.get("/openapi.json").json()

    paths = schema["paths"]
    assert "/api/v1/auth/register" in paths
    assert "/api/v1/auth/login" in paths
    assert "/api/v1/auth/me" in paths


def test_phase_five_routes_are_registered() -> None:
    app = create_app(Settings(jwt_secret_key="test-secret"))

    with TestClient(app) as client:
        schema = client.get("/openapi.json").json()

    paths = schema["paths"]
    assert "/api/v1/news/analyze" in paths
    assert "/api/v1/images/analyze" in paths
    assert "/api/v1/history" in paths
    assert "/api/v1/analytics/summary" in paths
    assert "/api/v1/reports/{scan_id}" in paths
