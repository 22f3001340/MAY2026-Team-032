import sys
import os
import datetime
from sqlalchemy.orm import Session

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import SessionLocal, engine
import models
from routers.auth import get_password_hash

def seed_database():
    models.Base.metadata.create_all(bind=engine)
    db: Session = SessionLocal()
    try:
        # Seed users if none exist
        if db.query(models.User).count() == 0:
            print("Seeding initial users...")
            admin = models.User(
                name="Admin User",
                email="admin@example.com",
                password=get_password_hash("Password!123"),
                role="admin",
                contact="9999999999",
                memberCode="LIB-ADM001",
                joinDate=datetime.datetime.now(),
                is_active=True
            )
            # Also add admin@library.com for UI compatibility
            admin_alt = models.User(
                name="Library Admin",
                email="admin@library.com",
                password=get_password_hash("admin123!"),
                role="admin",
                contact="8888888888",
                memberCode="LIB-ADM002",
                joinDate=datetime.datetime.now(),
                is_active=True
            )
            member = models.User(
                name="John Doe",
                email="member@example.com",
                password=get_password_hash("Password!123"),
                role="member",
                contact="9876543210",
                memberCode="LIB-MEM001",
                joinDate=datetime.datetime.now(),
                is_active=True
            )
            db.add_all([admin, admin_alt, member])
            db.commit()
            print("Users seeded.")

        # Seed books if none exist
        if db.query(models.Book).count() == 0:
            print("Seeding initial books...")
            books_data = [
                {"title": "The Great Gatsby", "author": "F. Scott Fitzgerald", "uniqueCode": "BK001", "section": "Fiction", "shelfNo": "A-1", "totalCopies": 3, "availableCopies": 3},
                {"title": "To Kill a Mockingbird", "author": "Harper Lee", "uniqueCode": "BK002", "section": "Fiction", "shelfNo": "A-2", "totalCopies": 4, "availableCopies": 4},
                {"title": "A Brief History of Time", "author": "Stephen Hawking", "uniqueCode": "BK003", "section": "Science", "shelfNo": "B-1", "totalCopies": 2, "availableCopies": 2},
                {"title": "Sapiens", "author": "Yuval Noah Harari", "uniqueCode": "BK004", "section": "History", "shelfNo": "C-1", "totalCopies": 3, "availableCopies": 3},
                {"title": "The Alchemist", "author": "Paulo Coelho", "uniqueCode": "BK005", "section": "Fiction", "shelfNo": "A-3", "totalCopies": 2, "availableCopies": 2},
                {"title": "Clean Code", "author": "Robert C. Martin", "uniqueCode": "BK006", "section": "Technology", "shelfNo": "D-1", "totalCopies": 3, "availableCopies": 3},
                {"title": "Atomic Habits", "author": "James Clear", "uniqueCode": "BK007", "section": "Self-Help", "shelfNo": "E-1", "totalCopies": 5, "availableCopies": 5},
                {"title": "Thinking, Fast and Slow", "author": "Daniel Kahneman", "uniqueCode": "BK008", "section": "Psychology", "shelfNo": "F-1", "totalCopies": 2, "availableCopies": 2},
                {"title": "1984", "author": "George Orwell", "uniqueCode": "BK010", "section": "Fiction", "shelfNo": "A-4", "totalCopies": 3, "availableCopies": 3},
                {"title": "The Da Vinci Code", "author": "Dan Brown", "uniqueCode": "BK011", "section": "Fiction", "shelfNo": "A-5", "totalCopies": 2, "availableCopies": 2},
                {"title": "Wings of Fire", "author": "A.P.J. Abdul Kalam", "uniqueCode": "BK012", "section": "Biography", "shelfNo": "G-1", "totalCopies": 3, "availableCopies": 3}
            ]
            for b in books_data:
                db.add(models.Book(**b, is_active=True))
            db.commit()
            print("Books seeded.")

    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()
