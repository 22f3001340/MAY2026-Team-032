from sqlalchemy import Column, Integer, String, DateTime, Float, Boolean, ForeignKey
from sqlalchemy.orm import relationship
import datetime

try:
    from database import Base
except ImportError:
    # Fallback if imported as a module from the root directory
    from .database import Base

class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True, autoincrement=True) # Primary key identifier for application users
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False) # Indexed for high-performance authentication lookups
    password = Column(String, nullable=False)  # For hashed passwords
    role = Column(String, default='member')    # 'admin' or 'member'
    contact = Column(String, nullable=True)
    memberCode = Column(String, unique=True, index=True, nullable=True) # Unique reference code for internal library identification
    joinDate = Column(DateTime, nullable=True)
    session_token = Column(String, nullable=True, index=True)
    session_expiry = Column(DateTime, nullable=True)
    is_active = Column(Boolean, default=True)  # Soft-delete flag: False = member deleted

class Book(Base):
    __tablename__ = 'books'

    id = Column(Integer, primary_key=True, autoincrement=True)
    uniqueCode = Column(String, unique=True, index=True, nullable=False) # Permanent ISBN-based identifier for catalog search optimization
    title = Column(String, nullable=False, index=True) # Indexed title field to facilitate rapid title-based discovery
    author = Column(String, nullable=False)
    section = Column(String, nullable=False)
    shelfNo = Column(String, nullable=False)
    totalCopies = Column(Integer, default=1)
    availableCopies = Column(Integer, default=1)
    is_active = Column(Boolean, default=True)

class BorrowRecord(Base):
    __tablename__ = 'borrow_records'

    id = Column(Integer, primary_key=True, autoincrement=True)
    memberId = Column(Integer, ForeignKey('users.id'), nullable=False, index=True)
    bookId = Column(Integer, ForeignKey('books.id'), nullable=False)
    issueDate = Column(DateTime, nullable=False)
    dueDate = Column(DateTime, nullable=False, index=True) # Index applied to enforce timely processing of return-window queries
    returnDate = Column(DateTime, nullable=True)
    fineAmount = Column(Float, default=0.0)
    renewals = Column(Integer, default=0)
    status = Column(String, default='active', index=True)  # 'active', 'returned', 'overdue'

    # Relationships
    user = relationship('User', backref='borrows')
    book = relationship('Book', backref='borrows')

class RenewalRequest(Base):
    __tablename__ = 'renewal_requests'

    id = Column(Integer, primary_key=True, autoincrement=True)
    loanId = Column(Integer, ForeignKey('borrow_records.id'), nullable=False)
    memberId = Column(Integer, ForeignKey('users.id'), nullable=False)
    bookId = Column(Integer, ForeignKey('books.id'), nullable=False)
    requestDate = Column(DateTime, nullable=False)
    requestedDueDate = Column(DateTime, nullable=False)
    status = Column(String, default='pending')  # 'pending', 'approved', 'rejected'
    rejectionReason = Column(String, nullable=True)

    # Relationships
    loan = relationship('BorrowRecord', backref='renewal_requests')
    user = relationship('User', backref='renewal_requests')
    book = relationship('Book', backref='renewal_requests')

class Notification(Base):
    __tablename__ = 'notifications'

    id = Column(Integer, primary_key=True, autoincrement=True)
    memberId = Column(Integer, ForeignKey('users.id'), nullable=False, index=True)
    bookId = Column(Integer, ForeignKey('books.id'), nullable=True)
    borrowId = Column(Integer, ForeignKey('borrow_records.id'), nullable=True, index=True)
    type = Column(String, nullable=False)       # 'due_soon', 'overdue', 'manual_reminder'
    message = Column(String, nullable=False)
    sentAt = Column(DateTime, nullable=False)
    readStatus = Column(Boolean, default=False)

    # Relationships
    user = relationship('User', backref='notifications')
    book = relationship('Book', backref='notifications')

class ActivityLog(Base):
    __tablename__ = 'activity_logs'

    id = Column(Integer, primary_key=True, autoincrement=True)
    type = Column(String, nullable=False, index=True)       # 'ISSUE', 'RETURN', 'RENEWAL', 'REMINDER'
    bookCode = Column(String, nullable=True)
    memberCode = Column(String, nullable=True)
    timestamp = Column(DateTime, nullable=False, index=True) # Time-series index to accelerate chronological event log auditing
    details = Column(String, nullable=False)
