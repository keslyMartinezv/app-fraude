def test_ml_models_and_predict(client, auth_headers):
    # models list
    resp = client.get("/api/v1/ml/models", headers=auth_headers)
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)
    assert len(resp.json()) >= 1

    # active
    resp = client.get("/api/v1/ml/models/active", headers=auth_headers)
    assert resp.status_code == 200

    # metrics
    resp = client.get("/api/v1/ml/metrics", headers=auth_headers)
    assert resp.status_code == 200
    m = resp.json()
    assert "precision" in m and "confusion_matrix" in m

    # predict
    features = {
        "amount": 1000, "hour_of_day": 2, "day_of_week": 1, "is_foreign": 1,
        "country_risk": 0.9, "device_trust": 0.2, "customer_age_days": 10,
        "num_tx_24h": 5, "avg_amount_7d": 100, "amount_vs_avg_ratio": 10,
        "distance_from_home_km": 500, "is_online": 1,
    }
    resp = client.post("/api/v1/ml/predict", json={"features": features}, headers=auth_headers)
    assert resp.status_code == 200
    p = resp.json()
    assert "risk_score" in p and "risk_level" in p and "factors" in p

    # train
    resp = client.post("/api/v1/ml/train", json={"dataset_size": 500, "algorithm": "random_forest"}, headers=auth_headers)
    assert resp.status_code == 200, resp.text
    tr = resp.json()
    assert tr["training_status"] == "completed"

    # trainings
    resp = client.get("/api/v1/ml/trainings", headers=auth_headers)
    assert resp.status_code == 200
    assert len(resp.json()) >= 1


def test_dashboard_and_alerts(client, auth_headers):
    resp = client.get("/api/v1/dashboard/summary", headers=auth_headers)
    assert resp.status_code == 200
    s = resp.json()
    assert "total_transactions" in s

    resp = client.get("/api/v1/dashboard/trends", headers=auth_headers)
    assert resp.status_code == 200
    assert "labels" in resp.json()

    resp = client.get("/api/v1/alerts", headers=auth_headers)
    assert resp.status_code == 200
    assert "items" in resp.json()

    resp = client.get("/api/v1/audit-logs", headers=auth_headers)
    assert resp.status_code == 200