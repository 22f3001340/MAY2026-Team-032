import pytest
from utils import print_test_result

@pytest.fixture
def admin_client(client):
    client.post("/api/auth/register", json={"name": "Admin Logs", "email": "admin_logs@example.com", "password": "Password!123", "role": "admin", "contact": "123"})
    client.post("/api/auth/login", json={"email": "admin_logs@example.com", "password": "Password!123"})
    return client

def test_get_all_logs_happy_path(admin_client):
    # Verify administrative access to centralized activity audit logs
    response = admin_client.get("/api/logs/")
    
    result = "Success" if response.status_code == 200 else "Fail"
    print_test_result("GET /api/logs/ (Happy Path)", "None", 200, response.status_code, result, response)
    assert response.status_code == 200

def test_get_all_logs_unauthorized_negative(client):
    client.post("/api/auth/register", json={"name": "Member Logs", "email": "member_logs@example.com", "password": "Password!123", "role": "member", "contact": "123"})
    client.post("/api/auth/login", json={"email": "member_logs@example.com", "password": "Password!123"})
    
    # Enforce RBAC constraints for audit log exposure
    response = client.get("/api/logs/")
    
    result = "Success" if response.status_code == 403 else "Fail"
    print_test_result("GET /api/logs/ (Negative - Forbidden)", "None", 403, response.status_code, result, response)
    assert response.status_code == 403
