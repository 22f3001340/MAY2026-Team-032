import pytest
from datetime import datetime, timedelta
from utils import print_test_result

def test_borrows_edge_cases(client):
    # Setup users and books
    # Member 1
    m_res = client.post("/api/auth/register", json={"name": "Edge Member", "email": "edge@example.com", "password": "Password!123", "role": "member", "contact": "123"})
    m_id = m_res.json()["id"]
    
    client.post("/api/auth/register", json={"name": "Admin2", "email": "admin_borrows@example.com", "password": "Password!123", "role": "admin", "contact": "123"})
    client.post("/api/auth/login", json={"email": "admin_borrows@example.com", "password": "Password!123"})
    
    # Book 1 (for overdue)
    b_res = client.post("/api/books/", json={"title": "Edge Book", "author": "Auth", "publisher": "Pub", "section": "A", "totalCopies": 5, "uniqueCode": "EDGE-1", "shelfNo": "1"})
    b_id = b_res.json()["id"]
    
    # Issue book not found
    client.post("/api/auth/login", json={"email": "admin_borrows@example.com", "password": "Password!123"}) # Ensure admin
    # Verify API resilience when referencing non-existent catalog resources
    res = client.post("/api/borrows/issue", json={"memberId": m_id, "bookId": 999999})
    assert res.status_code == 404
    
    # Issue book to member with custom due date in the past
    past_date = (datetime.utcnow() - timedelta(days=5)).isoformat()
    i_res = client.post("/api/borrows/issue", json={"memberId": m_id, "bookId": b_id, "custom_due_date": past_date})
    loan_id = i_res.json()["id"]
    
    # Pay fine active loan negative
    res = client.post(f"/api/borrows/pay-fine/{loan_id}")
    assert res.status_code == 400
    
    # Return overdue book (Happy path for fine calculation)
    res = client.post(f"/api/borrows/return/{loan_id}")
    assert res.status_code == 200
    assert res.json()["fineAmount"] > 0
    
    # Return already returned book
    # Validate system rejection of idempotent state transition requests for already-returned items
    res = client.post(f"/api/borrows/return/{loan_id}")
    assert res.status_code == 400
    
    # Pay fine happy path
    res = client.post(f"/api/borrows/pay-fine/{loan_id}")
    assert res.status_code == 200
    
def test_services_edge_cases(client):
    # Setup users
    m1_res = client.post("/api/auth/register", json={"name": "Srv Edge 1", "email": "srv_edge1@example.com", "password": "Password!123", "role": "member", "contact": "123"})
    m1_id = m1_res.json()["id"]
    
    m2_res = client.post("/api/auth/register", json={"name": "Srv Edge 2", "email": "srv_edge2@example.com", "password": "Password!123", "role": "member", "contact": "123"})
    m2_id = m2_res.json()["id"]
    
    # Log in as member 1 to hit the get notifications for member 2 negative
    client.post("/api/auth/login", json={"email": "srv_edge1@example.com", "password": "Password!123"})
    # Enforce RBAC isolation for cross-member resource retrieval
    res = client.get(f"/api/services/notifications/member/{m2_id}")
    assert res.status_code == 403
    
    # To test mark notification read happy path, we need a notification.
    # We can trigger one by requesting renewal as member 1, then having admin approve it (this creates an activity log, but not a notification directly).
    # Wait, getting a notification directly through DB session:
    pass

def test_services_notification_db(db_session, client):
    import models
    from datetime import datetime
    
    # Create member
    m1_res = client.post("/api/auth/register", json={"name": "Srv Edge 3", "email": "srv_edge3@example.com", "password": "Password!123", "role": "member", "contact": "123"})
    m1_id = m1_res.json()["id"]
    
    # Add notification directly via DB
    n = models.Notification(memberId=m1_id, type="info", message="test", sentAt=datetime.utcnow(), readStatus=False)
    db_session.add(n)
    db_session.commit()
    db_session.refresh(n)
    
    # Log in as member 1
    client.post("/api/auth/login", json={"email": "srv_edge3@example.com", "password": "Password!123"})
    
    # Mark read happy path
    # Validate notification status update workflow with direct database seeding
    res = client.put(f"/api/services/notifications/{n.id}/read")
    assert res.status_code == 200
    assert res.json()["readStatus"] == True
    
    # Get notifications for another member negative
    # Wait, the previous test handled it.
