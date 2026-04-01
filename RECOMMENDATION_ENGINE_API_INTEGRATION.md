# Recommendation Engine - API Integration Guide

## Overview

This guide shows how to integrate the recommendation engine with the FastAPI backend to create API endpoints for client consumption.

---

## API Endpoint Design

### Endpoint 1: Get Recommendations

**Route:** `POST /api/recommendations`

**Purpose:** Generate top 20 recommendations for a user

**Request:**
```json
{
  "user_id": "user_123",
  "limit": 20
}
```

**Response:**
```json
{
  "user_id": "user_123",
  "recommendations": [
    {
      "rank": 1,
      "title_id": "tt0111161",
      "title": "The Shawshank Redemption",
      "match_score": 92.5,
      "explanation": "Matches your favorite genres, fits your current mood, and is highly rated.",
      "genres": ["Drama", "Adventure"],
      "imdb_rating": 9.3,
      "available_platforms": ["Netflix", "HuluPlus"],
      "components": {
        "explicit_preferences": 85,
        "psychometric_fit": 95,
        "feedback_boost": 90,
        "content_quality": 85
      }
    },
    // ... 19 more recommendations
  ],
  "generated_at": "2026-03-15T10:30:00Z",
  "algorithm_version": "1.0.0"
}
```

**Status Codes:**
- `200 OK` - Success
- `400 Bad Request` - Invalid user_id
- `404 Not Found` - User not found
- `500 Internal Server Error` - Engine error

---

### Endpoint 2: Get Recommendation Details

**Route:** `GET /api/recommendations/{recommendation_id}/explain`

**Purpose:** Get detailed explanation for why a specific recommendation was made

**Response:**
```json
{
  "recommendation_id": "rec_12345",
  "title": "The Shawshank Redemption",
  "match_score": 92.5,
  "detailed_explanation": "Based on our analysis:\n- Genre match: You love Drama (your #1 favorite) ✓\n- Mood fit: You're currently happy and focused, perfect for character-driven content ✓\n- Your history: Similar to The Godfather which you loved ✓\n- Quality: 9.3/10 rating from 2.5M+ viewers ✓",
  "components": {
    "explicit_preferences": {
      "score": 85,
      "reasons": [
        "Matches your favorite genres (Drama)",
        "Available on your subscribed platforms"
      ]
    },
    "psychometric_fit": {
      "score": 95,
      "reasons": [
        "You're energetic and focused - perfect for serious drama",
        "Character-driven story matches your attention span"
      ]
    },
    "feedback_boost": {
      "score": 90,
      "reasons": [
        "Similar to The Godfather (which you rated 5/5)",
        "Same director as other films you liked"
      ]
    },
    "content_quality": {
      "score": 85,
      "reasons": [
        "Highly rated (9.3/10)",
        "Classic from 1994"
      ]
    }
  }
}
```

---

### Endpoint 3: Get Cached Recommendations

**Route:** `GET /api/recommendations/{user_id}`

**Purpose:** Get cached recommendations (24h TTL)

**Response:** Same as Endpoint 1, plus cache metadata

```json
{
  "user_id": "user_123",
  "cached": true,
  "cache_age_minutes": 45,
  "recommendations": [...],
  "generated_at": "2026-03-15T09:45:00Z",
  "expires_at": "2026-03-16T10:30:00Z"
}
```

---

### Endpoint 4: Refresh Recommendations

**Route:** `POST /api/recommendations/{user_id}/refresh`

**Purpose:** Clear cache and generate fresh recommendations

**Request:**
```json
{
  "force_refresh": true
}
```

**Response:** Same as Endpoint 1 (fresh generation)

---

## Implementation Code

### Main Recommendation Route

**File:** `backend/app/api/routes/recommendations.py`

