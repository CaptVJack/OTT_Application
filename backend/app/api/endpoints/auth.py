"""Authentication API endpoints.

Provides:
- Register
- Login
- Current session lookup
"""

from datetime import datetime

from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session

from app.db.config import get_db
from app.models.models import (
    Assessment,
    FeedbackTypeEnum,
    RecommendationsLog,
    Title,
    TitleFeedback,
    TitleRefinement,
    User,
    UserCredential,
    UserProfile,
)
from app.schemas.schemas import (
    AuthLoginRequest,
    AuthRegisterRequest,
    AuthSessionResponse,
    AuthUserSummary,
)
from app.utils.auth import create_access_token, decode_access_token, hash_password, verify_password
router = APIRouter(prefix="/auth", tags=["auth"])


LANGUAGE_ALIASES = {
    "english": {"english", "en"},
    "tamil": {"tamil", "ta"},
    "telugu": {"telugu", "te"},
    "hindi": {"hindi", "hi"},
    "malayalam": {"malayalam", "ml"},
    "kannada": {"kannada", "kn"},
    "japanese": {"japanese", "ja"},
    "korean": {"korean", "ko"},
    "spanish": {"spanish", "es"},
    "french": {"french", "fr"},
}


def _normalize_language(language: str | None) -> str:
    if not language:
        return ""
    candidate = language.strip().lower()
    for canonical, aliases in LANGUAGE_ALIASES.items():
        if candidate in aliases:
            return canonical
    return candidate


def _profile_languages(profile: UserProfile | None) -> list[str]:
    if not profile:
        return []
    if isinstance(profile.preferred_languages, list) and profile.preferred_languages:
        return [str(language) for language in profile.preferred_languages if str(language).strip()]
    if profile.language:
        return [profile.language]
    return []


def _matches_profile_language(title: Title, preferred_languages: list[str]) -> bool:
    if not preferred_languages:
        return True

    meta = title.meta_info if isinstance(title.meta_info, dict) else {}
    original_language = _normalize_language(meta.get("original_language"))
    normalized_preferences = {
        _normalize_language(language)
        for language in preferred_languages
        if _normalize_language(language)
    }

    if original_language and original_language != "unknown":
        return original_language in normalized_preferences

    language_codes = meta.get("language_codes") if isinstance(meta.get("language_codes"), list) else []
    normalized_codes = {_normalize_language(str(code)) for code in language_codes}
    return any(code in normalized_preferences for code in normalized_codes)


def _build_user_summary(db: Session, user_id: str) -> AuthUserSummary:
    return AuthUserSummary(
        recommendations_given=db.query(RecommendationsLog).filter(RecommendationsLog.user_id == user_id).count(),
        feedback_taken=db.query(TitleFeedback).filter(TitleFeedback.user_id == user_id).count(),
        title_refinements=db.query(TitleRefinement).filter(TitleRefinement.user_id == user_id).count(),
        assessments_submitted=db.query(Assessment).filter(Assessment.user_id == user_id).count(),
    )


def _validate_and_get_user(
    authorization: str | None,
    db: Session,
) -> tuple[dict, User]:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Missing bearer token")

    token = authorization.split(" ", 1)[1].strip()
    claims = decode_access_token(token)
    if not claims or not claims.get("sub"):
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    user_id = claims["sub"]
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return claims, user


@router.post("/register", response_model=AuthSessionResponse)
async def register(payload: AuthRegisterRequest, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == payload.email).first()
    if existing:
        raise HTTPException(status_code=409, detail="Email already registered")

    user = User(
        email=payload.email,
        is_active=True,
        last_active_at=datetime.utcnow(),
    )
    db.add(user)
    db.flush()

    credential = UserCredential(
        user_id=user.id,
        password_hash=hash_password(payload.password),
        display_name=payload.display_name,
        last_login_at=datetime.utcnow(),
    )
    db.add(credential)
    db.commit()
    db.refresh(user)

    token = create_access_token(subject=user.id, extra_claims={"email": user.email})

    return AuthSessionResponse(
        access_token=token,
        user_id=user.id,
        email=user.email or payload.email,
        display_name=credential.display_name,
        profile_completed=bool(user.profile),
        summary=_build_user_summary(db, user.id),
    )


