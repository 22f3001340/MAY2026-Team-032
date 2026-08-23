from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
import logging

from sqlalchemy.exc import SQLAlchemyError, IntegrityError

from database import engine
import models
from routers import auth, books, borrows, services, logs, chat
from config import settings
from rate_limiter import limiter

models.Base.metadata.create_all(bind=engine)

# Lightweight migration: add is_active column to existing SQLite databases
# (create_all only creates missing tables, it does not alter existing ones).
from sqlalchemy import text
from sqlalchemy.engine import Engine

def _ensure_column(engine: Engine, table: str, column: str, ddl: str):
    with engine.connect() as conn:
        cols = [row[1] for row in conn.execute(text(f"PRAGMA table_info({table})")).fetchall()]
        if column not in cols:
            conn.execute(text(ddl))
            conn.commit()

_ensure_column(engine, "users", "is_active", "ALTER TABLE users ADD COLUMN is_active BOOLEAN DEFAULT 1")

app = FastAPI(title="LibStack API")

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

@app.exception_handler(IntegrityError)
async def integrity_error_handler(request: Request, exc: IntegrityError):
    return JSONResponse(
        status_code=400,
        content={"detail": "Database integrity error. A constraint was violated."}
    )

@app.exception_handler(SQLAlchemyError)
async def sqlalchemy_error_handler(request: Request, exc: SQLAlchemyError):
    logging.error(f"SQLAlchemyError: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal database error."}
    )

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logging.error(f"Unhandled Exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error."}
    )

@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    """
    Globally injects OWASP-recommended security headers into all HTTP responses.
    
    Mitigates common web vulnerabilities by strictly enforcing MIME sniffing prevention,
    disabling iframe embedding (Clickjacking protection), enabling XSS heuristic filtering,
    and enforcing HSTS (HTTP Strict Transport Security).
    """
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return response

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(books.router)
app.include_router(borrows.router)
app.include_router(services.router)
app.include_router(logs.router)
app.include_router(chat.router, prefix="/api", tags=["Agentic Chat"])