```python
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from app.db.config import get_db
from app.models.models import (
    User, UserProfile, UserSubscription, 
    PsychometricAnswer, UserFeedback, Title,
    RecommendationsLog
)
from app.schemas.schemas import (
    RecommendationResponse,
    RecommendationsListResponse,
)
from app.services.recommendation_engine import (
    HybridRecommendationEngine,
    UserPreferences,
    PsychometricProfile,
    UserFeedback as EngineFeedback,
    TitleMetadata,
)

router = APIRouter(prefix="/api/recommendations", tags=["recommendations"])

# Cache for recommendations (in-memory for now, Redis for production)
_recommendation_cache = {}

@router.post("/")
async def get_recommendations(
    user_id: str,
    limit: int = Query(20, ge=5, le=50),
    use_cache: bool = Query(True),
    db: Session = Depends(get_db),
) -> RecommendationsListResponse:
    """
    Generate top-N recommendations for user.
    
    Args:
        user_id: User ID
        limit: Number of recommendations (5-50)
        use_cache: Use cached results if available
        
    Returns:
        List of top N recommendations with scores and explanations
        
    Raises:
        HTTPException 404: User not found
        HTTPException 500: Recommendation engine error
    """
    
    # Check cache first
    if use_cache:
        cached = _get_cached_recommendations(user_id)
        if cached:
            return cached
    
    # Get user from database
    user = db.query(User).filter_by(id=user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    try:
        # Build recommendation inputs from database
        user_prefs = _load_user_preferences(user, db)
        psychometric = _load_psychometric_profile(user, db)
        feedback = _load_user_feedback(user, db)
        catalog = _load_title_catalog(db)
        
        # Generate recommendations
        engine = HybridRecommendationEngine()
        results = engine.recommend(
            user_prefs=user_prefs,
            psychometric=psychometric,
            feedback=feedback,
            catalog=catalog,
            top_k=limit,
        )
        
        # Convert to response format
        response = _format_recommendation_response(user_id, results)
        
        # Log recommendations
        _log_recommendations(user_id, results, db)
        
        # Cache results
        _set_cached_recommendations(user_id, response, ttl_hours=24)
        
        return response
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Recommendation error: {str(e)}")


@router.get("/{user_id}")
async def get_cached_recommendations(
    user_id: str,
    db: Session = Depends(get_db),
):
    """Get cached recommendations for user (or generate if expired)."""
    
    # Check cache
    cached = _get_cached_recommendations(user_id)
    if cached:
        return {
            **cached,
            "cached": True,
            "cache_age_minutes": _get_cache_age(user_id),
            "expires_at": _get_cache_expiry(user_id),
        }
    
    # Cache miss or expired, generate fresh
    return await get_recommendations(user_id, limit=20, use_cache=False, db=db)


@router.post("/{user_id}/refresh")
async def refresh_recommendations(
    user_id: str,
    db: Session = Depends(get_db),
):
    """Force refresh recommendations (clear cache)."""
    
    # Clear cache
    _clear_cache(user_id)
    
    # Generate fresh
    return await get_recommendations(user_id, limit=20, use_cache=False, db=db)


@router.get("/{recommendation_id}/explain")
async def explain_recommendation(
    recommendation_id: str,
    db: Session = Depends(get_db),
):
    """Get detailed explanation for a recommendation."""
    
    # Look up recommendation log
    rec_log = db.query(RecommendationsLog).filter_by(
        id=recommendation_id
    ).first()
    
    if not rec_log:
        raise HTTPException(status_code=404, detail="Recommendation not found")
    
    # Get title details
    title = db.query(Title).filter_by(id=rec_log.title_id).first()
    
    # Build detailed explanation
    explanation = _build_detailed_explanation(
        title=title,
        rec_log=rec_log,
        components=rec_log.components,  # JSON stored in DB
    )
    
    return {
        "recommendation_id": recommendation_id,
        "title": title.title,
        "match_score": rec_log.match_score,
        "detailed_explanation": explanation["text"],
        "components": explanation["components"],
    }


# ============================================================================
# Helper Functions
# ============================================================================

def _load_user_preferences(user: User, db: Session) -> UserPreferences:
    """Load user preferences from database."""
    
    profile = user.profile
    subscriptions = db.query(UserSubscription).filter_by(
        user_id=user.id, is_active=True
    ).all()
    
    return UserPreferences(
        user_id=user.id,
        country=profile.country,
        subscribed_platforms=[s.platform for s in subscriptions],
        favorite_genres=profile.favorite_genres,
        preferred_languages=[profile.language],
        preferred_content_types=profile.preferred_content_types,
    )


def _load_psychometric_profile(user: User, db: Session) -> PsychometricProfile:
    """Load latest psychometric assessment."""
    
    # Get most recent assessment
    assessment = db.query(PsychometricAnswer)\
        .filter_by(user_id=user.id)\
        .order_by(PsychometricAnswer.created_at.desc())\
        .first()
    
    if not assessment:
        # Return neutral defaults if no assessment yet
        return PsychometricProfile(
            user_id=user.id,
            energy_level=5.0,
            emotional_mood=5.0,
            attention_span=5.0,
            social_context="alone",
            time_commitment=5.0,
        )
    
    return PsychometricProfile(
        user_id=user.id,
        energy_level=assessment.energy_level,
        emotional_mood=assessment.emotional_mood,
        attention_span=assessment.attention_span,
        social_context=assessment.social_context,
        time_commitment=assessment.time_commitment,
    )


def _load_user_feedback(user: User, db: Session) -> EngineFeedback:
    """Load user feedback history."""
    
    feedback_records = db.query(UserFeedback).filter_by(
        user_id=user.id
    ).all()
    
    return EngineFeedback(
        user_id=user.id,
        liked_titles=[
            f.title_id for f in feedback_records 
            if f.feedback_type == "interested"
        ],
        disliked_titles=[
            f.title_id for f in feedback_records 
            if f.feedback_type == "not_interested"
        ],
        skipped_titles=[
            f.title_id for f in feedback_records 
            if f.feedback_type == "will_watch_later"
        ],
    )


def _load_title_catalog(db: Session) -> list[TitleMetadata]:
    """Load all available titles."""
    
    titles = db.query(Title).all()
    
    return [
        TitleMetadata(
            title_id=t.id,
            title=t.title,
            content_type=t.content_type,
            genres=t.genres,
            mood_tags=t.mood_tags,
            complexity_tags=t.complexity_tags,
            languages=t.languages,
            runtime_minutes=t.runtime_minutes,
            directors=t.directors,
            cast=t.cast,
            year=t.year,
            imdb_rating=t.imdb_rating,
            available_platforms=t.available_platforms,
            available_country=t.available_country,
            popularity_score=t.popularity_score,
        )
        for t in titles
    ]


def _format_recommendation_response(user_id: str, results: list) -> dict:
    """Format engine results for API response."""
    
    return {
        "user_id": user_id,
        "recommendations": [
            {
                "rank": rec.rank,
                "title_id": rec.title_id,
                "title": rec.title,
                "match_score": round(rec.match_score, 1),
                "explanation": rec.explanation,
                "genres": rec.genres,  # Assuming rec has this
                "imdb_rating": rec.imdb_rating,  # Assuming rec has this
                "available_platforms": rec.available_platforms,
                "components": rec.components,
            }
            for rec in results
        ],
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "algorithm_version": "1.0.0",
    }


def _log_recommendations(user_id: str, results: list, db: Session):
    """Log recommendations to database for analytics."""
    
    from app.models.models import RecommendationsLog
    
    for result in results:
        log = RecommendationsLog(
            user_id=user_id,
            title_id=result.title_id,
            match_score=result.match_score,
            rank_position=result.rank,
            recommendation_reason=result.explanation,
            components_json=result.components,
            algorithm_version="1.0.0",
            created_at=datetime.utcnow(),
        )
        db.add(log)
    
    db.commit()


def _build_detailed_explanation(title: Title, rec_log, components: dict) -> dict:
    """Build detailed explanation from components."""
    
    # This would construct a detailed narrative explanation
    # For now, returning structured component breakdown
    
    explanation_text = f"We think you'll love '{title.title}'!\n\n"
    
    if components.get("explicit_preferences"):
        explanation_text += f"✓ Genre match ({components['explicit_preferences']:.0f}): "
        explanation_text += f"Matches your favorite genres\n"
    
    if components.get("psychometric_fit"):
        explanation_text += f"✓ Mood fit ({components['psychometric_fit']:.0f}): "
        explanation_text += f"Perfect for your current mood and energy level\n"
    
    if components.get("feedback_boost"):
        explanation_text += f"✓ Based on history ({components['feedback_boost']:.0f}): "
        explanation_text += f"Similar to titles you've loved\n"
    
    if components.get("content_quality"):
        explanation_text += f"✓ Quality ({components['content_quality']:.0f}): "
        explanation_text += f"Highly rated (IMDb {title.imdb_rating})\n"
    
    return {
        "text": explanation_text,
        "components": {
            "explicit_preferences": {
                "score": components.get("explicit_preferences", 0),
                "reasons": ["Matches your favorite genres"],
            },
            "psychometric_fit": {
                "score": components.get("psychometric_fit", 0),
                "reasons": ["Fits your current mood and energy level"],
            },
            "feedback_boost": {
                "score": components.get("feedback_boost", 0),
                "reasons": ["Similar to content you've enjoyed"],
            },
            "content_quality": {
                "score": components.get("content_quality", 0),
                "reasons": [f"Highly rated ({title.imdb_rating}/10)"],
            },
        },
    }


# ============================================================================
# Cache Functions (In-Memory for MVP, Redis for Production)
# ============================================================================

def _get_cached_recommendations(user_id: str):
    """Get cached recommendations if not expired."""
    
    if user_id in _recommendation_cache:
        cached_data = _recommendation_cache[user_id]
        if datetime.utcnow() < cached_data["expires_at"]:
            return cached_data["data"]
        else:
            # Expired, remove from cache
            del _recommendation_cache[user_id]
    
    return None


def _set_cached_recommendations(user_id: str, data: dict, ttl_hours: int = 24):
    """Cache recommendations with TTL."""
    
    _recommendation_cache[user_id] = {
        "data": data,
        "created_at": datetime.utcnow(),
        "expires_at": datetime.utcnow() + timedelta(hours=ttl_hours),
    }


def _clear_cache(user_id: str):
    """Clear cached recommendations for user."""
    
    if user_id in _recommendation_cache:
        del _recommendation_cache[user_id]


def _get_cache_age(user_id: str) -> int:
    """Get age of cached recommendations in minutes."""
    
    if user_id in _recommendation_cache:
        age = datetime.utcnow() - _recommendation_cache[user_id]["created_at"]
        return int(age.total_seconds() / 60)
    
    return 0


def _get_cache_expiry(user_id: str) -> str:
    """Get cache expiry timestamp."""
    
    if user_id in _recommendation_cache:
        return _recommendation_cache[user_id]["expires_at"].isoformat() + "Z"
    
    return None
```

