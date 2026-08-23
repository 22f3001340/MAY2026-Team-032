from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy import or_

import models
import schemas
from database import get_db, engine
from auth_dependency import get_current_user, require_admin
import json
from cache import redis_client
from crud.books import get_book_recommendations

router = APIRouter(
    prefix="/api/books",
    tags=["Books"]
)

def invalidate_catalog_cache():
    for key in redis_client.scan_iter("books_catalog_*"):
        redis_client.delete(key)


@router.get("/", response_model=schemas.PaginatedBooksResponse)
def get_books(skip: int = 0, limit: int = 100, search: Optional[str] = None, category: Optional[str] = None, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    """
    Retrieves a paginated catalog of available books.
    
    Implements optimized text search (using PostgreSQL tsvector if available) and category filtering.
    Leverages Redis caching to significantly reduce database load on frequent catalog queries.
    """
    
    cache_key = f"books_catalog_{skip}_{limit}_{search}_{category}"
    # Check Redis cache to minimize latency on frequent read-heavy catalog requests
    cached_data = redis_client.get(cache_key)
    if cached_data:
        return json.loads(cached_data)
        
    query = db.query(models.Book).filter(models.Book.is_active == True)
    if search:
        # Utilize DB-level full-text search for improved relevance and performance
        if engine.dialect.name == "postgresql":
            from sqlalchemy import text
            query = query.filter(text("to_tsvector('english', title || ' ' || author) @@ plainto_tsquery('english', :search)")).params(search=search)
        else:
            query = query.filter(or_(models.Book.title.ilike(f"%{search}%"), models.Book.author.ilike(f"%{search}%")))
    if category:
        query = query.filter(models.Book.section.ilike(f"%{category}%"))
        
    total_count = query.count()
    books = query.offset(skip).limit(limit).all()
    page = (skip // limit) + 1 if limit > 0 else 1
    
    results = [schemas.BookResponse.from_orm(b).dict() for b in books]
    response_data = {"data": results, "total_count": total_count, "page": page}
    # Populate cache with a 5-minute TTL to balance data freshness and read efficiency
    redis_client.setex(cache_key, 300, json.dumps(response_data))
    
    return response_data

@router.get("/recommendations", response_model=List[schemas.BookResponse])
def get_recommendations(limit: int = 5, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    """
    Retrieves personalized book recommendations.
    
    Executes the Sentence Transformer based hybrid recommendation engine, generating 
    suggestions based on cosine similarity of the user's historical borrowing patterns.
    """
    books = get_book_recommendations(db=db, user_id=current_user.id, limit=limit)
    return books

@router.get("/{book_id}", response_model=schemas.BookResponse)
def get_book(book_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    """Retrieve a single book by its integer ID."""
    book = db.query(models.Book).filter(models.Book.id == book_id).first()
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Book not found"
        )
    return book

@router.post("/", response_model=schemas.BookResponse)
def create_book(book: schemas.BookCreate, background_tasks: BackgroundTasks, db: Session = Depends(get_db), current_user: models.User = Depends(require_admin)):
    """
    Provisions a new book into the library catalog.
    
    Enforces unique constraint validation for the book code and automatically syncs initial 
    inventory levels. Triggers an asynchronous Redis cache invalidation to ensure subsequent 
    catalog queries reflect the updated inventory state.
    """
    existing_book = db.query(models.Book).filter(models.Book.uniqueCode == book.uniqueCode).first()
    if existing_book:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Book with this unique code already exists"
        )
    
    book_data = book.dict()
    # Ensure available copies matches total copies initially
    if "totalCopies" in book_data:
        book_data["availableCopies"] = book_data["totalCopies"]
        
    new_book = models.Book(**book_data)
    db.add(new_book)
    # Commit new book to database and release transaction
    db.commit()
    db.refresh(new_book)
    
    background_tasks.add_task(invalidate_catalog_cache)
    return new_book

@router.put("/{book_id}", response_model=schemas.BookResponse)
def update_book(book_id: int, book_update: schemas.BookUpdate, background_tasks: BackgroundTasks, db: Session = Depends(get_db), current_user: models.User = Depends(require_admin)):
    """
    Updates the metadata or inventory allocation of an existing book.
    
    Implements a strict concurrency lock (FOR UPDATE) to prevent race conditions during inventory 
    reconciliation. Dynamically adjusts available copies while ensuring net inventory integrity 
    (preventing negative availability constraints). Triggers asynchronous cache invalidation.
    """
    db_book = db.query(models.Book).filter(models.Book.id == book_id).with_for_update().first()
    if not db_book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Book not found"
        )
        
    # Extract only the fields explicitly provided in the request
    update_data = book_update.dict(exclude_unset=True)
    
    # Adjust availableCopies dynamically to preserve net inventory change
    if "totalCopies" in update_data:
        diff = update_data["totalCopies"] - db_book.totalCopies
        new_available_copies = db_book.availableCopies + diff
        
        # Prevent inventory logic violations
        if new_available_copies < 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot reduce total copies below the number of currently borrowed copies"
            )
        db_book.availableCopies = new_available_copies
        
    for key, value in update_data.items():
        if key != "availableCopies":  # Ensure we do not overwrite the calculated available copies
            setattr(db_book, key, value)
            
    # Persist inventory adjustments while maintaining consistency via transaction commit
    db.commit()
    db.refresh(db_book)
    background_tasks.add_task(invalidate_catalog_cache)
    return db_book

@router.delete("/{book_id}")
def delete_book(book_id: int, background_tasks: BackgroundTasks, db: Session = Depends(get_db), current_user: models.User = Depends(require_admin)):
    """
    Executes a soft deletion of a book from the active catalog.
    
    Validates active loan constraints to prevent orphan loan records. Upon successful 
    validation, toggles the active flag to retain audit history rather than a hard cascade delete, 
    followed by an asynchronous cache flush.
    """
    db_book = db.query(models.Book).filter(models.Book.id == book_id).first()
    if not db_book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Book not found"
        )
        
    if db_book.availableCopies < db_book.totalCopies:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Cannot delete a book with active loans"
        )
        
    db_book.is_active = False
    db.commit()
    
    background_tasks.add_task(invalidate_catalog_cache)
    return {"message": "Book successfully deleted"}
