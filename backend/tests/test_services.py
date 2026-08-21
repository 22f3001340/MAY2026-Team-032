import pytest
from utils import print_test_result

@pytest.fixture
def setup_services(client):
    # Register and login Admin
    client.post("/api/auth/register", json={"name": "Admin Srv", "email": "admin_srv@example.com", "password": "Password!123", "role": "admin", "contact": "123"})
    client.post("/api/auth/login", json={"email": "admin_srv@example.com", "password": "Password!123"})
    
    # Create Book as Admin
    b_res = client.post("/api/books/", json={"title": "Srv Book", "author": "Author", "publisher": "Pub", "section": "Tech", "totalCopies": 5, "uniqueCode": "SRVB-001", "shelfNo": "A1"})
    b_id = b_res.json()["id"]
    
    # Register Member
    res_m = client.post("/api/auth/register", json={"name": "Member Srv", "email": "member_srv@example.com", "password": "Password!123", "role": "member", "contact": "123"})
    m_id = res_m.json()["id"]
    
    # Issue loan as Admin
    i_res = client.post("/api/borrows/issue", json={"memberId": m_id, "bookId": b_id})
    loan_id = i_res.json()["id"]
    
    return client, m_id, loan_id, b_id

def test_request_renewal_happy_path(setup_services):
    client, m_id, loan_id, b_id = setup_services
    # Login as Member
    client.post("/api/auth/login", json={"email": "member_srv@example.com", "password": "Password!123"})
    
    inputs = {"memberId": m_id, "loanId": loan_id, "bookId": b_id}
    # Initiate loan renewal request within service layer
    response = client.post("/api/services/renewals/request", json=inputs)
    
    result = "Success" if response.status_code == 200 else "Fail"
    print_test_result("POST /api/services/renewals/request (Happy Path)", inputs, 200, response.status_code, result, response)
    assert response.status_code == 200


def test_approve_renewal_happy_path(setup_services):
    client, m_id, loan_id, b_id = setup_services
    
    # Request as Member
    client.post("/api/auth/login", json={"email": "member_srv@example.com", "password": "Password!123"})
    req_res = client.post("/api/services/renewals/request", json={"memberId": m_id, "loanId": loan_id, "bookId": b_id})
    renewal_id = req_res.json()["id"]
    
    # Approve as Admin
    client.post("/api/auth/login", json={"email": "admin_srv@example.com", "password": "Password!123"})
    inputs = {"status": "approved"}
    # Authorize loan renewal extension through administrative approval workflow
    response = client.put(f"/api/services/renewals/{renewal_id}/approve", json=inputs)
    
    result = "Success" if response.status_code == 200 else "Fail"
    print_test_result("PUT /api/services/renewals/{id}/approve (Happy Path)", inputs, 200, response.status_code, result, response)
    assert response.status_code == 200

def test_reject_renewal_happy_path(client):
    # Setup fresh admin and member for this test specifically
    client.post("/api/auth/register", json={"name": "Admin Srv 2", "email": "admin_srv2@example.com", "password": "Password!123", "role": "admin", "contact": "123"})
    client.post("/api/auth/login", json={"email": "admin_srv2@example.com", "password": "Password!123"})
    b_res = client.post("/api/books/", json={"title": "Srv Book 2", "author": "Author", "publisher": "Pub", "section": "Tech", "totalCopies": 5, "uniqueCode": "SRVB-002", "shelfNo": "A1"})
    b_id = b_res.json()["id"]
    
    res_m = client.post("/api/auth/register", json={"name": "Member Srv 2", "email": "member_srv2@example.com", "password": "Password!123", "role": "member", "contact": "123"})
    m_id = res_m.json()["id"]
    
    i_res = client.post("/api/borrows/issue", json={"memberId": m_id, "bookId": b_id})
    loan_id = i_res.json()["id"]
    
    # Member requests renewal
    client.post("/api/auth/login", json={"email": "member_srv2@example.com", "password": "Password!123"})
    req_res = client.post("/api/services/renewals/request", json={"memberId": m_id, "loanId": loan_id, "bookId": b_id})
    renewal_id = req_res.json()["id"]
    
    # Admin rejects renewal
    client.post("/api/auth/login", json={"email": "admin_srv2@example.com", "password": "Password!123"})
    inputs = {"status": "rejected", "rejectionReason": "Not allowed"}
    # Enforce policy rejection criteria for renewal requests
    response = client.put(f"/api/services/renewals/{renewal_id}/reject", json=inputs)
    
    result = "Success" if response.status_code == 200 else "Fail"
    print_test_result("PUT /api/services/renewals/{id}/reject (Reject Path)", inputs, 200, response.status_code, result, response)
    assert response.status_code == 200

def test_get_member_notifications_happy_path(setup_services):
    client, m_id, loan_id, b_id = setup_services
    # Login as member
    client.post("/api/auth/login", json={"email": "member_srv@example.com", "password": "Password!123"})
    
    inputs = None
    # Retrieve member-specific notification feeds via dedicated service endpoint
    response = client.get(f"/api/services/notifications/member/{m_id}")
    
    result = "Success" if response.status_code == 200 else "Fail"
    print_test_result("GET /api/services/notifications/member/{memberId} (Happy Path)", inputs, 200, response.status_code, result, response)
    assert response.status_code == 200

def test_mark_notification_read_negative(setup_services):
    client, m_id, loan_id, b_id = setup_services
    client.post("/api/auth/login", json={"email": "member_srv@example.com", "password": "Password!123"})
    
    # Try to mark non-existent notification
    inputs = None
    response = client.put("/api/services/notifications/99999/read")
    
    result = "Success" if response.status_code == 404 else "Fail"
    print_test_result("PUT /api/services/notifications/{id}/read (Negative - Not Found)", inputs, 404, response.status_code, result, response)
    assert response.status_code == 404
