import json
from datetime import datetime

import db_utils

from app import app as flask_app


def make_txn(method="card", include_age=True, receiver_id="", upi_profile=None):
    txn_id = "test-txn-" + datetime.utcnow().strftime("%Y%m%d%H%M%S")
    ts = datetime.utcnow().isoformat()
    payload = {
        "transaction_id": txn_id,
        "timestamp": ts,
        "receiver_name": "Test Receiver",
        "receiver_id": receiver_id,
        "method": method,
        "amount": 1000.0,
        "merchant_risk": 0.3,
        "transactions_24h": 1,
        "location_distance": 5.0,
        "time_delta": 30.0,
    }
    if include_age:
        payload["user_age"] = 45
    # optionally create profile
    if upi_profile:
        db_utils.upsert_profile(upi_id=upi_profile["upi_id"], name=upi_profile.get("name"), age=upi_profile.get("age"), location=upi_profile.get("location"))
    return payload


def test_card_payment_with_age():
    client = flask_app.test_client()
    payload = make_txn(method="card", include_age=True, receiver_id="1234")
    r = client.post("/predict", json=payload)
    assert r.status_code == 200
    data = r.get_json()
    assert "score" in data
    assert 1 <= data["score"] <= 100
    assert "transaction" in data


def test_upi_payment_with_profile():
    client = flask_app.test_client()
    # create profile first
    db_utils.upsert_profile(upi_id="alice@upi", name="Alice", age=33, location="Delhi")
    payload = make_txn(method="upi", include_age=False, receiver_id="alice@upi")
    r = client.post("/predict", json=payload)
    assert r.status_code == 200
    data = r.get_json()
    # since profile exists, age should be applied (model still returns score)
    assert "score" in data
    assert data["transaction"]["receiver_id"] == "alice@upi"


def test_upi_payment_without_profile_fallback():
    client = flask_app.test_client()
    payload = make_txn(method="upi", include_age=False, receiver_id="unknown@upi")
    r = client.post("/predict", json=payload)
    assert r.status_code == 200
    data = r.get_json()
    assert "score" in data
