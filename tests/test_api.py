import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert "IT Asset Management API" in response.json()["message"]


def test_create_asset():
    asset_data = {
        "name": "Test Laptop",
        "category": "Hardware",
        "status": "available",
        "serial_number": "SN12345",
        "purchase_price": 1200.0,
    }
    response = client.post("/api/assets", json=asset_data)
    assert response.status_code == 201
    assert response.json()["name"] == "Test Laptop"
    assert response.json()["category"] == "Hardware"


def test_get_assets():
    response = client.get("/api/assets")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_create_user():
    user_data = {
        "email": "test@example.com",
        "name": "Test User",
        "password": "testpassword",
        "role": "user",
    }
    response = client.post("/api/users", json=user_data)
    # May return 201 or 400 if user already exists from previous test runs
    assert response.status_code in [201, 400]


def test_get_categories():
    response = client.get("/api/categories")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
