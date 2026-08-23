from datetime import datetime, timedelta
from typing import List, Optional
from pydantic import BaseModel

from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session

import models
import schemas
from database import get_db
from auth_dependency import get_current_user, require_admin, RoleChecker
from rate_limiter import limiter

MAX_RENEWALS = 2

router = APIRouter(
    prefix="/api/services",
    tags=["Services"]
)

# Request model for the rejection endpoint
class RejectionBody(BaseModel):
    rejectionReason: str

class ManualReminderBody(BaseModel):
    memberId: int
    bookId: int
    memberName: str
    bookTitle: str


@router.post("/renewals/request", response_model=schemas.RenewalRequestResponse)
@limiter.limit("10/minute")
def request_renewal(request: Request, renewal_data: schemas.RenewalRequestCreate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    """
    Submits a formal request to extend the due date of an active loan.
    
    Validates ownership of the active borrow record and enforces systemic renewal limits 
    (e.g., maximum renewals per book) before registering a pending request for administrative review.
    """
    
    if current_user.id != renewal_data.memberId:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot request a renewal for another member"
        )
        
    borrow_record = db.query(models.BorrowRecord).filter(models.BorrowRecord.id == renewal_data.loanId).first()
    
    if not borrow_record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Borrow record not found"
        )
        
    if borrow_record.memberId != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to renew this loan"
        )
        
    if borrow_record.renewals >= MAX_RENEWALS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail=f"Maximum of {MAX_RENEWALS} renewals allowed per book"
        )
        
    now = datetime.utcnow()
    
    new_request = models.RenewalRequest(
        loanId=borrow_record.id,
        memberId=borrow_record.memberId,
        bookId=borrow_record.bookId,
        requestDate=now,
        requestedDueDate=borrow_record.dueDate + timedelta(days=14),
        status='pending'
    )
    
    db.add(new_request)
    # Persist pending renewal intent for subsequent admin review cycle
    db.commit()
    db.refresh(new_request)
    
    return new_request

@router.put("/renewals/{request_id}/approve", response_model=schemas.RenewalRequestResponse)
@limiter.limit("10/minute")
def approve_renewal(request: Request, request_id: int, approve_data: Optional[schemas.RenewalApprove] = None, db: Session = Depends(get_db), current_user: models.User = Depends(require_admin)):
    """
    Processes the administrative approval of a pending renewal request.
    
    Acquires row-level locks on the renewal request and underlying loan record to prevent 
    concurrent modification anomalies. Applies the standard extension or an admin-overridden 
    custom due date, purges stale notification flags, and permanently logs the transaction.
    """
    try:
        renewal_req = db.query(models.RenewalRequest).filter(models.RenewalRequest.id == request_id).with_for_update().first()
        if not renewal_req:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Renewal request not found")
            
        renewal_req.status = 'approved'
        
        borrow_record = db.query(models.BorrowRecord).filter(models.BorrowRecord.id == renewal_req.loanId).with_for_update().first()
        if borrow_record:
            if borrow_record.status != 'active':
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot renew a book that is no longer active")
                
            if approve_data and approve_data.custom_due_date:
                if current_user.role != 'admin':
                    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only admins can set a custom due date")
                borrow_record.dueDate = approve_data.custom_due_date
            else:
                borrow_record.dueDate = renewal_req.requestedDueDate
            borrow_record.renewals += 1
            
            # Purge stale notification queue to trigger fresh issuance on new due date
            db.query(models.Notification).filter(
                models.Notification.borrowId == borrow_record.id,
                models.Notification.type == 'due_soon'
            ).delete()
            
            # Log the activity
            book = db.query(models.Book).filter(models.Book.id == borrow_record.bookId).first()
            user = db.query(models.User).filter(models.User.id == borrow_record.memberId).first()
            
            activity_log = models.ActivityLog(
                type="RENEWAL",
                bookCode=book.uniqueCode if book else None,
                memberCode=user.memberCode if user else None,
                timestamp=datetime.utcnow(),
                details=f"Renewal request approved. New due date: {borrow_record.dueDate.strftime('%Y-%m-%d %H:%M')}"
            )
            db.add(activity_log)
            
        # Atomic transaction commit to serialize renewal state and audit log
        db.commit()
        db.refresh(renewal_req)
        
        return renewal_req
    except Exception as e:
        db.rollback()
        raise e
        