@router.post("/login", response_model=AuthSessionResponse)
async def login(payload: AuthLoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not user.credentials:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    if not verify_password(payload.password, user.credentials.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    user.last_active_at = datetime.utcnow()
    user.credentials.last_login_at = datetime.utcnow()
    db.commit()

    token = create_access_token(subject=user.id, extra_claims={"email": user.email})

    return AuthSessionResponse(
        access_token=token,
        user_id=user.id,
        email=user.email or payload.email,
        display_name=user.credentials.display_name,
        profile_completed=bool(user.profile),
        summary=_build_user_summary(db, user.id),
    )


@router.get("/me", response_model=AuthSessionResponse)
async def me(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
):
    claims, user = _validate_and_get_user(authorization, db)
    token = authorization.split(" ", 1)[1].strip()

    return AuthSessionResponse(
        access_token=token,
        user_id=user.id,
        email=user.email or claims.get("email", ""),
        display_name=user.credentials.display_name if user.credentials else None,
        profile_completed=bool(user.profile),
        summary=_build_user_summary(db, user.id),
    )


@router.get("/dashboard", response_model=dict)
async def dashboard(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
):
    claims, user = _validate_and_get_user(authorization, db)
    profile = db.query(UserProfile).filter(UserProfile.user_id == user.id).first()

    preferred_languages = _profile_languages(profile)

    recent_logs = (
        db.query(RecommendationsLog)
        .filter(RecommendationsLog.user_id == user.id)
        .order_by(RecommendationsLog.created_at.desc())
        .limit(30)
        .all()
    )

    title_ids = [log.title_id for log in recent_logs]
    title_rows = []
    if title_ids:
        title_rows = db.query(Title).filter(Title.id.in_(title_ids)).all()
    title_by_id = {title.id: title for title in title_rows}

    log_ids = [log.id for log in recent_logs]
    feedback_rows = []
    if log_ids:
        feedback_rows = (
            db.query(TitleFeedback)
            .filter(TitleFeedback.user_id == user.id, TitleFeedback.recommendation_log_id.in_(log_ids))
            .all()
        )
    feedback_by_log = {row.recommendation_log_id: row for row in feedback_rows}

    last_recommendations = []
    for log in recent_logs:
        title_row = title_by_id.get(log.title_id)
        if title_row and not _matches_profile_language(title_row, preferred_languages):
            continue

        existing_feedback = feedback_by_log.get(log.id)
        existing_feedback_type = existing_feedback.feedback_type.value if existing_feedback else None
        if existing_feedback_type == FeedbackTypeEnum.NOT_INTERESTED.value:
            normalized_feedback = "disliked"
        elif existing_feedback_type == FeedbackTypeEnum.ALREADY_WATCHED.value:
            normalized_feedback = "watched"
        elif existing_feedback_type == FeedbackTypeEnum.INTERESTED.value:
            normalized_feedback = "liked"
        elif existing_feedback_type == FeedbackTypeEnum.WILL_WATCH_LATER.value:
            normalized_feedback = "neutral"
        else:
            normalized_feedback = None

        last_recommendations.append(
            {
                "recommendation_id": log.id,
                "title_id": log.title_id,
                "title": title_row.title if title_row else log.title_id,
                "genres": (
                    (title_row.meta_info or {}).get("genres", [])
                    if title_row and isinstance(title_row.meta_info, dict)
                    else (title_row.tags if title_row else [])
                ),
                "recommended_at": log.created_at.isoformat() if log.created_at else None,
                "had_feedback": bool(log.had_feedback),
                "existing_feedback": normalized_feedback,
            }
        )

        if len(last_recommendations) >= 5:
            break

    return {
        "user": {
            "id": user.id,
            "email": user.email or claims.get("email", ""),
            "display_name": user.credentials.display_name if user.credentials else None,
            "country": profile.country if profile else None,
            "language": profile.language if profile else None,
            "languages": preferred_languages,
        },
        "profile_completed": bool(profile),
        "summary": _build_user_summary(db, user.id).model_dump(),
        "previous_selections": {
            "country": profile.country if profile else None,
            "language": profile.language if profile else None,
            "languages": preferred_languages,
            "genres": profile.favorite_genres if profile and profile.favorite_genres else [],
            "content_types": profile.preferred_content_types if profile and profile.preferred_content_types else [],
            "psychometric_answers": profile.personality_profile if profile and profile.personality_profile else {},
        },
        "last_recommendations": last_recommendations,
        "pending_feedback_count": sum(1 for item in last_recommendations if not item["existing_feedback"]),
    }
