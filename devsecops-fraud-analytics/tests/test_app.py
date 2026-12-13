import os

from fastapi.testclient import TestClient

os.environ["API_KEY"] = "test-key"

from app.main import app  # noqa: E402

client = TestClient(app)
AUTH = {"X-API-Key": "test-key"}
SAFE = {"transaction_id": "T1", "amount": 200, "hour": 14,
        "is_foreign": False, "txns_last_hour": 1}


def test_health():
    assert client.get("/health").status_code == 200


def test_requires_api_key():
    assert client.post("/predict", json=SAFE).status_code == 401


def test_safe_transaction():
    r = client.post("/predict", json=SAFE, headers=AUTH)
    assert r.json()["decision"] == "APPROVE"


def test_risky_transaction():
    risky = {**SAFE, "amount": 50000, "hour": 2, "is_foreign": True, "txns_last_hour": 9}
    r = client.post("/predict", json=risky, headers=AUTH)
    assert r.json()["decision"] == "BLOCK"


def test_rejects_bad_input():
    r = client.post("/predict", json={**SAFE, "amount": -5}, headers=AUTH)
    assert r.status_code == 422


def test_analytics():
    assert client.get("/analytics", headers=AUTH).json()["total"] >= 1
