import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_home():
    response = client.get("/")
    assert response.status_code == 200
    assert "version" in response.json()


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.parametrize("correct,total,expected", [
    (8, 10, 80.0), (0, 10, 0.0), (10, 10, 100.0), (1, 3, 33.33)
])
def test_score(correct, total, expected):
    response = client.get("/score", params={"correct": correct, "total": total})
    assert response.status_code == 200
    assert response.json()["percentage"] == expected


@pytest.mark.parametrize("correct,total,status", [
    (15, 10, 400), (0, 0, 400), (-1, 10, 400), ("abc", 10, 422)
])
def test_invalid_input(correct, total, status):
    response = client.get("/score", params={"correct": correct, "total": total})
    assert response.status_code == status
