"""
User Profile API Endpoints

Handles:
- User creation and profile management
- Simple onboarding data storage
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from app.db.config import get_db
from app.models.models import User, UserProfile, TitleRefinement, Platform, UserSubscription
from uuid import uuid4

router = APIRouter(prefix="/profile", tags=["users"])


def _profile_languages(profile: UserProfile | None) -> list[str]:
    if not profile:
        return []
    if isinstance(profile.preferred_languages, list) and profile.preferred_languages:
        return [str(language) for language in profile.preferred_languages if str(language).strip()]
    if profile.language:
        return [profile.language]
    return []


# ==================== Create Complete Profile ====================

@router.post("", response_model=dict)
async def create_user_profile(
    request: dict,
    db: Session = Depends(get_db)
):
    """
    POST /profile - Create/update user profile with complete onboarding data
    
    Accepts all onboarding data at once and returns success confirmation.
    This is called at the end of the review screen.
    """
    try:
        # Generate or use existing user ID
        user_id = request.get("userId") or request.get("user_id") or str(uuid4())
        
        preferences_data = request.get("preferences", {})
        
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            # Create new user (only valid User model fields)
            user = User(
                id=user_id,
                is_active=True,
            )
            db.add(user)
            db.flush()  # get user.id before creating profile

        # Update user email if passed and currently unset
        if request.get("email") and not user.email:
            user.email = request.get("email")

        # Store preferences in UserProfile
        profile = db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
        if not profile:
            profile = UserProfile(
                id=str(uuid4()),
                user_id=user_id,
            )
            db.add(profile)

        selected_languages = [
            str(language).strip()
            for language in (preferences_data.get("languages") or [])
            if str(language).strip()
        ]

        profile.country = preferences_data.get("country")
        profile.preferred_languages = selected_languages
        profile.language = selected_languages[0] if selected_languages else "en"
        profile.favorite_genres = preferences_data.get("genres", [])
        profile.preferred_content_types = preferences_data.get("contentTypes", ["movie"])
        profile.personality_profile = preferences_data.get("psychometricAnswers", {})
        profile.genre_affinities = {g: 1.0 for g in preferences_data.get("genres", [])}
        profile.onboarding_completed_at = datetime.utcnow()

        # Persist OTT subscriptions so recommendation ranking can honor user platforms.
        selected_ott_services = [
            str(service).strip()
            for service in (preferences_data.get("ottServices") or [])
            if str(service).strip()
        ]
        db.query(UserSubscription).filter(UserSubscription.user_id == user_id).delete()
        for service_name in selected_ott_services:
            platform = (
                db.query(Platform)
                .filter(Platform.name.ilike(service_name))
                .first()
            )
            if not platform:
                platform = Platform(
                    id=str(uuid4()),
                    name=service_name,
                    is_active=True,
                )
                db.add(platform)
                db.flush()

            db.add(
                UserSubscription(
                    id=str(uuid4()),
                    user_id=user_id,
                    platform_id=platform.id,
                    is_active=True,
                )
            )

        # Persist optional title feedback from the refine step
        if "titleFeedback" in preferences_data:
            title_feedback = preferences_data.get("titleFeedback", [])
            db.query(TitleRefinement).filter(TitleRefinement.user_id == user_id).delete()
            for item in title_feedback:
                refinement = TitleRefinement(
                    id=str(uuid4()),
                    user_id=user_id,
                    title_id=item.get("contentId") or item.get("id") or "unknown",
                    refinement_type=item.get("feedback", "skip"),
                    notes=item.get("contentTitle"),
                )
                db.add(refinement)

        db.commit()
        db.refresh(user)
        
        return {
            "status": "success",
            "message": "Profile created successfully",
            "userId": user_id,
            "data": {
                "id": user_id,
                "preferences": preferences_data,
                "createdAt": datetime.utcnow().isoformat()
            }
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to create profile: {str(e)}")



# ==================== Get User Profile ====================

@router.get("/{user_id}", response_model=dict)
async def get_user_profile(
    user_id: str,
    db: Session = Depends(get_db)
):
    """
    GET /profile/{user_id} - Retrieve user profile and preferences
    """
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return {
        "status": "success",
        "data": {
            "id": user.id,
            "preferences": {
                "country": user.profile.country if user.profile else None,
                "language": user.profile.language if user.profile else None,
                "languages": _profile_languages(user.profile),
                "genres": user.profile.favorite_genres if user.profile else [],
                "contentTypes": user.profile.preferred_content_types if user.profile else [],
                "psychometricAnswers": user.profile.personality_profile if user.profile else {},
            },
            "createdAt": user.created_at.isoformat() if user.created_at else None,
            "isActive": user.is_active
        }
    }

