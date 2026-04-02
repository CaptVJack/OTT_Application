"""
Pydantic Models for Request/Response Validation and Serialization

This module contains all Pydantic schemas that correspond to SQLAlchemy models.
Used for API request validation and response serialization.

Patterns:
- *Create: Request body for POST endpoints
- *Update: Request body for PUT/PATCH endpoints  
- *Response: Response model for GET endpoints
- *Detail: Response model with nested relationships
"""

from datetime import datetime
from typing import Optional, List, Dict, Any, Union
from pydantic import BaseModel, Field, ConfigDict
from enum import Enum


# ==================== Enums (Pydantic) ====================

class ContentType(str, Enum):
    """Content types"""
    MOVIE = "movie"
    SERIES = "series"
    DOCUMENTARY = "documentary"
    SPECIAL = "special"


class FeedbackType(str, Enum):
    """User feedback types on content"""
    INTERESTED = "interested"
    NOT_INTERESTED = "not_interested"
    ALREADY_WATCHED = "already_watched"
    WILL_WATCH_LATER = "will_watch_later"


class PinCode(str, Enum):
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


class OnboardingQuestionType(str, Enum):
    """Types of onboarding questions"""
    MULTIPLE_CHOICE = "multiple_choice"
    CHECKBOX = "checkbox"
    SLIDER = "slider"
    TEXT = "text"
    LIKERT = "likert"


class PsychometricDimension(str, Enum):
    """Personality dimensions measured in psychometric test"""
    OPENNESS = "openness"
    CONSCIENTIOUSNESS = "conscientiousness"
    EXTRAVERSION = "extraversion"
    AGREEABLENESS = "agreeableness"
    NEUROTICISM = "neuroticism"


# ==================== User Schemas ====================

class UserBase(BaseModel):
    """Base user schema with common fields"""
    email: Optional[str] = None
    phone: Optional[str] = None
    is_active: bool = True


class UserCreate(UserBase):
    """Schema for creating a new user"""
    pass


class UserUpdate(UserBase):
    """Schema for updating user information"""
    email: Optional[str] = None
    phone: Optional[str] = None
    is_active: Optional[bool] = None


class UserResponse(UserBase):
    """Schema for user response (read-only)"""
    id: str
    created_at: datetime
    updated_at: datetime
    last_active_at: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)


class UserDetail(UserResponse):
    """Detailed user response with relationships"""
    profile: Optional['UserProfileResponse'] = None
    subscriptions: List['UserSubscriptionResponse'] = []
    
    model_config = ConfigDict(from_attributes=True)


# ==================== Auth Schemas ====================

class AuthRegisterRequest(BaseModel):
    email: str
    password: str = Field(min_length=8, max_length=128)
    display_name: Optional[str] = Field(default=None, max_length=120)


class AuthLoginRequest(BaseModel):
    email: str
    password: str = Field(min_length=8, max_length=128)


class AuthUserSummary(BaseModel):
    recommendations_given: int
    feedback_taken: int
    title_refinements: int
    assessments_submitted: int


class AuthSessionResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    email: str
    display_name: Optional[str] = None
    profile_completed: bool = False
    summary: Optional[AuthUserSummary] = None


# ==================== User Profile Schemas ====================

class UserProfileBase(BaseModel):
    """Base user profile schema"""
    country: Optional[str] = None
    language: str = "en"
    age: Optional[int] = None
    favorite_genres: List[str] = []
    preferred_content_types: List[str] = [ContentType.MOVIE.value]


class UserProfileCreate(UserProfileBase):
    """Schema for creating user profile"""
    user_id: str


class UserProfileUpdate(BaseModel):
    """Schema for updating user profile"""
    country: Optional[str] = None
    language: Optional[str] = None
    age: Optional[int] = None
    favorite_genres: Optional[List[str]] = None
    preferred_content_types: Optional[List[str]] = None
    personality_profile: Optional[Dict[str, Any]] = None
    genre_affinities: Optional[Dict[str, float]] = None


