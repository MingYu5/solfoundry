import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert "message" in response.json()

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_list_bounties():
    response = client.get("/bounties/")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_search_bounties():
    response = client.get("/bounties/search?q=test")
    assert response.status_code == 200
    data = response.json()
    assert "bounties" in data
    assert "total" in data

def test_autocomplete():
    response = client.get("/bounties/autocomplete?q=web")
    assert response.status_code == 200
    data = response.json()
    assert "suggestions" in data

def test_filter_by_tier():
    response = client.get("/bounties/search?tier=tier-1")
    assert response.status_code == 200

def test_filter_by_category():
    response = client.get("/bounties/search?category=backend")
    assert response.status_code == 200

def test_pagination():
    response = client.get("/bounties/search?page=1&page_size=10")
    assert response.status_code == 200
    data = response.json()
    assert data["page"] == 1
    assert data["page_size"] == 10

def test_sort_options():
    for sort in ["newest", "reward_high", "reward_low", "deadline"]:
        response = client.get(f"/bounties/search?sort={sort}")
        assert response.status_code == 200
