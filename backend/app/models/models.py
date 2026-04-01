"""
SQLAlchemy ORM Models for Movie Recommendation Application

Comprehensive database schema with 10 tables supporting:
- User management and profiling
- Onboarding and psychometric assessment
- Content feedback and recommendations
- Analytics and tracking
- Platform subscriptions

All models include timestamps for analytics and proper foreign key relationships.
"""

from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Float, DateTime, Boolean, JSON, Text, 
    ForeignKey, Table, Enum, UniqueConstraint, Index
)
from sqlalchemy.orm import relationship
from app.db.config import Base
import uuid
import enum


# ==================== Enums ====================

class ContentTypeEnum(str, enum.Enum):
    """Content types for recommendations"""
    MOVIE = "movie"
    SERIES = "series"
    DOCUMENTARY = "documentary"
    SPECIAL = "special"


class FeedbackTypeEnum(str, enum.Enum):
    """User feedback types on content"""
    INTERESTED = "interested"
    NOT_INTERESTED = "not_interested"
    ALREADY_WATCHED = "already_watched"
    WILL_WATCH_LATER = "will_watch_later"


class PinCodeEnum(str, enum.Enum):
    """Content rating/PIN codes"""
    G = "G"
    PG = "PG"
    PG_13 = "PG-13"
    R = "R"
    NC_17 = "NC-17"
    TV_Y = "TV-Y"
    TV_Y7 = "TV-Y7"
    TV_14 = "TV-14"
    TV_MA = "TV-MA"
    UNRATED = "UNRATED"


class OnboardingQuestionTypeEnum(str, enum.Enum):
    """Types of onboarding questions"""
    MULTIPLE_CHOICE = "multiple_choice"
    CHECKBOX = "checkbox"
    SLIDER = "slider"
    TEXT = "text"
    LIKERT = "likert"


class PsychometricDimensionEnum(str, enum.Enum):
    """Personality dimensions measured in psychometric test"""
    OPENNESS = "openness"
    CONSCIENTIOUSNESS = "conscientiousness"
    EXTRAVERSION = "extraversion"
    AGREEABLENESS = "agreeableness"
    NEUROTICISM = "neuroticism"


# ==================== Association Tables ====================

title_genre_association = Table(
    'title_genre_association',
    Base.metadata,
    Column('title_id', String, ForeignKey('titles.id'), primary_key=True),
    Column('genre', String, primary_key=True),
    Index('idx_genre', 'genre'),
)

user_favorite_genre_association = Table(
    'user_favorite_genre_association',
    Base.metadata,
    Column('user_id', String, ForeignKey('users.id'), primary_key=True),
    Column('genre', String, primary_key=True),
    Column('preference_score', Float, default=0.5),
)


# ==================== 1. Users Table ====================

class User(Base):
    """
    Core user table.
    
    Stores basic user identity and account information.
    Relationships to all user-specific data via foreign keys.
    """
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    email = Column(String(255), unique=True, nullable=True)
    phone = Column(String(20), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    last_active_at = Column(DateTime, nullable=True)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    profile = relationship("UserProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    subscriptions = relationship("UserSubscription", back_populates="user", cascade="all, delete-orphan")
    onboarding_answers = relationship("OnboardingAnswer", back_populates="user", cascade="all, delete-orphan")
    psychometric_answers = relationship("PsychometricAnswer", back_populates="user", cascade="all, delete-orphan")
    assessments = relationship("Assessment", back_populates="user", cascade="all, delete-orphan")
    title_refinements = relationship("TitleRefinement", back_populates="user", cascade="all, delete-orphan")
    title_feedbacks = relationship("TitleFeedback", back_populates="user", cascade="all, delete-orphan")
    recommendations_log = relationship("RecommendationsLog", back_populates="user", cascade="all, delete-orphan")
    credentials = relationship("UserCredential", back_populates="user", uselist=False, cascade="all, delete-orphan")
    
    # Indexes for performance
    __table_args__ = (
        Index('idx_user_email', 'email'),
        Index('idx_user_created_at', 'created_at'),
        Index('idx_user_last_active', 'last_active_at'),
    )


# ==================== 2. User Profiles Table ====================

class UserProfile(Base):
    """
    Extended user profile information (1:1 with User).
    
    Stores demographics, preferences, and derived insights
    from onboarding and psychometric assessments.
    """
    __tablename__ = "user_profiles"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey('users.id'), unique=True, nullable=False, index=True)
    
    # Demographics
    country = Column(String(100), nullable=True)
    language = Column(String(20), default="en")
    preferred_languages = Column(JSON, default=[])
    age = Column(Integer, nullable=True)
    
    # Onboarding preferences
    favorite_genres = Column(JSON, default=[])  # Listed order matters
    preferred_content_types = Column(JSON, default=[ContentTypeEnum.MOVIE.value])
    
    # Derived insights from assessments
    personality_profile = Column(JSON, default={})  # {dimension: score} from psychometric
    genre_affinities = Column(JSON, default={})  # {genre: affinity_score}
    
    # Metadata
    onboarding_completed_at = Column(DateTime, nullable=True)
    psychometric_completed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="profile")
    
    __table_args__ = (
        Index('idx_profile_country', 'country'),
    )


