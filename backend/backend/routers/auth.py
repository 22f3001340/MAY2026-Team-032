import secrets
import hashlib
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status, Response, Request
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from pydantic import BaseModel

import models
import schemas
from database import get_db
from auth_dependency import get_current_user, RoleChecker
from rate_limiter import limiter
from cache import redis_client
from typing import List
import re
import uuid

router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"]
)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class LoginRequest(BaseModel):
    email: str
    password: str

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

@router.post("/register", response_model=schemas.UserResponse)
@limiter.limit("5/minute")
def register(request: Request, user: schemas.UserCreate, db: Session = Depends(get_db)):
    """
    Registers a new user in the system.
    
    Validates password complexity requirements and ensures email uniqueness. 
    Passwords are bcrypt-hashed before persistence. Generates a unique member code 
    for library identification.
    """
    # Enforce password complexity policy to mitigate credential stuffing attacks
    if len(user.password) < 8 or not re.search(r"[!@#$%^&*(),.?\":{}|<>]", user.password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must be at least 8 characters long and contain a special character"
        )

    # Check for existing email record to ensure data integrity
    db_user = db.query(models.User).filter(models.User.email == user.email).first()
    if db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    user_data = user.dict()
    user_data["password"] = get_password_hash(user_data["password"])
    
    # Generate a unique, cryptographically distinct member identifier
    user_data["memberCode"] = f"LIB-{uuid.uuid4().hex[:8].upper()}"
    
    new_user = models.User(**user_data)
    db.add(new_user)
    # Execute atomic transaction to persist new user record
    try:
        db.commit()
        db.refresh(new_user)
    except Exception as e:
        # Revert state on failure to maintain database consistency
        db.rollback()
        raise e
    
    return new_user

@router.post("/login", response_model=schemas.UserResponse)
@limiter.limit("5/minute")
def login(request: Request, login_data: LoginRequest, response: Response, db: Session = Depends(get_db)):
    """
    Authenticates a user and provisions a secure session.
    
    Verifies credentials against the bcrypt-hashed stored password. Upon success, generates 
    a cryptographically secure hex token, stores its SHA-256 hash in the database, 
    caches the session in Redis for low-latency validation, and issues HttpOnly cookies to mitigate XSS risks.
    """
    user = db.query(models.User).filter(models.User.email == login_data.email).first()
    
    if not user or not verify_password(login_data.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account has been deactivated or deleted. Contact the administrator."
        )
        
    token = secrets.token_hex(32)
    hashed_token = hashlib.sha256(token.encode()).hexdigest()
    user.session_token = hashed_token
    user.session_expiry = datetime.utcnow() + timedelta(days=1)
    db.commit()
    
    # Cache session in Redis to support distributed stateless authentication
    redis_client.setex(f"session:{hashed_token}", 86400, user.id)
    
    csrf_token = secrets.token_hex(16)
    
    response.set_cookie(key="session_token", value=token, httponly=True, samesite="strict")
    response.set_cookie(key="csrf_token", value=csrf_token, httponly=False, samesite="strict")
    
    return user

@router.post("/logout")
def logout(response: Response, current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    Terminates the current user's session securely.
    
    Invalidates the session token in the database, removes the corresponding entry 
    from the Redis cache, and clears the client-side authentication cookies.
    """
    if current_user.session_token:
        redis_client.delete(f"session:{current_user.session_token}")

    current_user.session_token = None
    db.commit()
    
    response.delete_cookie("session_token")
    response.delete_cookie("csrf_token")
    
    return {"message": "Successfully logged out"}

@router.get("/me", response_model=schemas.UserResponse)
def get_me(current_user: models.User = Depends(get_current_user)):
    """Retrieve the current authenticated user profile."""
    return current_user

@router.patch("/me", response_model=schemas.UserResponse)
def update_me(update_data: schemas.UserUpdate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    """Update current user profile info."""
    if update_data.name is not None:
        current_user.name = update_data.name
    if update_data.contact is not None:
        current_user.contact = update_data.contact
    
    db.commit()
    db.refresh(current_user)
    return current_user

@router.put("/password")
def update_password(passwords: schemas.UserPasswordUpdate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    """Update current user password."""
    if not verify_password(passwords.current_password, current_user.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Current password incorrect")
        
    if len(passwords.new_password) < 8 or not re.search(r"[!@#$%^&*(),.?\":{}|<>]", passwords.new_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must be at least 8 characters long and contain a special character"
        )
        
    current_user.password = get_password_hash(passwords.new_password)
    db.commit()
    return {"message": "Password successfully updated"}

@router.get("/users", response_model=List[schemas.UserResponse])
def get_users(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_user: models.User = Depends(RoleChecker(["admin"]))):
    """Retrieve all users from the database."""
    users = db.query(models.User).offset(skip).limit(limit).all()
    return users

@router.delete("/users/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(RoleChecker(["admin"]))):
    """
    Soft-deletes a member account.

    Rather than physically removing the row (which would orphan borrow records,
    fines, notifications and renewal requests), the member is flagged inactive.
    The account is excluded from the member directory and can no longer log in,
    while historical records remain intact for auditing.
    """
    target = db.query(models.User).filter(models.User.id == user_id).first()

    if not target:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    if target.id == current_user.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You cannot delete your own account")

    if target.role == 'admin':
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Admin accounts cannot be deleted")

    if target.is_active is False:
        return {"message": "Member already deleted"}

    # Block deletion while the member still holds books — orphaned active loans
    # would leave books "checked out" with no accountable borrower.
    active_loans = db.query(models.BorrowRecord).filter(
        models.BorrowRecord.memberId == user_id,
        models.BorrowRecord.status.in_(['active', 'overdue'])
    ).count()
    if active_loans > 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete a member with active loans. Return all books before deleting."
        )

    # Auto-reject any pending renewal requests so they are not left dangling.
    db.query(models.RenewalRequest).filter(
        models.RenewalRequest.memberId == user_id,
        models.RenewalRequest.status == 'pending'
    ).update({"status": "rejected", "rejectionReason": "Member account deleted"})

    # Revoke any live session so the member cannot keep using the API.
    if target.session_token:
        redis_client.delete(f"session:{target.session_token}")
        target.session_token = None
        target.session_expiry = None

    target.is_active = False
    db.commit()

    return {"message": "Member successfully deleted"}
