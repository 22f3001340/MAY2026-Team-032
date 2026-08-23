import os
import sys
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy_utils import database_exists, create_database, drop_database
from unittest.mock import patch

# Add backend directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../backend')))

from database import Base, get_db
from main import app
from fastapi.testclient import TestClient
from config import settings

# Test database URL
TEST_DATABASE_URL = "postgresql://postgres:postgres@localhost:5432/libstack_test"
FALLBACK_URL = "sqlite:///./libstack_test.db"

from rate_limiter import limiter
limiter.enabled = False

@pytest.fixture(autouse=True)
def mock_celery_tasks():
    # Patch background task dispatch to prevent accidental side effects during unit testing
    with patch("tasks.send_email_task.delay") as mock_delay:
        yield mock_delay


try:
    engine = create_engine(TEST_DATABASE_URL)
    # Test connection
    with engine.connect() as conn:
        pass
    ACTIVE_URL = TEST_DATABASE_URL
except Exception as e:
    print(f"PostgreSQL connection failed, falling back to SQLite: {e}")
    ACTIVE_URL = FALLBACK_URL
    if ACTIVE_URL.startswith("sqlite"):
        engine = create_engine(ACTIVE_URL, connect_args={"check_same_thread": False})
    else:
        engine = create_engine(ACTIVE_URL)

settings.DATABASE_URL = ACTIVE_URL
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="session")
def setup_database():
    """Setup isolated PostgreSQL (or fallback) test database for the entire test session."""
    if not ACTIVE_URL.startswith("sqlite"):
        if database_exists(ACTIVE_URL):
            drop_database(ACTIVE_URL)
        create_database(ACTIVE_URL)
    
    # Create tables
    # Initialize database schema from models metadata
    Base.metadata.create_all(bind=engine)
    
    yield  # Run tests
    
    # Teardown
    Base.metadata.drop_all(bind=engine)
    if not ACTIVE_URL.startswith("sqlite"):
        drop_database(ACTIVE_URL)
    else:
        if os.path.exists("./libstack_test.db"):
            try:
                os.remove("./libstack_test.db")
            except PermissionError:
                pass

@pytest.fixture(scope="function")
def db_session(setup_database):
    """Drop and recreate tables to ensure isolation, since endpoints call db.commit()."""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    
    session = TestingSessionLocal()
    yield session
    session.close()

@pytest.fixture(scope="function")
def client(db_session):
    """Create a TestClient with the database session overridden and CSRF handled."""
    def override_get_db():
        yield db_session
            
    # Inject test session as dependency for unit testing isolation
    app.dependency_overrides[get_db] = override_get_db
    
    class CSRFTestClient(TestClient):
        def request(self, method, url, **kwargs):
            if method.upper() in ["POST", "PUT", "DELETE", "PATCH"]:
                csrf_token = self.cookies.get("csrf_token")
                if csrf_token:
                    headers = kwargs.get("headers") or {}
                    headers["X-CSRF-Token"] = csrf_token
                    kwargs["headers"] = headers
            return super().request(method, url, **kwargs)

    with CSRFTestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
