from pydantic import BaseModel, ConfigDict
from typing import Optional, List
from datetime import datetime

# ------------------ USER SCHEMAS ------------------
class UserBase(BaseModel):
    name: str
    email: str
    contact: Optional[str] = None
    role: str = 'member'

class UserCreate(UserBase):
    password: str

class UserUpdate(BaseModel):
    name: Optional[str] = None
    contact: Optional[str] = None

class UserPasswordUpdate(BaseModel):
    current_password: str
    new_password: str

class UserResponse(UserBase):
    id: int
    memberCode: Optional[str] = None
    joinDate: Optional[datetime] = None
    is_active: bool = True

    model_config = ConfigDict(from_attributes=True) # Enables Pydantic to read directly from SQLAlchemy object attributes

# ------------------ BOOK SCHEMAS ------------------
class BookBase(BaseModel):
    uniqueCode: str
    title: str
    author: str
    section: str
    shelfNo: str
    totalCopies: int = 1

class BookCreate(BookBase):
    pass

class BookUpdate(BaseModel):
    uniqueCode: Optional[str] = None
    title: Optional[str] = None
    author: Optional[str] = None
    section: Optional[str] = None
    shelfNo: Optional[str] = None
    totalCopies: Optional[int] = None
    availableCopies: Optional[int] = None

class BookResponse(BookBase):
    id: int
    availableCopies: int

    model_config = ConfigDict(from_attributes=True) # Allows seamless ORM to Pydantic model serialization

class PaginatedBooksResponse(BaseModel):
    data: List[BookResponse]
    total_count: int
    page: int

# ------------------ BORROW RECORD SCHEMAS ------------------
class BorrowRecordCreate(BaseModel):
    memberId: int
    bookId: int
    custom_due_date: Optional[datetime] = None

class BorrowRecordResponse(BaseModel):
    id: int
    memberId: int
    bookId: int
    issueDate: datetime
    dueDate: datetime
    returnDate: Optional[datetime] = None
    fineAmount: float
    renewals: int
    status: str

    model_config = ConfigDict(from_attributes=True) # Maps database model relationship fields to API schema response

class PaginatedBorrowResponse(BaseModel):
    data: List[BorrowRecordResponse]
    total_count: int
    page: int

# ------------------ RENEWAL REQUEST SCHEMAS ------------------
class RenewalRequestCreate(BaseModel):
    loanId: int
    memberId: int
    bookId: int

class RenewalApprove(BaseModel):
    custom_due_date: Optional[datetime] = None

class RenewalRequestUpdate(BaseModel):
    status: str
    rejectionReason: Optional[str] = None

class RenewalRequestResponse(BaseModel):
    id: int
    loanId: int
    memberId: int
    bookId: int
    requestDate: datetime
    requestedDueDate: datetime
    status: str
    rejectionReason: Optional[str] = None

    model_config = ConfigDict(from_attributes=True) # Provides ORM-compatible object attributes configuration for API responses

# ------------------ NOTIFICATION SCHEMAS ------------------
class NotificationResponse(BaseModel):
    id: int
    memberId: int
    bookId: Optional[int] = None
    type: str
    message: str
    sentAt: datetime
    readStatus: bool

    model_config = ConfigDict(from_attributes=True) # Ensures compatibility with ORM instance attribute access patterns

# ------------------ ACTIVITY LOG SCHEMAS ------------------
class ActivityLogResponse(BaseModel):
    id: int
    type: str
    bookCode: Optional[str] = None
    memberCode: Optional[str] = None
    timestamp: datetime
    details: str

    model_config = ConfigDict(from_attributes=True) # Enables automatic field conversion from ORM object instance state

class PaginatedLogResponse(BaseModel):
    data: List[ActivityLogResponse]
    total_count: int
    page: int