# ==================== 2b. User Credentials Table ====================

class UserCredential(Base):
    """
    Stores authentication credentials for a user.

    Kept in a dedicated table so auth can be introduced without changing
    existing user rows or requiring destructive schema operations.
    """
    __tablename__ = "user_credentials"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey('users.id'), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)

    # Basic profile identity used on login responses
    display_name = Column(String(120), nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    last_login_at = Column(DateTime, nullable=True)

    user = relationship("User", back_populates="credentials")

    __table_args__ = (
        Index('idx_credentials_user', 'user_id'),
    )


# ==================== 3. User Subscriptions Table ====================

class UserSubscription(Base):
    """
    User's streaming platform subscriptions.
    
    Tracks which platforms the user has access to.
    Supports analytics on content availability.
    """
    __tablename__ = "user_subscriptions"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey('users.id'), nullable=False, index=True)
    platform_id = Column(String, ForeignKey('platforms.id'), nullable=False, index=True)
    
    # Subscription tracking
    subscribed_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    unsubscribed_at = Column(DateTime, nullable=True)
    is_active = Column(Boolean, default=True)
    
    # Optional: track if shared account
    shared_with_count = Column(Integer, default=0)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="subscriptions")
    platform = relationship("Platform", back_populates="user_subscriptions")
    
    __table_args__ = (
        UniqueConstraint('user_id', 'platform_id', name='uq_user_platform'),
        Index('idx_subscription_active', 'is_active'),
    )


# ==================== 4. Onboarding Answers Table ====================

class OnboardingAnswer(Base):
    """
    User's answers during onboarding flow.
    
    Tracks responses to demographic and preference questions.
    Useful for understanding what drove recommendation decisions.
    """
    __tablename__ = "onboarding_answers"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey('users.id'), nullable=False, index=True)
    
    # Question identification
    question_key = Column(String(100), nullable=False)  # e.g., "favorite_genres", "country"
    question_type = Column(Enum(OnboardingQuestionTypeEnum), nullable=False)
    
    # Answer storage
    answer_value = Column(JSON, nullable=False)  # Value, array, or object based on question type
    
    # Metadata
    step_number = Column(Integer, nullable=True)  # which screen (1-5)
    answer_sequence = Column(Integer, nullable=True)  # position in step
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="onboarding_answers")
    
    __table_args__ = (
        Index('idx_onboarding_user_question', 'user_id', 'question_key'),
    )


# ==================== 5. Psychometric Answers Table ====================

class PsychometricAnswer(Base):
    """
    User's responses to psychometric assessment.
    
    Stores answers to personality/preference questionnaire
    used to derive personality profile and genre recommendations.
    """
    __tablename__ = "psychometric_answers"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey('users.id'), nullable=False, index=True)
    
    # Question identification
    question_id = Column(String(100), nullable=False)
    dimension = Column(Enum(PsychometricDimensionEnum), nullable=True)
    
    # Answer storage (typically numeric for personality dimension assessment)
    answer_value = Column(Float, nullable=False)  # Usually 1-5 or 1-7 scale
    
    # Session tracking (in case assessment takes multiple sittings)
    session_id = Column(String(100), nullable=True)
    sequence_number = Column(Integer, nullable=False)  # Order of this question in assessment
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="psychometric_answers")
    
    __table_args__ = (
        Index('idx_psychometric_user_session', 'user_id', 'session_id'),
    )


# ==================== 6. Title Feedback Table ====================