class UserProfileResponse(UserProfileBase):
    """Schema for user profile response"""
    id: str
    user_id: str
    personality_profile: Dict[str, Any] = {}
    genre_affinities: Dict[str, float] = {}
    onboarding_completed_at: Optional[datetime] = None
    psychometric_completed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


# ==================== User Subscription Schemas ====================

class UserSubscriptionBase(BaseModel):
    """Base user subscription schema"""
    platform_id: str
    is_active: bool = True
    shared_with_count: int = 0


class UserSubscriptionCreate(UserSubscriptionBase):
    """Schema for creating user subscription"""
    user_id: str


class UserSubscriptionUpdate(BaseModel):
    """Schema for updating user subscription"""
    is_active: Optional[bool] = None
    shared_with_count: Optional[int] = None


class UserSubscriptionResponse(UserSubscriptionBase):
    """Schema for user subscription response"""
    id: str
    user_id: str
    subscribed_at: datetime
    unsubscribed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


# ==================== Onboarding Answer Schemas ====================

class OnboardingAnswerBase(BaseModel):
    """Base onboarding answer schema"""
    question_key: str
    question_type: OnboardingQuestionType
    answer_value: Dict[str, Any]
    step_number: Optional[int] = None
    answer_sequence: Optional[int] = None


class OnboardingAnswerCreate(OnboardingAnswerBase):
    """Schema for creating onboarding answer"""
    user_id: str


class OnboardingAnswerResponse(OnboardingAnswerBase):
    """Schema for onboarding answer response"""
    id: str
    user_id: str
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


# ==================== Psychometric Answer Schemas ====================

class PsychometricAnswerBase(BaseModel):
    """Base psychometric answer schema"""
    question_id: str
    dimension: Optional[PsychometricDimension] = None
    answer_value: float
    session_id: Optional[str] = None
    sequence_number: int


class PsychometricAnswerCreate(PsychometricAnswerBase):
    """Schema for creating psychometric answer"""
    user_id: str


class PsychometricAnswerResponse(PsychometricAnswerBase):
    """Schema for psychometric answer response"""
    id: str
    user_id: str
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


# ==================== Title Feedback Schemas ====================

class TitleFeedbackBase(BaseModel):
    """Base title feedback schema"""
    feedback_type: FeedbackType
    rating: Optional[int] = Field(None, ge=1, le=10)
    notes: Optional[str] = None


class TitleFeedbackCreate(TitleFeedbackBase):
    """Schema for creating title feedback"""
    user_id: str
    title_id: str
    recommendation_log_id: Optional[str] = None


class TitleFeedbackUpdate(BaseModel):
    """Schema for updating title feedback"""
    feedback_type: Optional[FeedbackType] = None
    rating: Optional[int] = Field(None, ge=1, le=10)
    notes: Optional[str] = None


class TitleFeedbackResponse(TitleFeedbackBase):
    """Schema for title feedback response"""
    id: str
    user_id: str
    title_id: str
    recommendation_log_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


# ==================== Title Schemas ====================

class TitleBase(BaseModel):
    """Base title schema"""
    title: str
    description: Optional[str] = None
    content_type: ContentType = ContentType.MOVIE
    release_date: Optional[datetime] = None
    runtime_minutes: Optional[int] = None
    seasons: Optional[int] = None
    episodes: Optional[int] = None
    imdb_rating: Optional[float] = Field(None, ge=0, le=10)
    pin_code: Optional[PinCode] = None
    imdb_id: Optional[str] = None
    tmdb_id: Optional[str] = None


class TitleCreate(TitleBase):
    """Schema for creating a title"""
    id: str
    poster_url: Optional[str] = None
    backdrop_url: Optional[str] = None
    trailer_url: Optional[str] = None
    directors: List[str] = []
    writers: List[str] = []
    cast: List[str] = []
    tags: List[str] = []


class TitleUpdate(BaseModel):
    """Schema for updating a title"""
    description: Optional[str] = None
    release_date: Optional[datetime] = None
    runtime_minutes: Optional[int] = None
    imdb_rating: Optional[float] = Field(None, ge=0, le=10)
    pin_code: Optional[PinCode] = None
    poster_url: Optional[str] = None
    backdrop_url: Optional[str] = None
    directors: Optional[List[str]] = None
    writers: Optional[List[str]] = None
    cast: Optional[List[str]] = None
    tags: Optional[List[str]] = None


