"""
Health Check and Status Endpoints

Provides system health and readiness checks
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime
from app.db.config import get_db
from app.schemas.schemas import ApiResponseSchema

router = APIRouter(tags=["system"])


@router.get("/health", response_model=ApiResponseSchema)
async def health_check(db: Session = Depends(get_db)):
    """
    Health check endpoint
    
    Returns:
        System status and database connectivity
    """
    try:
        # Test database connection
        db.execute("SELECT 1")
        db_status = "connected"
    except Exception:
        db_status = "disconnected"
    
    return ApiResponseSchema(
        success=db_status == "connected",
        data={
            "status": "healthy" if db_status == "connected" else "degraded",
            "database": db_status,
            "timestamp": datetime.utcnow().isoformat(),
        },
        timestamp=datetime.utcnow()
    )
