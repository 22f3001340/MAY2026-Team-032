from datetime import datetime, timedelta
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status, Request, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy import select, func

import models
import schemas
from database import get_db
from auth_dependency import get_current_user, require_admin

from config import settings
from rate_limiter import limiter
from cache import redis_client

router = APIRouter(
    prefix="/api/borrows",
    tags=["Circulation"]
)

def invalidate_catalog_cache():
    for key in redis_client.scan_iter("books_catalog_*"):
        redis_client.delete(key)


@router.post("/issue", response_model=schemas.BorrowRecordResponse)
@limiter.limit("10/minute")
def issue_book(request: Request, borrow_data: schemas.BorrowRecordCreate, background_tasks: BackgroundTasks, db: Session = Depends(get_db), current_user: models.User = Depends(require_admin)):
    """
    Executes a book checkout transaction.
    
    Implements a strict pessimistic locking protocol (FOR UPDATE) on both the User and Book 
    entities to prevent concurrent borrowing limits bypass and inventory race conditions. 
    Enforces active loan limits and outstanding fine thresholds before successfully logging 
    the transaction and enqueueing asynchronous notification emails.
    """
    try:
        # Lock User to prevent concurrent limit bypass
        user = db.execute(
            select(models.User)
            .where(models.User.id == borrow_data.memberId)
            .with_for_update()
        ).scalar_one_or_none()
        
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Member is inactive or deleted and cannot borrow books"
            )
        
        # Aggregate cumulative fines for completed records to evaluate eligibility
        total_fines = db.query(func.sum(models.BorrowRecord.fineAmount)).filter(
            models.BorrowRecord.memberId == user.id, 
            models.BorrowRecord.status == 'returned'
        ).scalar() or 0.0
        
        if total_fines > 50.0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, 
                detail="Outstanding fines exceed the maximum allowed limit. Please clear dues before borrowing."
            )
            
        active_borrows_count = db.query(models.BorrowRecord).filter(
            models.BorrowRecord.memberId == user.id,
            models.BorrowRecord.status == 'active'
        ).count()
        
        if active_borrows_count >= 3:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User has reached the maximum allowed active borrows of 3."
            )
            
        # Lock the book row to prevent race conditions during issue
        book = db.execute(
            select(models.Book)
            .where(models.Book.id == borrow_data.bookId)
            .with_for_update()
        ).scalar_one_or_none()
        
        if not book:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
            
        if not book.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Book is currently inactive or deleted")
            
        if book.availableCopies <= 0:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No copies available for this book")
            
        now = datetime.utcnow()
        if borrow_data.custom_due_date:
            if current_user.role != 'admin':
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN, 
                    detail="Only admins can set a custom due date"
                )
            due_date = borrow_data.custom_due_date
        else:
            due_date = now + timedelta(days=14)
        
        new_borrow = models.BorrowRecord(
            memberId=user.id,
            bookId=book.id,
            issueDate=now,
            dueDate=due_date,
            status='active'
        )
        
        # Decrease available copies
        book.availableCopies -= 1
        
        activity_log = models.ActivityLog(
            type="ISSUE",
            bookCode=book.uniqueCode,
            memberCode=user.memberCode,
            timestamp=now,
            details=f"Book '{book.title}' (Code: {book.uniqueCode}) issued to member '{user.name}'."
        )
        
        # Queue borrow record for atomic commit to prevent split-brain state
        db.add(new_borrow)
        db.add(activity_log)
        db.commit()
        db.refresh(new_borrow)
        
        background_tasks.add_task(invalidate_catalog_cache)
        
        if user and user.email:
            from tasks import send_email_task
            send_email_task.delay(user.email, "Book Issued", f"You have successfully borrowed '{book.title}'.")
        
        return new_borrow
        
    except Exception as e:
        db.rollback()
        raise e