---

## Include in Main Router

**File:** `backend/app/main.py`

```python
from fastapi import FastAPI
from app.api.routes import recommendations

app = FastAPI(title="CinemaMatch API")

# Include recommendations router
app.include_router(recommendations.router)
```

---

## Pydantic Response Schemas

**File:** `backend/app/schemas/schemas.py` (add these)

```python
from pydantic import BaseModel, Field
from typing import Dict, List

class RecommendationResult(BaseModel):
    rank: int
    title_id: str
    title: str
    match_score: float = Field(ge=0, le=100)
    explanation: str
    genres: List[str]
    imdb_rating: float
    available_platforms: List[str]
    components: Dict[str, float]
    
    class Config:
        schema_extra = {
            "example": {
                "rank": 1,
                "title_id": "tt0111161",
                "title": "The Shawshank Redemption",
                "match_score": 92.5,
                "explanation": "Matches your favorite genres...",
                "genres": ["Drama"],
                "imdb_rating": 9.3,
                "available_platforms": ["Netflix"],
                "components": {
                    "explicit_preferences": 85,
                    "psychometric_fit": 95,
                    "feedback_boost": 90,
                    "content_quality": 85,
                }
            }
        }

class RecommendationsListResponse(BaseModel):
    user_id: str
    recommendations: List[RecommendationResult]
    generated_at: str
    algorithm_version: str = "1.0.0"
    cached: bool = False
    cache_age_minutes: int = None
    expires_at: str = None
```

