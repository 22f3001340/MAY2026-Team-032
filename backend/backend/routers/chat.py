import os
import google.generativeai as genai
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import or_
from pydantic import BaseModel

from database import SessionLocal, get_db
from models import Book
from config import settings

router = APIRouter()

genai.configure(api_key=settings.gemini_api_key or "dummy_key")

def search_library_catalog(query: str, db=None) -> str:
    """
    Agentic tool for full-text catalog queries.
    
    Exposed natively to the generative AI model to facilitate dynamic book discovery.
    Utilizes SQL OR-predicates against title, author, and section attributes.
    """
    db_session = db or SessionLocal()
    try:
        # Build multi-attribute search predicate for library catalog discovery
        books = db_session.query(Book).filter(
            or_(
                Book.title.ilike(f"%{query}%"),
                Book.author.ilike(f"%{query}%"),
                Book.section.ilike(f"%{query}%")
            )
        ).all()
        if not books:
            return f"No books found for query: {query}"
        
        result = []
        for b in books:
            result.append(f"ID: {b.id}, Title: {b.title}, Author: {b.author}, Section: {b.section}, Available: {b.availableCopies}")
        return "\n".join(result)
    finally:
        if db is None:
            db_session.close()

def check_book_availability(book_id: int, db=None) -> str:
    """
    Agentic tool for real-time inventory validation.
    
    Provides the generative AI with up-to-date availability metrics for specific 
    book identifiers prior to generating user-facing recommendations.
    """
    db_session = db or SessionLocal()
    try:
        book = db_session.query(Book).filter(Book.id == book_id).first()
        if not book:
            return f"Book with ID {book_id} not found."
        return f"Book '{book.title}' has {book.availableCopies} available copies."
    finally:
        if db is None:
            db_session.close()

def get_available_model_names():
    """
    Dynamically orchestrates fallback model selection for the Gemini API.
    
    Queries supported remote models and orders them preferentially to prioritize 
    stable, high-performance variants (e.g., gemini-1.5-flash) over legacy or 
    deprecating counterparts.
    """
    models = []
    try:
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                models.append(m.name)
                
        # Sort to prioritize gemini-1.5-flash or pro, pushing gemini-pro (1.0) and failing 2.5 models down
        # Sort model registry by capability and stability tiers
        models.sort(key=lambda x: (
            0 if 'gemini-1.5-flash' in x else 
            1 if 'gemini-1.5-pro' in x else 
            2 if 'gemini-1.5' in x else 3
        ))
    except Exception:
        pass
    
    if not models:
        models = ['gemini-1.5-flash', 'gemini-1.5-pro', 'gemini-pro']
    return models

available_models = get_available_model_names()

system_instruction = (
    "You are a helpful Library Assistant.\n"
    "Rule 1: ALWAYS use the `search_library_catalog` tool BEFORE recommending books. Do not recommend books you do not have in the catalog.\n"
    "Rule 2: You MUST format your final response to the user EXACTLY as follows:\n"
    "THOUGHTS: [Any internal reasoning, planning, or observations about the tools]\n"
    "RESPONSE: [The final, polished conversational reply to the user]\n"
    "Failure to use this exact format is unacceptable."
)

class ChatRequest(BaseModel):
    message: str

@router.post("/chat")
def chat_endpoint(request: ChatRequest, db: Session = Depends(get_db)):
    """
    Primary ingestion endpoint for the Agentic Library Assistant.
    
    Initializes a highly-constrained conversational session with the generative AI, 
    injecting specific structural directives (THOUGHTS/RESPONSE) to prevent monologue leakage.
    Implements a resilient failover mechanism across prioritized models.
    """
    last_error = None
    for model_name in available_models:
        try:
            model = genai.GenerativeModel(
                model_name=model_name, 
                tools=[search_library_catalog, check_book_availability],
                system_instruction=system_instruction
            )
            # Instantiate agent with tool binding for external data access
            chat = model.start_chat(enable_automatic_function_calling=True)
            constrained_message = request.message + "\n\n[SYSTEM DIRECTIVE: You MUST format your response with THOUGHTS: and RESPONSE: tags.]"
            response = chat.send_message(constrained_message)
            
            # Parse structured model output to extract refined user response
            final_text = response.text
            if "RESPONSE:" in final_text:
                final_text = final_text.split("RESPONSE:")[-1].strip()
            elif "THOUGHTS:" in final_text:
                 parts = final_text.split("\n\n")
                 if len(parts) > 1:
                     final_text = "\n\n".join(parts[1:]).strip()
            
            return {"response": final_text.strip()}
        except Exception as e:
            last_error = e
            continue
    
    return {"response": f"Sorry, the AI service is currently unavailable. Error: {last_error}"}
