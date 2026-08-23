import numpy as np
from sqlalchemy.orm import Session
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from models import Book, BorrowRecord

# Load the model globally to cache it on startup
model = SentenceTransformer('all-MiniLM-L6-v2') # Instantiate pre-trained model instance for vector-space similarity processing

# Simple in-memory cache for embeddings to prevent lag
_embeddings_cache = {}

def get_book_recommendations(db: Session, user_id: int, limit: int = 5):
    # 1. Query candidate books where availableCopies > 0 and is_active is True
    candidate_books = db.query(Book).filter(
        Book.availableCopies > 0,
        Book.is_active == True
    ).all()

    if not candidate_books:
        return []

    # 2. Query the user's past borrowed books
    past_borrows = db.query(BorrowRecord).filter(
        BorrowRecord.memberId == user_id
    ).all()

    # 3. If the user has no borrows, fallback to returning the newest available books
    if not past_borrows:
        # Assuming higher id means newer. Could also sort by other criteria.
        return sorted(candidate_books, key=lambda b: b.id, reverse=True)[:limit]

    # Get borrowed book objects
    borrowed_book_ids = {borrow.bookId for borrow in past_borrows}
    borrowed_books = db.query(Book).filter(Book.id.in_(borrowed_book_ids)).all()
    
    if not borrowed_books:
        return sorted(candidate_books, key=lambda b: b.id, reverse=True)[:limit]

    # 4. If the user has borrows, compute the mean vector embedding of their borrowed titles/authors
    borrowed_texts = [f"{b.title} {b.author}" for b in borrowed_books]
    borrowed_embeddings = model.encode(borrowed_texts)
    mean_embedding = np.mean(borrowed_embeddings, axis=0) # Aggregate user preferences into a singular latent feature vector

    # Filter out candidates the user has already borrowed to avoid recommending the same books
    # Fetch embeddings from cache or compute for new books
    candidate_texts = [f"{b.title} {b.author}" for b in candidate_books]
    uncached_texts = [text for text in candidate_texts if text not in _embeddings_cache]
    
    if uncached_texts:
        new_embs = model.encode(uncached_texts)
        for t, emb in zip(uncached_texts, new_embs):
            _embeddings_cache[t] = emb
            
    candidate_embeddings = np.array([_embeddings_cache[text] for text in candidate_texts])
    
    # Compute cosine similarity
    similarities = cosine_similarity([mean_embedding], candidate_embeddings)[0] # Compute geometric angular distance between preferences and catalog vectors
    
    # 5. Sort and return the top limit candidate book ORM objects
    # Pair books with their similarity scores and sort
    book_similarity_pairs = list(zip(candidate_books, similarities))
    book_similarity_pairs.sort(key=lambda x: x[1], reverse=True)
    
    recommended_books = [pair[0] for pair in book_similarity_pairs[:limit]]
    return recommended_books
