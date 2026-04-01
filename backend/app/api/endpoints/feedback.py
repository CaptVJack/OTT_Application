"""
Feedback API Endpoints

Handles:
- User feedback on recommendations
- Tracking user interactions with recommendations
- Improving recommendation algorithm
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from uuid import uuid4
import re
from app.db.config import get_db
from app.models.models import User, Title, TitleFeedback, FeedbackTypeEnum, RecommendationsLog
from app.schemas.schemas import (
    RecommendationFeedbackRequest,
    RecommendationFeedbackResponse,
    ApiResponseSchema,
)

router = APIRouter(prefix="/feedback", tags=["feedback"])


def _map_feedback_type(feedback_type: str) -> FeedbackTypeEnum:
    mapping = {
        "liked": FeedbackTypeEnum.INTERESTED,
        "interested": FeedbackTypeEnum.INTERESTED,
        "disliked": FeedbackTypeEnum.NOT_INTERESTED,
        "not-for-me": FeedbackTypeEnum.NOT_INTERESTED,
        "not_interested": FeedbackTypeEnum.NOT_INTERESTED,
        "watched": FeedbackTypeEnum.ALREADY_WATCHED,
        "watched-already": FeedbackTypeEnum.ALREADY_WATCHED,
        "already_watched": FeedbackTypeEnum.ALREADY_WATCHED,
        "yet-to-watch": FeedbackTypeEnum.INTERESTED,
        "yet_to_watch": FeedbackTypeEnum.INTERESTED,
        "neutral": FeedbackTypeEnum.WILL_WATCH_LATER,
        "will-watch-later": FeedbackTypeEnum.WILL_WATCH_LATER,
        "will_watch_later": FeedbackTypeEnum.WILL_WATCH_LATER,
    }
    return mapping.get(feedback_type, FeedbackTypeEnum.INTERESTED)


# ==================== User Feedback on Recommendations ====================

@router.post("", response_model=RecommendationFeedbackResponse)
async def submit_feedback(
    request: RecommendationFeedbackRequest,
    db: Session = Depends(get_db)
):
    """
    POST /feedback - Record user feedback on a recommendation
    
    Captures user reactions to recommendations:
    - "interested" - User wants to watch
    - "not-for-me" - Not interested
    - "watched-already" - User has already seen it
    
    This feedback is used to:
    - Improve future recommendations
    - Train recommendation algorithm
    - Prevent duplicate recommendations
    """
    user = db.query(User).filter(User.id == request.user_id).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    linked_recommendation_log_id = request.recommendation_id
    recommendation_log = None
    if request.recommendation_id:
        recommendation_log = db.query(RecommendationsLog).filter(
            RecommendationsLog.id == request.recommendation_id,
            RecommendationsLog.user_id == request.user_id,
        ).first()

    # Frontend recommendation IDs are synthetic (rec-<slug>-<rank>) while logs use UUIDs.
    # Fall back to most recent log row for the same user/title so dashboard pending state clears.
    if not recommendation_log and request.title_id:
        recommendation_log = db.query(RecommendationsLog).filter(
            RecommendationsLog.user_id == request.user_id,
            RecommendationsLog.title_id == request.title_id,
        ).order_by(RecommendationsLog.created_at.desc()).first()

    if recommendation_log:
        linked_recommendation_log_id = recommendation_log.id

    # Store feedback record
    feedback = TitleFeedback(
        id=str(uuid4()),
        user_id=request.user_id,
        title_id=request.title_id,
        recommendation_log_id=linked_recommendation_log_id,
        feedback_type=_map_feedback_type(request.feedback_type),
        notes=request.notes,
    )

    if recommendation_log:
        recommendation_log.had_feedback = True
        recommendation_log.updated_at = datetime.utcnow()
    
    db.add(feedback)
    db.commit()
    db.refresh(feedback)
    
    return RecommendationFeedbackResponse(
        user_id=request.user_id,
        title_id=request.title_id,
        feedback_type=request.feedback_type,
        message="Feedback recorded successfully",
        recorded_at=feedback.created_at
    )


@router.get("/{user_id}/history", response_model=ApiResponseSchema)
async def get_feedback_history(
    user_id: str,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """
    Get feedback history for a user
    
    Args:
        user_id: The user's unique identifier
        limit: Maximum number of feedback records to return
        
    Returns:
        List of user's feedback submissions
    """
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Get recent feedback records
    feedback_records = db.query(TitleFeedback).filter(
        TitleFeedback.user_id == user_id
    ).order_by(TitleFeedback.created_at.desc()).limit(limit).all()

    title_ids = [record.title_id for record in feedback_records if record.title_id]
    title_lookup = {}
    if title_ids:
        title_rows = db.query(Title.id, Title.title).filter(Title.id.in_(title_ids)).all()
        title_lookup = {row.id: row.title for row in title_rows}

    # Some historical rows store IMDb keys in title_id (e.g. "imdb tt123" or "tt123").
    # Resolve these against titles.imdb_id so the frontend can render proper names.
    unresolved_feedback = [record for record in feedback_records if record.title_id and record.title_id not in title_lookup]
    imdb_candidates = {}
    for record in unresolved_feedback:
        normalized = record.title_id.strip().lower()
        match = re.search(r"(tt\d+)", normalized)
        if match:
            imdb_candidates[record.title_id] = match.group(1)

    if imdb_candidates:
        imdb_rows = db.query(Title.imdb_id, Title.title).filter(Title.imdb_id.in_(list(imdb_candidates.values()))).all()
        imdb_lookup = {row.imdb_id: row.title for row in imdb_rows}
        for original_id, imdb_id in imdb_candidates.items():
            resolved = imdb_lookup.get(imdb_id)
            if resolved:
                title_lookup[original_id] = resolved

    # Final fallback: resolve through recommendation log title_id.
    # This helps when feedback.title_id is synthetic/legacy but recommendation_log_id is linked.
    unresolved_with_log = [
        record for record in feedback_records
        if record.recommendation_log_id and not title_lookup.get(record.title_id)
    ]
    if unresolved_with_log:
        rec_ids = [record.recommendation_log_id for record in unresolved_with_log if record.recommendation_log_id]
        rec_rows = db.query(RecommendationsLog.id, Title.title).join(
            Title, RecommendationsLog.title_id == Title.id
        ).filter(RecommendationsLog.id.in_(rec_ids)).all()
        rec_lookup = {row.id: row.title for row in rec_rows}
        for record in unresolved_with_log:
            resolved = rec_lookup.get(record.recommendation_log_id)
            if resolved and record.title_id:
                title_lookup[record.title_id] = resolved
    
    feedback_data = [
        {
            "id": f.id,
            "title_id": f.title_id,
            "title_name": title_lookup.get(f.title_id),
            "recommendation_id": f.recommendation_log_id,
            "feedback_type": f.feedback_type.value,
            "notes": f.notes,
            "timestamp": f.created_at.isoformat()
        }
        for f in feedback_records
    ]
    
    return ApiResponseSchema(
        success=True,
        data={
            "user_id": user_id,
            "feedback_count": len(feedback_data),
            "feedback": feedback_data
        },
        timestamp=datetime.utcnow()
    )


@router.post("/{recommendation_id}/helpful", response_model=ApiResponseSchema)
async def mark_helpful(
    recommendation_id: str,
    user_id: str,
    db: Session = Depends(get_db)
):
    """
    Mark a recommendation as helpful
    
    Args:
        recommendation_id: The recommendation ID
        user_id: The user submitting the feedback
        
    Returns:
        Confirmation of helpful marking
    """
    recommendation_log = db.query(RecommendationsLog).filter(
        RecommendationsLog.id == recommendation_id,
        RecommendationsLog.user_id == user_id,
    ).first()

    if not recommendation_log:
        raise HTTPException(status_code=404, detail="Recommendation not found")

    feedback = db.query(TitleFeedback).filter(
        TitleFeedback.recommendation_log_id == recommendation_id,
        TitleFeedback.user_id == user_id
    ).first()
    
    if not feedback:
        feedback = TitleFeedback(
            id=str(uuid4()),
            user_id=user_id,
            title_id=recommendation_log.title_id,
            recommendation_log_id=recommendation_id,
            feedback_type=FeedbackTypeEnum.INTERESTED,
            notes="Marked as helpful",
        )
        db.add(feedback)
    else:
        feedback.updated_at = datetime.utcnow()
        if not feedback.notes:
            feedback.notes = "Marked as helpful"

    db.commit()
    
    return ApiResponseSchema(
        success=True,
        data={"recommendation_id": recommendation_id, "marked_helpful": True},
        timestamp=datetime.utcnow()
    )