---

## Testing the API

### With curl

```bash
# Get recommendations
curl -X POST "http://localhost:8000/api/recommendations?user_id=user_123&limit=20" \
  -H "Content-Type: application/json"

# Get cached recommendations
curl -X GET "http://localhost:8000/api/recommendations/user_123" \
  -H "Content-Type: application/json"

# Refresh recommendations
curl -X POST "http://localhost:8000/api/recommendations/user_123/refresh" \
  -H "Content-Type: application/json"

# Get detailed explanation
curl -X GET "http://localhost:8000/api/recommendations/rec_12345/explain" \
  -H "Content-Type: application/json"
```

### With FastAPI Swagger UI

1. Start backend: `python -m uvicorn app.main:app --reload`
2. Visit: `http://localhost:8000/docs`
3. Look for `/api/recommendations` section
4. Click "Try it out"
5. Enter user_id and test

---

## Production Considerations

### Caching
- Current: In-memory (loses on restart)
- Production: Use Redis or database-backed cache
- TTL: 24 hours (configurable)
- Clear on: New feedback, new assessment

### Performance
- Catalog size: 10k+ titles
- Use pandas vectorization for batch operations
- Consider async database queries
- Add query result caching (LIMIT 20 most recent)

### Monitoring
- Log request latency
- Track empty results (recommendations < limit)
- Monitor error rates
- Alert if generation takes >1 second

### Security
- Validate user_id existence
- Rate limit recommendations endpoint
- Log all recommendations for audit trail
- Validate input parameters

---

## Database Schema Integration

Ensure these models exist:
- `User` - user accounts
- `UserProfile` - preferences
- `UserSubscription` - platform access
- `PsychometricAnswer` - assessment scores
- `UserFeedback` - feedback history
- `Title` - title catalog
- `RecommendationsLog` - recommendation history

Refer to [DATABASE_SCHEMA_COMPLETE.md](DATABASE_SCHEMA_COMPLETE.md) for details.

---

**Status:** ✅ Ready to Implement  
**Estimated Integration Time:** 2-3 hours  
**Testing Time:** 1-2 hours  
**Deployment:** After unit tests + integration tests pass

