import pytest

def test_case_lifecycle(client):
    client.post("/api/auth/login", json={
        "email": "manager@retainiq.demo",
        "password": "Demo@123"
    })
    
    # 1. Create or get case for CUST-10842
    case_res = client.post("/api/cases", json={
        "customer_id": "CUST-10842"
    })
    assert case_res.status_code in (200, 201)
    case_data = case_res.get_json()["data"]
    case_id = case_data["id"]
    
    # 2. Get Agents list to find an agent ID
    user_res = client.get("/api/users?role=RETENTION_AGENT")
    agents = user_res.get_json()["data"]
    agent_id = agents[0]["id"]
    
    # 3. Assign Agent
    assign_res = client.post(f"/api/cases/{case_id}/assign", json={
        "agent_id": agent_id,
        "reason": "Test case assignment"
    })
    assert assign_res.status_code == 200
    
    # 4. Record Interaction
    inter_res = client.post(f"/api/cases/{case_id}/interactions", json={
        "contact_method": "PHONE",
        "customer_response": "FOLLOW_UP_REQUIRED",
        "notes": "Spoke with Priya, discussing contract renewal offer."
    })
    assert inter_res.status_code == 201
    
    # 5. Schedule Followup
    fol_res = client.post(f"/api/cases/{case_id}/followups", json={
        "reason": "Contract decision call",
        "scheduled_at": "2026-08-25T10:00:00"
    })
    assert fol_res.status_code == 201
    
    # 6. Close Case Retained
    close_res = client.patch(f"/api/cases/{case_id}/close", json={
        "resolution": "RETAINED",
        "resolution_notes": "Accepted 1-year contract discount package."
    })
    assert close_res.status_code == 200
    assert close_res.get_json()["data"]["status"] == "RETAINED"
