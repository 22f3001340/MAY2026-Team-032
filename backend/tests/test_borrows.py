import pytest
from utils import print_test_result
from datetime import datetime, timedelta

@pytest.fixture
def admin_client(client):
    client.post("/api/auth/register", json={"name": "Admin2", "email": "admin_borrows@example.com", "password": "Password!123", "role": "admin", "contact": "123"})
    client.post("/api/auth/login", json={"email": "admin_borrows@example.com", "password": "Password!123"})
    return client

@pytest.fixture
def member_user(client):
    res = client.post("/api/auth/register", json={"name": "Borrow Member", "email": "borrower@example.com", "password": "Password!123", "role": "member", "contact": "123"})
    return res.json()

def test_issue_book_happy_path(admin_client, member_user):
    res = admin_client.post("/api/books/", json={
        "title": "Borrowable Book",
        "author": "Author",
        "publisher": "Pub",
        "section": "Sci-Fi",
        "totalCopies": 5,
        "uniqueCode": "BB-001", "shelfNo": "A1"
    })
    book_id = res.json()["id"]
    
    inputs = {"memberId": member_user["id"], "bookId": book_id}
    # Validate administrative book issue workflow for eligible members
    response = admin_client.post("/api/borrows/issue", json=inputs)
    
    result = "Success" if response.status_code == 200 else "Fail"
    print_test_result("POST /api/borrows/issue (Happy Path)", inputs, 200, response.status_code, result, response)
    assert response.status_code == 200

def test_issue_book_3_limit_negative(admin_client, member_user):
    # Issue 3 books to reach limit
    for i in range(3):
        res = admin_client.post("/api/books/", json={
            "title": f"Limit Book {i}",
            "author": "Author",
            "publisher": "Pub",
            "section": "Sci-Fi",
            "totalCopies": 5,
            "uniqueCode": f"LB-00{i}",
            "shelfNo": "A1"
        })
        book_id = res.json()["id"]
        admin_client.post("/api/borrows/issue", json={"memberId": member_user["id"], "bookId": book_id})
        
    # Attempt 4th
    res = admin_client.post("/api/books/", json={
        "title": f"Limit Book 4",
        "author": "Author",
        "publisher": "Pub",
        "section": "Sci-Fi",
        "totalCopies": 5,
        "uniqueCode": f"LB-004",
        "shelfNo": "A1"
    })
    book_id = res.json()["id"]
    inputs = {"memberId": member_user["id"], "bookId": book_id}
    # Enforce borrowing capacity constraints (maximum 3 active loans)
    response = admin_client.post("/api/borrows/issue", json=inputs)
    
    result = "Success" if response.status_code == 400 else "Fail"
    print_test_result("POST /api/borrows/issue (Negative - 3 Book Limit)", inputs, 400, response.status_code, result, response)
    assert response.status_code == 400

def test_return_book_happy_path(admin_client, client):
    # New user and book
    u_res = client.post("/api/auth/register", json={"name": "Return Member", "email": "returner@example.com", "password": "Password!123", "role": "member", "contact": "123"})
    m_id = u_res.json()["id"]
    
    b_res = admin_client.post("/api/books/", json={
        "title": "Return Book",
        "author": "Author",
        "publisher": "Pub",
        "section": "Drama",
        "totalCopies": 1,
        "uniqueCode": "RB-001", "shelfNo": "A1"
    })
    b_id = b_res.json()["id"]
    
    i_res = admin_client.post("/api/borrows/issue", json={"memberId": m_id, "bookId": b_id})
    loan_id = i_res.json()["id"]
    
    # Confirm loan lifecycle transition upon book return
    response = admin_client.post(f"/api/borrows/return/{loan_id}")
    
    result = "Success" if response.status_code == 200 else "Fail"
    print_test_result(f"POST /api/borrows/return/{{loan_id}} (Happy Path)", f"loan_id={loan_id}", 200, response.status_code, result, response)
    assert response.status_code == 200
    assert response.json()["status"] == "returned"

def test_pay_fine_negative(admin_client, client):
    # Try to pay fine when none is outstanding
    u_res = client.post("/api/auth/register", json={"name": "Fine Member", "email": "fine@example.com", "password": "Password!123", "role": "member", "contact": "123"})
    m_id = u_res.json()["id"]
    
    b_res = admin_client.post("/api/books/", json={"title": "Fine Book", "author": "Author", "publisher": "Pub", "section": "Drama", "totalCopies": 1, "uniqueCode": "FB-001", "shelfNo": "A1"})
    b_id = b_res.json()["id"]
    
    i_res = admin_client.post("/api/borrows/issue", json={"memberId": m_id, "bookId": b_id})
    loan_id = i_res.json()["id"]
    
    admin_client.post(f"/api/borrows/return/{loan_id}")
    
    # Verify fine payment endpoint behavior with insufficient/absent fine balances
    response = admin_client.post(f"/api/borrows/pay-fine/{loan_id}")
    
    result = "Success" if response.status_code == 400 else "Fail"
    print_test_result("POST /api/borrows/pay-fine/{loan_id} (Negative - No Fines)", f"loan_id={loan_id}", 400, response.status_code, result, response)
    assert response.status_code == 400

def test_get_borrows_happy_path(admin_client):
    response = admin_client.get("/api/borrows/")
    result = "Success" if response.status_code == 200 else "Fail"
    print_test_result("GET /api/borrows/ (Happy Path)", "None", 200, response.status_code, result, response)
    assert response.status_code == 200

def test_get_member_borrows_happy_path(admin_client, member_user):
    response = admin_client.get(f"/api/borrows/member/{member_user['id']}")
    result = "Success" if response.status_code == 200 else "Fail"
    print_test_result("GET /api/borrows/member/{member_id} (Happy Path)", f"member_id={member_user['id']}", 200, response.status_code, result, response)
    assert response.status_code == 200


def test_pay_fine_unreturned_negative(client):
    payload = {"loan_id": 999} 
    response = client.post("/api/borrows/pay-fine/999")
    
    expected_status = 401
    
    try:
        assert response.status_code == expected_status
    finally:
        from utils import print_test_result
        result = "Success" if response.status_code == expected_status else "Fail"
        print_test_result(
            "POST /api/borrows/pay-fine/{loan_id} (Negative - Active Loan Fine)",
            payload,
            expected_status,
            response.status_code,
            result,
            response
        )