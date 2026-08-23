import pytest
from utils import print_test_result

def test_register_happy_path(client):
    inputs = {"name": "Test User", "email": "test@example.com", "password": "Password!123", "role": "member", "contact": "1234567890"}
    # Validate successful user registration via public API endpoint
    response = client.post("/api/auth/register", json=inputs)
    
    result = "Success" if response.status_code == 200 else "Fail"
    print_test_result("POST /api/auth/register (Happy Path)", inputs, 200, response.status_code, result, response)
    assert response.status_code == 200
    assert response.json()["email"] == "test@example.com"

def test_register_weak_password_negative(client):
    inputs = {"name": "Test User 2", "email": "test2@example.com", "password": "weak", "role": "member", "contact": "0987654321"}
    response = client.post("/api/auth/register", json=inputs)
    
    result = "Success" if response.status_code == 400 else "Fail"
    print_test_result("POST /api/auth/register (Negative - Weak Password)", inputs, 400, response.status_code, result, response)
    assert response.status_code == 400

def test_login_happy_path(client):
    # Register first
    client.post("/api/auth/register", json={"name": "Login User", "email": "login@example.com", "password": "Password!123", "role": "member", "contact": "123"})
    
    inputs = {"email": "login@example.com", "password": "Password!123"}
    # Verify authentication and session token issuance for valid credentials
    response = client.post("/api/auth/login", json=inputs)
    
    result = "Success" if response.status_code == 200 else "Fail"
    print_test_result("POST /api/auth/login (Happy Path)", inputs, 200, response.status_code, result, response)
    assert response.status_code == 200
    assert "session_token" in response.cookies

def test_login_invalid_credentials_negative(client):
    inputs = {"email": "nonexistent@example.com", "password": "WrongPassword!123"}
    response = client.post("/api/auth/login", json=inputs)
    
    result = "Success" if response.status_code == 401 else "Fail"
    print_test_result("POST /api/auth/login (Negative - Invalid Credentials)", inputs, 401, response.status_code, result, response)
    assert response.status_code == 401

def test_get_me_happy_path(client):
    client.post("/api/auth/register", json={"name": "Me User", "email": "me@example.com", "password": "Password!123", "role": "member", "contact": "123"})
    client.post("/api/auth/login", json={"email": "me@example.com", "password": "Password!123"})
    
    # Verify identity retrieval for authenticated session
    response = client.get("/api/auth/me")
    
    result = "Success" if response.status_code == 200 else "Fail"
    print_test_result("GET /api/auth/me (Happy Path)", "None", 200, response.status_code, result, response)
    assert response.status_code == 200
    assert response.json()["email"] == "me@example.com"

def test_get_me_unauthorized_negative(client):
    response = client.get("/api/auth/me")
    
    result = "Success" if response.status_code == 401 else "Fail"
    print_test_result("GET /api/auth/me (Negative - Unauthorized)", "None", 401, response.status_code, result, response)
    assert response.status_code == 401

def test_update_me_happy_path(client):
    client.post("/api/auth/register", json={"name": "Update User", "email": "update@example.com", "password": "Password!123", "role": "member", "contact": "123"})
    client.post("/api/auth/login", json={"email": "update@example.com", "password": "Password!123"})
    
    inputs = {"name": "Updated Name"}
    response = client.patch("/api/auth/me", json=inputs)
    
    result = "Success" if response.status_code == 200 else "Fail"
    print_test_result("PATCH /api/auth/me (Happy Path)", inputs, 200, response.status_code, result, response)
    assert response.status_code == 200
    assert response.json()["name"] == "Updated Name"

def test_update_password_happy_path(client):
    client.post("/api/auth/register", json={"name": "Pass User", "email": "pass@example.com", "password": "Password!123", "role": "member", "contact": "123"})
    client.post("/api/auth/login", json={"email": "pass@example.com", "password": "Password!123"})
    
    inputs = {"current_password": "Password!123", "new_password": "NewPassword!123"}
    response = client.put("/api/auth/password", json=inputs)
    
    result = "Success" if response.status_code == 200 else "Fail"
    print_test_result("PUT /api/auth/password (Happy Path)", inputs, 200, response.status_code, result, response)
    assert response.status_code == 200

def test_get_users_admin_happy_path(client):
    client.post("/api/auth/register", json={"name": "Admin User", "email": "admin@example.com", "password": "Password!123", "role": "admin", "contact": "123"})
    client.post("/api/auth/login", json={"email": "admin@example.com", "password": "Password!123"})
    
    # Enforce RBAC validation for administrative resource access
    response = client.get("/api/auth/users")
    
    result = "Success" if response.status_code == 200 else "Fail"
    print_test_result("GET /api/auth/users (Happy Path)", "None", 200, response.status_code, result, response)
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_get_users_unauthorized_negative(client):
    client.post("/api/auth/register", json={"name": "Member User", "email": "member@example.com", "password": "Password!123", "role": "member", "contact": "123"})
    client.post("/api/auth/login", json={"email": "member@example.com", "password": "Password!123"})
    
    response = client.get("/api/auth/users")
    
    result = "Success" if response.status_code == 403 else "Fail"
    print_test_result("GET /api/auth/users (Negative - Forbidden)", "None", 403, response.status_code, result, response)
    assert response.status_code == 403

def test_logout_happy_path(client):
    client.post("/api/auth/register", json={"name": "Logout User", "email": "logout@example.com", "password": "Password!123", "role": "member", "contact": "123"})
    client.post("/api/auth/login", json={"email": "logout@example.com", "password": "Password!123"})
    
    response = client.post("/api/auth/logout")
    
    result = "Success" if response.status_code == 200 else "Fail"
    print_test_result("POST /api/auth/logout (Happy Path)", "None", 200, response.status_code, result, response)
    assert response.status_code == 200
    assert "session_token" not in response.cookies or not response.cookies.get("session_token")
