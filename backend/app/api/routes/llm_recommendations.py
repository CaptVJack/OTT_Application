"""
LLM Recommendation Service - API Integration Guide

Shows how to integrate the LLM service with FastAPI to create 
explanation and reranking endpoints.
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime

from app.db.config import get_db
from app.models.models import (
    User, UserProfile, UserSubscription, Title,
    PsychometricAnswer, TitleFeedback, RecommendationsLog
)
from app.schemas.schemas import (
    RecommendationsRequest,
    RecommendationsResponse,
    LLMExplanationRequest,
    LLMExplanationResponse,
)
from app.services.llm_recommendation_service import (
    RecommendationLLMService,
    UserProfileSummary,
    PsychometricSummary,
    BehavioralPreferenceSummary,
    CandidateRecommendation,
)

router = APIRouter(prefix="/api/recommendations", tags=["recommendations"])

# Initialize LLM service (singleton)
_llm_service = RecommendationLLMService(
    llm_provider="openai",
    model="gpt-4-turbo",
    temperature=0.7,
)


# ============================================================================
# API Endpoint: Explain Recommendations
# ============================================================================

@router.post("/explain")
async def explain_recommendations(
    user_id: str = Query(..., description="User ID"),
    top_k: int = Query(10, ge=5, le=20, description="Top K to explain"),
    db: Session = Depends(get_db),
) -> LLMExplanationResponse:
    """
    Generate LLM-powered explanations for top recommendations.
    
    Args:
        user_id: User ID
        top_k: Number of recommendations to explain (5-20)
        db: Database session
        
    Returns:
        Explanations with safety validation
        
    Raises:
        HTTPException 404: User not found
        HTTPException 500: LLM service error
    """
    
    # Verify user exists
    user = db.query(User).filter_by(id=user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    try:
        # Build input objects from database
        user_profile = _load_user_profile_summary(user, db)
        psychometric = _load_psychometric_summary(user, db)
        behavior = _load_behavioral_summary(user, db)
        
        # Get top recommendations from algorithm cache or generate fresh
        # (This would be cached recommendations from previous call)
        candidates = _get_recommendation_candidates(user_id, top_k, db)
        
        if not candidates:
            raise HTTPException(status_code=400, detail="No recommendations available")
        
        # Call LLM service for explanations
        llm_response = _llm_service.explain_recommendations(
            recommendations=candidates,
            user_profile=user_profile,
            psychometric=psychometric,
            behavior=behavior,
            use_fallback_if_error=True,
        )
        
        # Format response
        return _format_explanation_response(
            user_id=user_id,
            llm_response=llm_response,
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Explanation generation failed: {str(e)}"
        )


# ============================================================================
# API Endpoint: Rerank Recommendations
# ============================================================================

@router.post("/{user_id}/rerank")
async def rerank_recommendations(
    user_id: str = Query(..., description="User ID"),
    top_k: int = Query(10, ge=5, le=20, description="Return top K"),
    db: Session = Depends(get_db),
) -> dict:
    """
    Rerank top recommendations based on current mood.
    
    Args:
        user_id: User ID
        top_k: Number of results to return (5-20)
        db: Database session
        
    Returns:
        Reranked title IDs with reasoning
    """
    
    user = db.query(User).filter_by(id=user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    try:
        user_profile = _load_user_profile_summary(user, db)
        psychometric = _load_psychometric_summary(user, db)
        behavior = _load_behavioral_summary(user, db)
        candidates = _get_recommendation_candidates(user_id, 20, db)
        
        if not candidates:
            raise HTTPException(status_code=400, detail="No recommendations available")
        
        # Call reranking
        reranked_ids, reason, used_llm = _llm_service.rerank_recommendations(
            recommendations=candidates,
            user_profile=user_profile,
            psychometric=psychometric,
            behavior=behavior,
            top_k=top_k,
            use_fallback_if_error=True,
        )
        
        return {
            "user_id": user_id,
            "reranked_titles": reranked_ids,
            "reranking_reason": reason or "Adjusted based on your current state",
            "used_llm": used_llm,
            "count": len(reranked_ids),
            "timestamp": datetime.utcnow().isoformat() + "Z",
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Reranking failed: {str(e)}"
        )


# ============================================================================
# API Endpoint: Combined Explain + Rerank
# ============================================================================

@router.post("/{user_id}/explain-and-rerank")
async def explain_and_rerank(
    user_id: str,
    top_k: int = Query(10, ge=5, le=20),
    db: Session = Depends(get_db),
) -> dict:
    """
    Generate explanations AND rerank in single call.
    More efficient than two separate calls.
    """
    
    user = db.query(User).filter_by(id=user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    try:
        user_profile = _load_user_profile_summary(user, db)
        psychometric = _load_psychometric_summary(user, db)
        behavior = _load_behavioral_summary(user, db)
        candidates = _get_recommendation_candidates(user_id, 20, db)
        
        if not candidates:
            raise HTTPException(status_code=400, detail="No recommendations")
        
        # Get explanations
        explanations = _llm_service.explain_recommendations(
            recommendations=candidates,
            user_profile=user_profile,
            psychometric=psychometric,
            behavior=behavior,
            use_fallback_if_error=True,
        )
        
        # Get reranking
        reranked_ids, reason, used_llm = _llm_service.rerank_recommendations(
            recommendations=candidates,
            user_profile=user_profile,
            psychometric=psychometric,
            behavior=behavior,
            top_k=top_k,
            use_fallback_if_error=True,
        )
        
        # Combine results
        reranked_explanations = [
            {
                "title_id": exp.title_id,
                "title": exp.title,
                "explanation": exp.explanation,
                "reasons": exp.reasons,
                "confidence": exp.confidence,
            }
            for exp in explanations.explanations
            if exp.title_id in reranked_ids
        ]
        
        return {
            "user_id": user_id,
            "reranked_titles": reranked_ids,
            "explanations": reranked_explanations,
            "reranking_reason": reason,
            "used_llm": used_llm,
            "timestamp": datetime.utcnow().isoformat() + "Z",
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed: {str(e)}")


# ============================================================================
# Helper Functions: Data Loading from Database
# ============================================================================

def _load_user_profile_summary(
    user: 'User',
    db: Session,
) -> UserProfileSummary:
    """Build UserProfileSummary from database."""
    
    profile = user.profile
    subscriptions = db.query(UserSubscription).filter_by(
        user_id=user.id,
        is_active=True,
    ).all()
    
    disliked = db.query(TitleFeedback).filter_by(
        user_id=user.id,
        feedback_type="not_interested",
    ).all()
    
    return UserProfileSummary(
        user_id=user.id,
        favorite_genres=profile.favorite_genres,
        preferred_languages=[profile.language],
        subscribed_platforms=[s.platform for s in subscriptions],
        disliked_titles=[f.title_id for f in disliked],
    )


def _load_psychometric_summary(
    user: 'User',
    db: Session,
) -> PsychometricSummary:
    """Load latest psychometric assessment."""
    
    assessment = db.query(PsychometricAnswer)\
        .filter_by(user_id=user.id)\
        .order_by(PsychometricAnswer.created_at.desc())\
        .first()
    
    if not assessment:
        # Return neutral defaults
        return PsychometricSummary(
            energy_level=5.0,
            emotional_mood=5.0,
            attention_span=5.0,
            social_context="alone",
            time_available="ample",
        )
    
    # Convert from 1-10 to time_available categories
    time_available = "limited" if assessment.time_commitment < 4 else \
                     "moderate" if assessment.time_commitment < 7 else "ample"
    
    return PsychometricSummary(
        energy_level=assessment.energy_level,
        emotional_mood=assessment.emotional_mood,
        attention_span=assessment.attention_span,
        social_context=assessment.social_context,
        time_available=time_available,
    )


def _load_behavioral_summary(
    user: 'User',
    db: Session,
) -> BehavioralPreferenceSummary:
    """Build behavioral summary from feedback history."""
    
    # Get recent feedback
    all_feedback = db.query(TitleFeedback)\
        .filter_by(user_id=user.id)\
        .order_by(TitleFeedback.created_at.desc())\
        .limit(100)\
        .all()
    
    # Get titles they liked
    liked_titles = [f.title_id for f in all_feedback 
                    if f.feedback_type == "interested"]
    
    # Load those titles to identify genre patterns
    liked_genre_counts = {}
    if liked_titles:
        titles = db.query(Title).filter(Title.id.in_(liked_titles)).all()
        for title in titles:
            for genre in title.genres:
                liked_genre_counts[genre] = liked_genre_counts.get(genre, 0) + 1
    
    recently_liked = sorted(
        liked_genre_counts.items(),
        key=lambda x: x[1],
        reverse=True,
    )[:3]
    
    # Similar for skipped
    skipped_titles = [f.title_id for f in all_feedback 
                      if f.feedback_type == "will_watch_later"]
    skipped_genres = {}
    if skipped_titles:
        titles = db.query(Title).filter(Title.id.in_(skipped_titles)).all()
        for title in titles:
            for genre in title.genres:
                skipped_genres[genre] = skipped_genres.get(genre, 0) + 1
    
    often_skipped = [g for g, _ in sorted(
        skipped_genres.items(),
        key=lambda x: x[1],
        reverse=True,
    )[:3]]
    
    # Extract directors and cast from liked titles
    all_directors = []
    all_cast = []
    if liked_titles:
        titles = db.query(Title).filter(Title.id.in_(liked_titles)).all()
        for title in titles:
            all_directors.extend(title.directors or [])
            all_cast.extend(title.cast or [])
    
    director_counts = {}
    for director in all_directors:
        director_counts[director] = director_counts.get(director, 0) + 1
    
    preferred_directors = [d for d, _ in sorted(
        director_counts.items(),
        key=lambda x: x[1],
        reverse=True,
    )[:3]]
    
    return BehavioralPreferenceSummary(
        recently_liked_genres=[g for g, _ in recently_liked],
        often_skipped_genres=often_skipped,
        preferred_cast_members=all_cast[:3],
        preferred_directors=preferred_directors,
        watch_time_distribution={
            "movies": len([f for f in all_feedback if f.feedback_type == "interested"]) / max(1, len(all_feedback)),
            "series": 0.0,  # Would need series detection
        },
    )


def _get_recommendation_candidates(
    user_id: str,
    top_k: int,
    db: Session,
) -> List[CandidateRecommendation]:
    """Get top K recommendations from the most recent RecommendationsLog session."""

    # Find the most recent session_id for this user
    latest_log = (
        db.query(RecommendationsLog)
        .filter(RecommendationsLog.user_id == user_id)
        .order_by(RecommendationsLog.created_at.desc())
        .first()
    )

    if not latest_log or not latest_log.session_id:
        return []

    # Load all records from that session, ordered by rank
    session_logs = (
        db.query(RecommendationsLog)
        .filter(
            RecommendationsLog.user_id == user_id,
            RecommendationsLog.session_id == latest_log.session_id,
        )
        .order_by(RecommendationsLog.rank_position)
        .limit(top_k)
        .all()
    )

    candidates = []
    for log in session_logs:
        title = db.query(Title).filter(Title.id == log.title_id).first()
        candidates.append(
            CandidateRecommendation(
                title_id=log.title_id,
                title=title.title if title else log.title_id,
                match_score=log.match_score,
                rank=log.rank_position,
                reason=log.recommendation_reason or "Recommended based on your preferences",
            )
        )

    return candidates


def _format_explanation_response(
    user_id: str,
    llm_response,
) -> dict:
    """Format LLM response for API."""
    
    return {
        "user_id": user_id,
        "explanations": [
            {
                "title_id": exp.title_id,
                "title": exp.title,
                "explanation": exp.explanation,
                "reasons": exp.reasons,
                "confidence": exp.confidence,
            }
            for exp in llm_response.explanations
        ],
        "used_llm": llm_response.used_llm,
        "model_used": llm_response.model_used,
        "timestamp": llm_response.generated_at,
    }


# ============================================================================
# Setup in FastAPI App
# ============================================================================

"""
To include this router in your FastAPI app, add to main.py:

from app.api.routes import llm_recommendations

app = FastAPI(title="CinemaMatch API")
app.include_router(llm_recommendations.router)

This creates the following endpoints:
- POST /api/recommendations/explain
- POST /api/recommendations/{user_id}/rerank
- POST /api/recommendations/{user_id}/explain-and-rerank
"""