class TitleResponse(TitleBase):
    """Schema for title response"""
    id: str
    poster_url: Optional[str] = None
    backdrop_url: Optional[str] = None
    trailer_url: Optional[str] = None
    directors: List[str] = []
    writers: List[str] = []
    cast: List[str] = []
    tags: List[str] = []
    first_seen_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class TitleDetail(TitleResponse):
    """Detailed title response with relationships"""
    feedbacks: List[TitleFeedbackResponse] = []
    platforms: List['PlatformResponse'] = []
    
    model_config = ConfigDict(from_attributes=True)


# ==================== Platform Schemas ====================

class PlatformBase(BaseModel):
    """Base platform schema"""
    name: str
    is_active: bool = True
    priority_order: int = 100


class PlatformCreate(PlatformBase):
    """Schema for creating a platform"""
    logo_url: Optional[str] = None
    color_hex: Optional[str] = None


class PlatformUpdate(BaseModel):
    """Schema for updating a platform"""
    name: Optional[str] = None
    logo_url: Optional[str] = None
    color_hex: Optional[str] = None
    is_active: Optional[bool] = None
    priority_order: Optional[int] = None


class PlatformResponse(PlatformBase):
    """Schema for platform response"""
    id: str
    logo_url: Optional[str] = None
    color_hex: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


# ==================== Title Platform Map Schemas ====================

class TitlePlatformMapBase(BaseModel):
    """Base title-platform mapping schema"""
    title_id: str
    platform_id: str
    is_available: bool = True


class TitlePlatformMapCreate(TitlePlatformMapBase):
    """Schema for creating title-platform mapping"""
    available_from: Optional[datetime] = None
    available_until: Optional[datetime] = None
    platform_url: Optional[str] = None


class TitlePlatformMapUpdate(BaseModel):
    """Schema for updating title-platform mapping"""
    is_available: Optional[bool] = None
    available_from: Optional[datetime] = None
    available_until: Optional[datetime] = None
    platform_url: Optional[str] = None


class TitlePlatformMapResponse(TitlePlatformMapBase):
    """Schema for title-platform mapping response"""
    id: str
    available_from: Optional[datetime] = None
    available_until: Optional[datetime] = None
    platform_url: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


# ==================== Recommendations Log Schemas ====================

class RecommendationLogBase(BaseModel):
    """Base recommendation log schema"""
    user_id: str
    title_id: str
    match_score: float = Field(..., ge=0, le=100)
    rank_position: int
    recommendation_reason: Optional[str] = None


class RecommendationLogCreate(RecommendationLogBase):
    """Schema for creating recommendation log"""
    algorithm_version: Optional[str] = None
    model_id: Optional[str] = None
    session_id: Optional[str] = None


class RecommendationLogResponse(RecommendationLogBase):
    """Schema for recommendation log response"""
    id: str
    algorithm_version: Optional[str] = None
    model_id: Optional[str] = None
    was_shown: bool = True
    was_clicked: bool = False
    had_feedback: bool = False
    session_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class RecommendationLogDetail(RecommendationLogResponse):
    """Detailed recommendation log with relationships"""
    title: Optional[TitleResponse] = None
    feedback: Optional[TitleFeedbackResponse] = None
    
    model_config = ConfigDict(from_attributes=True)


# ==================== Analytics Schemas ====================

class RecommendationAnalytics(BaseModel):
    """Analytics summary for recommendations"""
    total_recommendations: int
    shown_count: int
    clicked_count: int
    feedback_count: int
    average_match_score: float
    click_through_rate: float
    feedback_rate: float
    
    model_config = ConfigDict(from_attributes=True)


class UserAnalytics(BaseModel):
    """Analytics summary for a user"""
    user_id: str
    total_feedbacks: int
    interested_count: int
    not_interested_count: int
    watched_count: int
    will_watch_later_count: int
    favorite_genres: List[str]
    most_active_day: Optional[str] = None
    
    model_config = ConfigDict(from_attributes=True)


