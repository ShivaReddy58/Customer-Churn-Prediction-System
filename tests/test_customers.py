import pytest
import time

def test_customer_crud_and_search(client):
    client.post("/api/auth/login", json={
        "email": "manager@retainiq.demo",
        "password": "Demo@123"
    })
    
    unique_cust_id = f"TEST-CUST-{int(time.time())}"
    
    # 1. Create Customer
    res = client.post("/api/customers", json={
        "customer_id": unique_cust_id,
        "full_name": "Test Customer One",
        "email": f"{unique_cust_id.lower()}@example.com",
        "phone": "555-0999",
        "tenure": 12,
        "monthly_charges": 75.50,
        "contract": "Month-to-month",
        "internet_service": "Fiber optic"
    })
    assert res.status_code == 201
    
    # 2. Retrieve Customer
    get_res = client.get(f"/api/customers/{unique_cust_id}")
    assert get_res.status_code == 200
    cust_data = get_res.get_json()["data"]
    assert cust_data["full_name"] == "Test Customer One"
    
    # 3. Update Customer
    upd_res = client.put(f"/api/customers/{unique_cust_id}", json={
        "full_name": "Test Customer Updated",
        "monthly_charges": 85.00
    })
    assert upd_res.status_code == 200
    assert upd_res.get_json()["data"]["full_name"] == "Test Customer Updated"
    
    # 4. Search Customers
    search_res = client.get(f"/api/customers?search={unique_cust_id}")
    assert search_res.status_code == 200
    items = search_res.get_json()["data"]
    assert len(items) >= 1
