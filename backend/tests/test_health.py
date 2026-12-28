"""Tests for the FastAPI health check endpoint."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_endpoint_returns_ok():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "hermeneus-backend",
        "version": "0.3.0",
    }


def test_ready_endpoint_returns_ok():
    response = client.get("/api/ready")
    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "hermeneus-backend",
        "version": "0.3.0",
    }
