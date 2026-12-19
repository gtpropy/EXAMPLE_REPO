import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from app import create_app  # noqa: E402
from classify import classify  # noqa: E402

GOOD = {"ph": 7.4, "turbidity": 2.0, "temperature": 21.0}


@pytest.fixture
def client(tmp_path):
    return create_app(tmp_path / "test.db").test_client()


def test_clean_water_is_safe():
    assert classify(**GOOD) == ("Safe", [])


def test_slightly_cloudy_water_is_caution():
    assert classify(7.4, 12.0, 21.0)[0] == "Caution"


def test_worst_measurement_decides_the_level():
    level, reasons = classify(5.2, 12.0, 21.0)
    assert level == "Unsafe"
    assert len(reasons) == 2


@pytest.mark.parametrize("ph", [-1, 15, float("nan"), "7", True, None])
def test_bad_values_are_rejected(ph):
    with pytest.raises(ValueError):
        classify(ph, 2.0, 21.0)


def test_post_then_read_back(client):
    created = client.post("/api/readings", json=dict(GOOD, device_id="buoy-1"))
    assert created.status_code == 201
    saved = client.get("/api/readings").get_json()
    assert [(r["device_id"], r["level"]) for r in saved] == [("buoy-1", "Safe")]


def test_invalid_body_returns_400(client):
    assert client.post("/api/readings", data="not json").status_code == 400
    assert client.post("/api/readings", json={"ph": 7}).status_code == 400
    assert client.get("/api/readings").get_json() == []


def test_api_key_is_enforced(tmp_path):
    client = create_app(tmp_path / "k.db", api_key="example-key").test_client()
    assert client.post("/api/readings", json=GOOD).status_code == 401
    headers = {"X-API-Key": "example-key"}
    assert client.post("/api/readings", json=GOOD, headers=headers).status_code == 201
