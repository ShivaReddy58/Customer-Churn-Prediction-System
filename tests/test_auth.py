import pytest

def test_successful_login(client):
    res = client.post("/api/auth/login", json={
        "email": "admin@retainiq.demo",
        "password": "Demo@123"
    })
    data = res.get_json()
    assert res.status_code == 200
    assert data["success"] is True
    assert data["user"]["email"] == "admin@retainiq.demo"

def test_incorrect_password(client):
    res = client.post("/api/auth/login", json={
        "email": "admin@retainiq.demo",
        "password": "WrongPassword!123"
    })
    data = res.get_json()
    assert res.status_code == 401
    assert data["success"] is False
    assert "Invalid" in data["message"]

def test_unauthenticated_access(client):
    # Fresh client with no session
    client.post("/api/auth/logout")
    res = client.get("/api/auth/me")
    assert res.status_code == 401

def test_role_restriction(client):
    # Login as Agent
    client.post("/api/auth/login", json={
        "email": "agent@retainiq.demo",
        "password": "Demo@123"
    })
    
    # Try to access Admin-only settings modification API
    res = client.put("/api/settings", json={"priority_churn_weight": 0.45})
    assert res.status_code == 403

def test_logout(client):
    client.post("/api/auth/login", json={
        "email": "admin@retainiq.demo",
        "password": "Demo@123"
    })
    res = client.post("/api/auth/logout")
    assert res.status_code == 200
    
    # Next call should be unauthorized
    res2 = client.get("/api/auth/me")
    assert res2.status_code == 401