@router.put("/renewals/{request_id}/reject", response_model=schemas.RenewalRequestResponse)
@limiter.limit("10/minute")
def reject_renewal(request: Request, request_id: int, rejection_body: RejectionBody, db: Session = Depends(get_db), current_user: models.User = Depends(require_admin)):
    """
    Formally rejects a pending renewal request.
    
    Updates the request state to rejected and persists the administrative justification 
    (rejection reason) for user visibility and compliance auditing.
    """
    renewal_req = db.query(models.RenewalRequest).filter(models.RenewalRequest.id == request_id).first()
    if not renewal_req:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Renewal request not found")
        
    renewal_req.status = 'rejected'
    renewal_req.rejectionReason = rejection_body.rejectionReason
    
    # Finalize rejection state and persist rationale for future audit trail
    db.commit()
    db.refresh(renewal_req)
    
    return renewal_req

@router.get("/renewals", response_model=List[schemas.RenewalRequestResponse])
def get_renewals(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_user: models.User = Depends(RoleChecker(["admin"]))):
    """
    Retrieves a paginated list of all pending renewal requests.
    
    Designed for administrative dashboards to facilitate bulk review and processing 
    of outstanding circulation extension requests.
    """
    renewals = db.query(models.RenewalRequest).filter(models.RenewalRequest.status == "pending").offset(skip).limit(limit).all()
    return renewals

    # Trigger reminders moved to Celery Tasks

@router.post("/reminders/send")
@limiter.limit("10/minute")
def send_manual_reminder(request: Request, body: ManualReminderBody, db: Session = Depends(get_db), current_user: models.User = Depends(require_admin)):
    """
    Manually sends a reminder email to a user and logs an in-app notification.
    """
    user = db.query(models.User).filter(models.User.id == body.memberId).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
        
    notification = models.Notification(
        memberId=body.memberId,
        bookId=body.bookId,
        type="due_soon",
        message=f"Manual reminder: Please return {body.bookTitle}.",
        sentAt=datetime.utcnow(),
        readStatus=False
    )
    db.add(notification)
    db.commit()
    
    if user.email:
        from tasks import send_email_task
        send_email_task.delay(
            user.email,
            "Book Return Reminder",
            f"Dear {body.memberName}, this is a reminder to return your book: {body.bookTitle}."
        )
        
    return {"message": "Reminder sent successfully"}


@router.get("/notifications/member/{member_id}", response_model=List[schemas.NotificationResponse])
def get_member_notifications(member_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    """
    Retrieves the chronological notification inbox for a specific library member.
    
    Enforces strict access control, ensuring users can only query their personal 
    notification history unless operating with elevated administrative privileges.
    """
    if current_user.role != "admin" and current_user.id != member_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access these notifications"
        )
        
    notifications = db.query(models.Notification).filter(
        models.Notification.memberId == member_id
    ).order_by(models.Notification.sentAt.desc()).all()
    
    return notifications

@router.put("/notifications/{notification_id}/read", response_model=schemas.NotificationResponse)
def mark_notification_read(notification_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    """
    Updates the read status of a specific system notification.
    
    Validates ownership of the notification payload to prevent unauthorized cross-member 
    status manipulation before committing the state mutation.
    """
    notification = db.query(models.Notification).filter(models.Notification.id == notification_id).first()
    if not notification:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found")
        
    if notification.memberId != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only mark your own notifications as read"
        )
        
    notification.readStatus = True
    db.commit()
    db.refresh(notification)
    
    return notification