class TitleFeedback(Base):
    """
    User's feedback on specific titles.
    
    Tracks what the user thinks about recommended content.
    Core table for training recommendation algorithm and analytics.
    """
    __tablename__ = "title_feedback"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey('users.id'), nullable=False, index=True)
    title_id = Column(String, ForeignKey('titles.id'), nullable=False, index=True)
    
    # Feedback
    feedback_type = Column(Enum(FeedbackTypeEnum), nullable=False)
    rating = Column(Integer, nullable=True)  # Optional 1-10 rating
    notes = Column(Text, nullable=True)
    
    # Recommendation source (if this was from a recommendation)
    recommendation_log_id = Column(String, ForeignKey('recommendations_log.id'), nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="title_feedbacks")
    title = relationship("Title", back_populates="feedbacks")
    recommendation_log = relationship("RecommendationsLog", back_populates="feedback")
    
    __table_args__ = (
        Index('idx_feedback_user_title', 'user_id', 'title_id'),
        Index('idx_feedback_type', 'feedback_type'),
    )


# ==================== 7. Titles Table ====================

class Title(Base):
    """
    Movie/Series metadata cache.
    
    Stores information about content that can be recommended.
    Can be populated from external APIs (TMDB, OMDB) or manual entry.
    """
    __tablename__ = "titles"
    
    id = Column(String, primary_key=True)  # External ID (TMDB, IMDb, custom)
    
    # Basic info
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=True)
    content_type = Column(Enum(ContentTypeEnum), default=ContentTypeEnum.MOVIE, nullable=False)
    
    # Production info
    release_date = Column(DateTime, nullable=True)
    runtime_minutes = Column(Integer, nullable=True)  # For movies
    seasons = Column(Integer, nullable=True)  # For series
    episodes = Column(Integer, nullable=True)  # For series
    
    # Ratings & content
    imdb_rating = Column(Float, nullable=True)  # 0-10 scale
    pin_code = Column(Enum(PinCodeEnum), nullable=True)  # Content rating
    
    # Metadata
    poster_url = Column(String(500), nullable=True)
    backdrop_url = Column(String(500), nullable=True)
    trailer_url = Column(String(500), nullable=True)
    
    # External IDs for linking
    imdb_id = Column(String(50), nullable=True, index=True)
    tmdb_id = Column(String(50), nullable=True, index=True)
    
    # People (JSON arrays for flexibility)
    directors = Column(JSON, default=[])
    writers = Column(JSON, default=[])
    cast = Column(JSON, default=[])
    
    # Tags/metadata for analytics
    tags = Column(JSON, default=[])
    meta_info = Column(JSON, default={})  # For future extensibility
    
    # Tracking
    first_seen_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    platforms = relationship(
        "Platform",
        secondary='title_platform_map',
        back_populates="titles",
    )
    feedbacks = relationship("TitleFeedback", back_populates="title", cascade="all, delete-orphan")
    recommendations_log = relationship("RecommendationsLog", back_populates="title", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index('idx_title_name', 'title'),
        Index('idx_title_imdb', 'imdb_id'),
        Index('idx_title_tmdb', 'tmdb_id'),
        Index('idx_title_type', 'content_type'),
    )


# ==================== 8. Platforms Table ====================

class Platform(Base):
    """
    Streaming platforms (Netflix, Prime Video, etc).
    
    Tracks available streaming services.
    Used to filter recommendations based on user subscriptions.
    """
    __tablename__ = "platforms"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(100), unique=True, nullable=False)
    
    # Display info
    logo_url = Column(String(500), nullable=True)
    color_hex = Column(String(7), nullable=True)  # For UI
    
    # Service info
    is_active = Column(Boolean, default=True)
    priority_order = Column(Integer, default=100)  # Higher = more prominent
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    user_subscriptions = relationship("UserSubscription", back_populates="platform", cascade="all, delete-orphan")
    titles = relationship(
        "Title",
        secondary='title_platform_map',
        back_populates="platforms",
    )
    
    __table_args__ = (
        Index('idx_platform_active', 'is_active'),
    )


# ==================== 9. Title-Platform Mapping (Many-to-Many) ====================