@router.post("/return/{loan_id}", response_model=schemas.BorrowRecordResponse)
@limiter.limit("10/minute")
def return_book(request: Request, loan_id: int, background_tasks: BackgroundTasks, db: Session = Depends(get_db), current_user: models.User = Depends(require_admin)):
    """
    Processes a book return transaction.
    
    Ensures data consistency by acquiring row-level locks on the User, Book, and BorrowRecord 
    in a deterministic order. Calculates late fines based on the due date delta, replenishes 
    available book inventory, and logs the return activity comprehensively.
    """
    try:
        borrow_record = db.query(models.BorrowRecord).filter(models.BorrowRecord.id == loan_id).first()
        if not borrow_record:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Borrow record not found")
            
        if borrow_record.status == 'returned':
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Book is already returned")
            
        # Lock in consistent order: User -> Book -> BorrowRecord
        user = db.query(models.User).filter(models.User.id == borrow_record.memberId).with_for_update().first()
        book = db.query(models.Book).filter(models.Book.id == borrow_record.bookId).with_for_update().first()
        borrow_record = db.query(models.BorrowRecord).filter(models.BorrowRecord.id == loan_id).with_for_update().first()
        
        if borrow_record.status == 'returned':
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Book is already returned")
            
        now = datetime.utcnow()
        borrow_record.returnDate = now
        borrow_record.status = 'returned'
        
        fine_amount = 0.0
        if now > borrow_record.dueDate:
            diff = now - borrow_record.dueDate
            days_late = diff.days
            # Round up to the next whole day if there are remaining seconds
            if diff.seconds > 0 or diff.microseconds > 0:
                days_late += 1
            # Compute linear fine progression based on configured daily penalty
            fine_amount = float(days_late * settings.FINE_PER_DAY)
            
        borrow_record.fineAmount = fine_amount
        
        # Increase book copies
        if book:
            book.availableCopies += 1
            
        details_str = f"Book returned."
        if fine_amount > 0:
            details_str += f" Fine collected: Rs. {fine_amount}."
            
        activity_log = models.ActivityLog(
            type="RETURN",
            bookCode=book.uniqueCode if book else None,
            memberCode=user.memberCode if user else None,
            timestamp=now,
            details=details_str
        )
        
        db.add(activity_log)
        db.commit()
        db.refresh(borrow_record)
        
        background_tasks.add_task(invalidate_catalog_cache)
        
        if user and user.email:
            from tasks import send_email_task
            send_email_task.delay(user.email, "Book Returned", f"You have successfully returned '{book.title}'.")
        
        return borrow_record
        
    except Exception as e:
        db.rollback()
        raise e

@router.post("/pay-fine/{loan_id}")
@limiter.limit("10/minute")
def pay_fine(request: Request, loan_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(require_admin)):
    """
    Processes the settlement of outstanding fines for a completed loan.
    
    Verifies that the book has been successfully returned and that a non-zero fine exists. 
    Applies row-level locks on the borrow record to prevent double-payment race conditions 
    before clearing the financial obligation and logging the transaction.
    """
    try:
        borrow_record = db.query(models.BorrowRecord).filter(models.BorrowRecord.id == loan_id).with_for_update().first()
        if not borrow_record:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Borrow record not found")
            
        if borrow_record.status != 'returned':
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot pay fine for a book that is not yet returned")
            
        if borrow_record.fineAmount <= 0:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No outstanding fine for this record")
            
        amount_paid = borrow_record.fineAmount
        borrow_record.fineAmount = 0.0
        
        activity_log = models.ActivityLog(
            type="FINE_PAYMENT",
            bookCode=None,
            memberCode=None,
            timestamp=datetime.utcnow(),
            details=f"Fine of Rs. {amount_paid} paid for loan ID {loan_id}."
        )
        
        db.add(activity_log)
        # Atomically commit payment status update to prevent race conditions
        db.commit()
        
        return {"message": f"Successfully paid fine of Rs. {amount_paid}"}
        
    except Exception as e:
        db.rollback()
        raise e

@router.get("/", response_model=schemas.PaginatedBorrowResponse)
def get_all_borrows(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_user: models.User = Depends(require_admin)):
    """
    Retrieves a paginated ledger of all global borrow records.
    
    Restricted to administrative access for auditing and aggregate circulation reporting.
    """
    query = db.query(models.BorrowRecord)
    total_count = query.count()
    records = query.offset(skip).limit(limit).all()
    page = (skip // limit) + 1 if limit > 0 else 1
    
    results = [schemas.BorrowRecordResponse.from_orm(r).dict() for r in records]
    return {"data": results, "total_count": total_count, "page": page}

@router.get("/member/{member_id}", response_model=schemas.PaginatedBorrowResponse)
def get_member_borrows(member_id: int, skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    """
    Retrieves a paginated transaction history for a specific library member.
    
    Enforces authorization to ensure members can only query their own historical 
    and active records, unless the requester holds elevated administrative privileges.
    """
    if current_user.role != "admin" and current_user.id != member_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access these records"
        )
        
    query = db.query(models.BorrowRecord).filter(models.BorrowRecord.memberId == member_id)
    total_count = query.count()
    records = query.offset(skip).limit(limit).all()
    page = (skip // limit) + 1 if limit > 0 else 1
    
    results = [schemas.BorrowRecordResponse.from_orm(r).dict() for r in records]
    return {"data": results, "total_count": total_count, "page": page}
