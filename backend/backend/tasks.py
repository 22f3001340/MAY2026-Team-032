import os
import logging
from datetime import date, datetime, timedelta
from celery import Celery
from celery.schedules import crontab
import smtplib
from email.message import EmailMessage
from email.mime.text import MIMEText

from database import SessionLocal
from models import BorrowRecord, Notification, User
from config import settings

celery_app = Celery('tasks', broker=os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0")) # Configure distributed Celery task broker via Redis backend

celery_app.conf.timezone = 'UTC'
celery_app.conf.beat_schedule = {
    'process-overdue-fines-midnight': {
        'task': 'tasks.process_overdue_fines',
        'schedule': crontab(hour=0, minute=0),
    },
    'trigger-reminders-daily': {
        'task': 'tasks.trigger_reminders',
        'schedule': crontab(hour=8, minute=0),
    },
    'daily-overdue-reminders': {
        'task': 'tasks.daily_overdue_reminders_task',
        'schedule': crontab(hour=8, minute=0),
    },
}

@celery_app.task
def process_overdue_fines():
    db = SessionLocal()
    try:
        overdue_records = db.query(BorrowRecord).filter(
            BorrowRecord.status == 'active',
            BorrowRecord.dueDate < datetime.utcnow().date()
        ).with_for_update().all() # Pessimistic locking for concurrent financial calculation data integrity

        for record in overdue_records:
            # Handle potential datetime vs date subtraction TypeErrors gracefully
            try:
                days_overdue = (datetime.utcnow().date() - record.dueDate).days
            except TypeError:
                days_overdue = (datetime.utcnow().date() - record.dueDate.date()).days
                
            record.fineAmount = float(days_overdue * settings.FINE_PER_DAY)
            
        db.commit()
        return f"Processed {len(overdue_records)} overdue records."
    except Exception as e:
        db.rollback()
        logging.error(f"Error processing overdue fines: {e}", exc_info=True)
    finally:
        db.close()

def send_email(to_email: str, subject: str, body: str):
    # Mock SMTP integration for now
    logging.info(f"Sending Email to {to_email} | Subject: {subject} | Body: {body}")

@celery_app.task(bind=True)
def send_email_task(self, to_email: str, subject: str, body: str):
    smtp_email = os.getenv("SMTP_EMAIL")
    smtp_password = os.getenv("SMTP_PASSWORD")
    if not smtp_email or not smtp_password:
        logging.warning("SMTP credentials not set. Email not sent.")
        return
        
    msg = MIMEText(body)
    msg['Subject'] = subject
    msg['From'] = smtp_email
    msg['To'] = to_email

    try:
        with smtplib.SMTP('smtp.gmail.com', 587) as server: # Established encrypted SMTP relay session for notification delivery
            server.starttls()
            server.login(smtp_email, smtp_password)
            server.send_message(msg)
        logging.info(f"Email sent to {to_email}")
    except Exception as e:
        logging.error(f"Failed to send email: {e}")

@celery_app.task
def daily_overdue_reminders_task():
    db = SessionLocal()
    try:
        now = datetime.utcnow()
        tomorrow_date = (now + timedelta(days=1)).date()
        
        active_loans = db.query(BorrowRecord).filter(BorrowRecord.status == 'active').all()
        for loan in active_loans:
            loan_date = loan.dueDate.date()
            if loan_date <= tomorrow_date:
                user = db.query(User).filter(User.id == loan.memberId).first()
                if user and user.email:
                    send_email_task.delay(
                        user.email,
                        "Overdue/Due Soon Reminder",
                        f"Your book loan for Book ID {loan.bookId} is due soon or overdue. Please return it."
                    )
    finally:
        db.close()

@celery_app.task
def trigger_reminders():
    db = SessionLocal()
    try:
        target_date = datetime.utcnow() + timedelta(days=2)
        
        active_borrows = db.query(BorrowRecord).filter(
            BorrowRecord.status == 'active',
            BorrowRecord.dueDate <= target_date
        ).all()
        
        borrow_ids = [b.id for b in active_borrows]
        if not borrow_ids:
            return "No reminders to send."
            
        existing_notifications = db.query(Notification).filter(
            Notification.borrowId.in_(borrow_ids), 
            Notification.message.ilike("%due soon%")
        ).all()
        notified_borrow_ids = {n.borrowId for n in existing_notifications}
        
        now = datetime.utcnow()
        new_notifications = []
        
        for record in active_borrows:
            if record.id not in notified_borrow_ids:
                message = "Your book is due in less than 2 days!"
                notification = Notification(
                    memberId=record.memberId,
                    bookId=record.bookId,
                    borrowId=record.id,
                    type="due_soon",
                    message=message,
                    sentAt=now,
                    readStatus=False
                )
                new_notifications.append(notification)
                
                # Send Actual Email
                user = db.query(User).filter(User.id == record.memberId).first()
                if user and user.email:
                    send_email(user.email, "Book Due Soon", message)
                
        db.add_all(new_notifications) # Perform bulk insert for notification record-keeping state optimization
        db.commit()
        
        return f"Reminders triggered successfully, {len(new_notifications)} sent."
    except Exception as e:
        db.rollback()
        logging.error(f"Error triggering reminders: {e}", exc_info=True)
    finally:
        db.close()
