def test_register_and_login(client):
    resp = client.post("/api/v1/auth/register", json={
        "username": "newuser", "email": "new@example.com", "password": "password123", "role": "viewer"
    })
    assert resp.status_code == 201, resp.text
    user = resp.json()
    assert user["username"] == "newuser"

    resp = client.post("/api/v1/auth/login", json={"username": "newuser", "password": "password123"})
    assert resp.status_code == 200
    assert "access_token" in resp.json()

    token = resp.json()["access_token"]
    me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["username"] == "newuser"


def test_login_invalid(client):
    resp = client.post("/api/v1/auth/login", json={"username": "admin", "password": "wrong"})
    assert resp.status_code == 401