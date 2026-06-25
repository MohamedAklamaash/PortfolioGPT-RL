import os

import pytest

os.environ.setdefault("COORD_TIMESTEPS", "1000")

pytest.importorskip("httpx")
from fastapi.testclient import TestClient

from api.server import app


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def test_system_endpoint_lists_bank(client):
    data = client.get("/coordinator/system").json()
    assert data["ready"] is True
    assert "rl_ppo" in data["specialists"]
    assert "defensive_cash" in data["specialists"]


def test_allocate_returns_grounded_result(client):
    res = client.post("/coordinator/allocate", json={"capital": 100000, "risk": "balanced"})
    assert res.status_code == 200
    data = res.json()
    assert data["holdings"]
    assert data["regime"] in {"bull", "bear", "high_vol", "neutral"}
    assert data["explanation_grounded"] is True
    assert all(h["rupees"] >= 0 for h in data["holdings"])


def test_prompt_is_parsed(client):
    res = client.post("/coordinator/allocate", json={"prompt": "invest 5 lakh aggressively"})
    data = res.json()
    assert data["mandate"]["capital"] == 500000
    assert data["mandate"]["risk"] == "aggressive"
    assert data["risk"] == "aggressive"
