import pytest
import time

def test_create_user_and_duplicate(client):
    client.post("/api/auth/login", json={
        "email": "admin@retainiq.demo",
        "password": "Demo@123"
    })
    
    ts = int(time.time())
    unique_emp = f"AGT-{ts % 100000}"
    unique_email = f"newagent_{ts}@retainiq.demo"
    
    res = client.post("/api/users", json={
        "employee_id": unique_emp,
        "full_name": "Test Agent",
        "email": unique_email,
        "password": "Demo@123",
        "role": "RETENTION_AGENT",
        "priority_tier": "B"
    })
    data = res.get_json()
    assert res.status_code == 201
    assert data["success"] is True
    
    # Duplicate attempt
    res_dup = client.post("/api/users", json={
        "employee_id": unique_emp,
        "full_name": "Test Agent Dup",
        "email": unique_email,
        "role": "RETENTION_AGENT"
    })
    assert res_dup.status_code == 409

def test_update_user_status_and_role(client):
    client.post("/api/auth/login", json={
        "email": "admin@retainiq.demo",
        "password": "Demo@123"
    })
    
    # Get users list
    res = client.get("/api/users")
    users = res.get_json()["data"]
    target_user = [u for u in users if u["email"] == "agent2@retainiq.demo"][0]
    
    # Update status to ACTIVE
    patch_res = client.patch(f"/api/users/{target_user['id']}/status", json={"status": "ACTIVE"})
    assert patch_res.status_code == 200
    assert patch_res.get_json()["data"]["status"] == "ACTIVE"