class TitlePlatformMap(Base):
    """
    Maps titles to platforms where they are available.
    
    Many titles available on many platforms.
    Supports filtering recommendations by available platforms.
    """
    __tablename__ = "title_platform_map"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    title_id = Column(String, ForeignKey('titles.id'), nullable=False, index=True)
    platform_id = Column(String, ForeignKey('platforms.id'), nullable=False, index=True)
    
    # Availability info
    available_from = Column(DateTime, nullable=True)
    available_until = Column(DateTime, nullable=True)  # For time-limited availability
    is_available = Column(Boolean, default=True)
    
    # Platform-specific URL
    platform_url = Column(String(500), nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    __table_args__ = (
        UniqueConstraint('title_id', 'platform_id', name='uq_title_platform'),
    )


# ==================== 10. Assessment (Alias for PsychometricAnswer) ====================

class Assessment(Base):
    """
    User's psychometric assessment responses.
    Similar to PsychometricAnswer but as standalone entity for compatibility.
    """
    __tablename__ = "assessments"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey('users.id'), nullable=False, index=True)
    
    # Psychometric scores (JSON for flexibility)
    scores = Column(JSON, default={})
    
    # Assessment metadata
    completed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="assessments")


# ==================== 11. Title Refinement ====================

class TitleRefinement(Base):
    """
    User's refined title preferences/ratings during onboarding.
    Captures additional preferences or refinements to recommendations.
    """
    __tablename__ = "title_refinements"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey('users.id'), nullable=False, index=True)
    title_id = Column(String(500), nullable=False)
    
    # Refinement type and value
    refinement_type = Column(String(50), nullable=False)  # e.g., 'liked', 'disliked', 'maybe'
    rating = Column(Float, nullable=True)  # Optional rating (0-10)
    notes = Column(Text, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="title_refinements")
    
    __table_args__ = (
        Index('idx_refinement_user_title', 'user_id', 'title_id'),
    )


# ==================== 12. Recommendations Log ====================

class RecommendationsLog(Base):
    """
    Logs of recommendations given to users.
    
    Core analytics table for tracking recommendation performance.
    Measures which recommendations led to positive vs negative feedback.
    """
    __tablename__ = "recommendations_log"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey('users.id'), nullable=False, index=True)
    title_id = Column(String, ForeignKey('titles.id'), nullable=False, index=True)
    
    # Recommendation details
    match_score = Column(Float, nullable=False)  # 0-100: how well does it match
    rank_position = Column(Integer, nullable=False)  # Position in recommendation list (1, 2, 3...)
    recommendation_reason = Column(String(200), nullable=True)  # e.g., "genre_match", "similar_cast"
    
    # Algorithm version tracking
    algorithm_version = Column(String(50), nullable=True)  # e.g., "v1.0", "v2.1-experiment"
    model_id = Column(String(100), nullable=True)  # e.g., collaborative_filtering_001
    
    # User interaction tracking
    was_shown = Column(Boolean, default=True)  # Was recommendation displayed to user
    was_clicked = Column(Boolean, default=False)  # Did user click on it
    had_feedback = Column(Boolean, default=False)  # Did user provide feedback
    
    # Session info
    session_id = Column(String(100), nullable=True)  # Group recommendations from one session
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    user = relationship("User", back_populates="recommendations_log")
    title = relationship("Title", back_populates="recommendations_log")
    feedback = relationship("TitleFeedback", back_populates="recommendation_log", uselist=False)
    
    __table_args__ = (
        Index('idx_recommendations_user', 'user_id'),
        Index('idx_recommendations_session', 'session_id'),
        Index('idx_recommendations_rank', 'rank_position'),
        Index('idx_recommendations_feedback', 'had_feedback'),
    )


# ==================== 13. Psychometric Questions Catalog ====================

class PsychometricQuestion(Base):
    """
    Catalog of psychometric questions for the assessment screen.
    Pre-populated on startup if empty.
    """
    __tablename__ = "psychometric_questions"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    question = Column(String(500), nullable=False)
    question_type = Column(String(50), nullable=False)  # likert, multiple-choice, slider
    options = Column(JSON, default=[])
    category = Column(String(100), nullable=True)
    min_value = Column(Integer, nullable=True)
    max_value = Column(Integer, nullable=True)
    min_label = Column(String(100), nullable=True)
    max_label = Column(String(100), nullable=True)
    order_index = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


# ==================== Compatibility Aliases ====================

# Movie is an alias for Title - supports legacy code that imports Movie
Movie = Title