# ==================== Assessment Schemas ====================

class GenreAffinitySchema(BaseModel):
    """Genre affinity score derived from assessment"""
    genre: str
    score: float  # 0-100


class PsychometricQuestionSchema(BaseModel):
    """Schema for a single psychometric question"""
    id: str
    question: str
    type: str  # likert, multiple-choice, slider
    options: Optional[List[str]] = None
    min_label: Optional[str] = None
    max_label: Optional[str] = None
    min_value: Optional[int] = None
    max_value: Optional[int] = None
    category: Optional[str] = None


class AssessmentResponseSchema(BaseModel):
    """A single answer in a submitted assessment"""
    question_id: str
    value: Union[int, float, str]


class AssessmentSubmitSchema(BaseModel):
    """Request body for submitting psychometric assessment"""
    user_id: str
    responses: List[AssessmentResponseSchema]


class AssessmentResultSchema(BaseModel):
    """Result returned after assessment submission"""
    id: str
    user_id: str
    completed_at: Optional[datetime] = None
    discovered_genres: List[GenreAffinitySchema] = []


# ==================== Feedback Schemas ====================

class RecommendationFeedbackRequest(BaseModel):
    """Request body for recording recommendation feedback"""
    user_id: str
    title_id: str
    feedback_type: str  # interested | not-for-me | watched-already
    recommendation_id: Optional[str] = None  # recommendation log ID if available
    notes: Optional[str] = None


class RecommendationFeedbackResponse(BaseModel):
    """Response after recording feedback"""
    user_id: str
    title_id: str
    feedback_type: str
    message: str
    recorded_at: datetime


# ==================== Recommendation Schemas ====================

class RecommendationExplanationSchema(BaseModel):
    """Explanation for why a title was recommended"""
    explanation_type: str  # genre-match, mood-fit, rating-match, etc.
    text: str
    confidence: float = 0.8


class RecommendationSchema(BaseModel):
    """Single recommendation with score and explanation"""
    id: str
    title_id: str
    title: str
    match_score: int  # 0-100
    rank: int
    explanation: str
    description: Optional[str] = None
    year: Optional[int] = None
    runtime: Optional[int] = None
    poster_url: Optional[str] = None
    backdrop_url: Optional[str] = None
    genres: Optional[List[str]] = None
    rating: Optional[float] = None
    content_rating: Optional[str] = None
    directors: Optional[List[str]] = None
    cast: Optional[List[str]] = None
    language: Optional[str] = None
    platforms: Optional[List[str]] = None
    components: Optional[Dict[str, float]] = None


class RecommendationsRequest(BaseModel):
    """Request to generate recommendations"""
    user_id: str
    limit: int = 8
    exclude_previously_shown: bool = True

    @property
    def effective_limit(self) -> int:
        return max(5, self.limit)


class RecommendationsResponse(BaseModel):
    """Response with list of recommendations"""
    user_id: str
    generated_at: datetime
    recommendations: List[RecommendationSchema]
    total_count: int


class ApiResponseSchema(BaseModel):
    """Standard API response wrapper"""
    success: bool = True
    data: Optional[Dict[str, Any]] = None
    message: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


# ==================== Generic Response Schemas ====================

class BaseResponse(BaseModel):
    """Generic response wrapper"""
    success: bool
    message: str
    data: Optional[Dict[str, Any]] = None


class ErrorResponse(BaseModel):
    """Error response schema"""
    success: bool = False
    message: str
    error_code: Optional[str] = None
    details: Optional[Dict[str, Any]] = None


class PaginatedResponse(BaseModel):
    """Paginated response wrapper"""
    success: bool = True
    data: List[Dict[str, Any]]
    total: int
    page: int
    page_size: int
    total_pages: int


# ==================== Update Model Configs ====================

# Fix forward references
UserDetail.model_rebuild()
TitleDetail.model_rebuild()
RecommendationLogDetail.model_rebuild()

