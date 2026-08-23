from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

import models
import schemas
from database import get_db
from auth_dependency import require_admin

router = APIRouter(
    prefix="/api/logs",
    tags=["Audit Logs"]
)

@router.get("/", response_model=schemas.PaginatedLogResponse)
def get_all_logs(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_user: models.User = Depends(require_admin)):
    """
    Retrieves a paginated ledger of all system activity logs.
    
    Provides strict chronological auditing capabilities for administrative oversight. 
    Results are strictly ordered by descending timestamp to surface the most recent 
    transactional anomalies or administrative actions first.
    """
    query = db.query(models.ActivityLog)
    total_count = query.count()
    # Order logs by timestamp to prioritize operational audit visibility
    logs = query.order_by(models.ActivityLog.timestamp.desc()).offset(skip).limit(limit).all()
    page = (skip // limit) + 1 if limit > 0 else 1
    
    results = [schemas.ActivityLogResponse.from_orm(l).dict() for l in logs]
    return {"data": results, "total_count": total_count, "page": page}
