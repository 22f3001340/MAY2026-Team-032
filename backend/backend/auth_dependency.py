import hashlib
from fastapi import Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from datetime import datetime

import models
from database import get_db
from cache import redis_client

def get_current_user(request: Request, db: Session = Depends(get_db)):
    token = request.cookies.get("session_token")
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
        
    # CSRF protection check
    if request.method in ["POST", "PUT", "DELETE", "PATCH"]:
        csrf_token_header = request.headers.get("X-CSRF-Token")
        csrf_token_cookie = request.cookies.get("csrf_token")
        if not csrf_token_header or not csrf_token_cookie or csrf_token_header != csrf_token_cookie:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="CSRF token missing or invalid"
            )

    hashed_token = hashlib.sha256(token.encode()).hexdigest()
    
    # Try Redis first
    redis_key = f"session:{hashed_token}"
    user_id_str = redis_client.get(redis_key)
    
    if user_id_str:
        user = db.query(models.User).filter(models.User.id == int(user_id_str)).first()
    else:
        user = db.query(models.User).filter(models.User.session_token == hashed_token).first()
        if user and user.session_expiry and user.session_expiry > datetime.utcnow():
            redis_client.setex(redis_key, 86400, user.id)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired session"
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Account has been deactivated or deleted"
        )
        
    if user.session_expiry and user.session_expiry < datetime.utcnow():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session expired"
        )
        
    return user

def require_admin(current_user: models.User = Depends(get_current_user)):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    return current_user

class RoleChecker:
    def __init__(self, allowed_roles: list):
        self.allowed_roles = allowed_roles

    def __call__(self, user: models.User = Depends(get_current_user)):
        if user.role not in self.allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Operation not permitted"
            )
        return user
