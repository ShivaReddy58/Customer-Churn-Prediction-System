import pytest

def test_direct_prediction(client):
    client.post("/api/auth/login", json={
        "email": "analyst@retainiq.demo",
        "password": "Demo@123"
    })
    
    payload = {
        "gender": "Female",
        "senior_citizen": 0,
        "partner": "No",
        "dependents": "No",
        "tenure": 2,
        "phone_service": "Yes",
        "multiple_lines": "No",
        "internet_service": "Fiber optic",
        "online_security": "No",
        "online_backup": "No",
        "device_protection": "No",
        "tech_support": "No",
        "streaming_tv": "Yes",
        "streaming_movies": "Yes",
        "contract": "Month-to-month",
        "paperless_billing": "Yes",
        "payment_method": "Electronic check",
        "monthly_charges": 95.0,
        "total_charges": 190.0,
        "complaints_last_90_days": 2
    }
    
    res = client.post("/api/predictions", json=payload)
    data = res.get_json()
    assert res.status_code == 200
    assert data["success"] is True
    assert "churn_probability" in data["data"]
    assert "risk_level" in data["data"]
    assert "priority_score" in data["data"]
    assert len(data["data"]["factors"]) > 0

def test_customer_prediction_and_history(client):
    client.post("/api/auth/login", json={
        "email": "manager@retainiq.demo",
        "password": "Demo@123"
    })
    
    # Run prediction for seeded customer Priya Sharma (CUST-10842)
    res = client.post("/api/predictions/customer/CUST-10842")
    data = res.get_json()
    assert res.status_code == 200
    assert data["success"] is True
    assert data["data"]["customer_id"] == "CUST-10842"
    
    # Check history
    hist_res = client.get("/api/customers/CUST-10842/predictions")
    assert hist_res.status_code == 200
    hist_data = hist_res.get_json()["data"]
    assert len(hist_data) >= 1
