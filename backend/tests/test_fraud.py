from datetime import datetime, timezone


def test_fraud_analyze(client, auth_headers):
    payload = {
        "external_transaction_id": "EXT-2",
        "customer_id": "CUST-2",
        "amount": "9999.00",
        "currency": "USD",
        "transaction_type": "purchase",
        "transaction_date": datetime.now(timezone.utc).isoformat(),
        "country": "RU",
    }
    resp = client.post("/api/v1/transactions", json=payload, headers=auth_headers)
    assert resp.status_code == 201
    tx_id = resp.json()["id"]

    resp = client.post("/api/v1/fraud/analyze", json={"transaction_id": tx_id}, headers=auth_headers)
    assert resp.status_code == 200, resp.text
    analysis = resp.json()
    assert "risk_score" in analysis
    assert "risk_level" in analysis
    assert "prediction" in analysis

    # get analysis
    aid = analysis["id"]
    resp = client.get(f"/api/v1/fraud/analysis/{aid}", headers=auth_headers)
    assert resp.status_code == 200