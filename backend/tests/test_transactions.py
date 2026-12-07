import uuid
from datetime import datetime, timezone


def test_create_and_list_transactions(client, auth_headers):
    payload = {
        "external_transaction_id": "EXT-1",
        "customer_id": "CUST-1",
        "amount": "100.00",
        "currency": "USD",
        "transaction_type": "purchase",
        "transaction_date": datetime.now(timezone.utc).isoformat(),
        "country": "US",
    }
    resp = client.post("/api/v1/transactions", json=payload, headers=auth_headers)
    assert resp.status_code == 201, resp.text
    tx = resp.json()
    assert tx["external_transaction_id"] == "EXT-1"
    assert tx["status"] in ("approved", "suspicious", "fraudulent")

    # list
    resp = client.get("/api/v1/transactions", headers=auth_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] >= 1
    assert len(data["items"]) >= 1

    # detail
    tx_id = tx["id"]
    resp = client.get(f"/api/v1/transactions/{tx_id}", headers=auth_headers)
    assert resp.status_code == 200
    detail = resp.json()
    assert "fraud_analyses" in detail
    assert len(detail["fraud_analyses"]) >= 1

    # history
    resp = client.get(f"/api/v1/transactions/{tx_id}/history", headers=auth_headers)
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)