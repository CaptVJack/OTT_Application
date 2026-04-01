## SQLAlchemy ORM Models & Pydantic Schemas - Complete Implementation

### Overview

This document describes the enhanced 10-table database schema for the CinemaMatch movie recommendation engine. The schema was redesigned from 7 basic tables to 10 comprehensive, normalized tables supporting analytics, subscriptions, and detailed user profiling.

**Status:** ✅ Implementation Complete
- 10 SQLAlchemy ORM models defined
- 25+ Pydantic request/response schemas created
- Enum types for type safety
- Proper relationships and constraints
- Analytics-focused design
- Ready for production use

---

## Table Architecture

### 1. **Users Table**
**Purpose:** Core user identity and account information

**Columns:**
| Column | Type | Constraints | Purpose |
|--------|------|-----------|---------|
| id | String (UUID) | PK | Unique user identifier |
| email | String(255) | UNIQUE, NULL | User email address |
| phone | String(20) | NULL | Optional phone number |
| created_at | DateTime | NOT NULL | Account creation timestamp |
| updated_at | DateTime | NOT NULL | Last modification timestamp |
| last_active_at | DateTime | NULL | Last activity timestamp for analytics |
| is_active | Boolean | DEFAULT=True | Soft delete / account status |

**Relationships:**
- 1:1 → UserProfile (cascade delete)
- 1:N → UserSubscription (cascade delete)
- 1:N → OnboardingAnswer (cascade delete)
- 1:N → PsychometricAnswer (cascade delete)
- 1:N → TitleFeedback (cascade delete)
- 1:N → RecommendationsLog (cascade delete)

**Indexes:**
- idx_user_email
- idx_user_created_at
- idx_user_last_active

**Use Cases:**
- User authentication (email)
- Account status tracking
- Activity monitoring for churn prediction

---

### 2. **User Profiles Table**
**Purpose:** Extended user information (1:1 relationship with Users)

**Columns:**
| Column | Type | Constraints | Purpose |
|--------|------|-----------|---------|
| id | String (UUID) | PK | Profile identifier |
| user_id | String (FK) | UNIQUE, NOT NULL | Links to User |
| country | String(100) | NULL | User location |
| language | String(20) | DEFAULT='en' | Preferred language |
| age | Integer | NULL | Age for demographics |
| favorite_genres | JSON | DEFAULT=[] | List of favorite genres (ordered) |
| preferred_content_types | JSON | DEFAULT=['movie'] | Preferred content types (enum values) |
| personality_profile | JSON | DEFAULT={} | {dimension: score} from psychometric |
| genre_affinities | JSON | DEFAULT={} | {genre: affinity_score} |
| onboarding_completed_at | DateTime | NULL | When onboarding finished |
| psychometric_completed_at | DateTime | NULL | When assessment finished |
| created_at | DateTime | NOT NULL | Creation timestamp |
| updated_at | DateTime | NOT NULL | Last update timestamp |

**Relationships:**
- 1:1 ← User (back-reference)

**Indexes:**
- idx_profile_country

**Use Cases:**
- User demographics and segmentation
- Content type preferences
- Personality-based recommendations
- Completion tracking for funnel analysis

---

### 3. **User Subscriptions Table**
**Purpose:** Track user's streaming platform subscriptions

**Columns:**
| Column | Type | Constraints | Purpose |
|--------|------|-----------|---------|
| id | String (UUID) | PK | Subscription record ID |
| user_id | String (FK) | NOT NULL, Indexed | Links to User |
| platform_id | String (FK) | NOT NULL, Indexed | Links to Platform |
| subscribed_at | DateTime | NOT NULL | When subscription started |
| unsubscribed_at | DateTime | NULL | When user cancelled (if applicable) |
| is_active | Boolean | DEFAULT=True | Current subscription status |
| shared_with_count | Integer | DEFAULT=0 | Number of family members (if shared) |
| created_at | DateTime | NOT NULL | Record creation |
| updated_at | DateTime | NOT NULL | Last update |

**Constraints:**
- UNIQUE(user_id, platform_id) - prevents duplicate subscriptions

**Relationships:**
- N:1 ← User (back-reference)
- N:1 → Platform (back-reference)

**Indexes:**
- idx_subscription_active
- Composite: (user_id, platform_id)

**Use Cases:**
- Platform availability filtering for recommendations
- User retention analysis (subscription lifecycle)
- Recommendations limited to available platforms
- Family sharing analytics

---

### 4. **Onboarding Answers Table**
**Purpose:** Stores answers to onboarding preference questions

**Columns:**
| Column | Type | Constraints | Purpose |
|--------|------|-----------|---------|
| id | String (UUID) | PK | Answer record ID |
| user_id | String (FK) | NOT NULL, Indexed | Links to User |
| question_key | String(100) | NOT NULL | Question identifier (e.g., 'favorite_genres') |
| question_type | Enum | NOT NULL | Type (multiple_choice, checkbox, slider, text, likert) |
| answer_value | JSON | NOT NULL | The actual answer (type depends on question_type) |
| step_number | Integer | NULL | Which screen (1-5) |
| answer_sequence | Integer | NULL | Position within step |
| created_at | DateTime | NOT NULL | Answer timestamp |
| updated_at | DateTime | NOT NULL | Update timestamp |

**Relationships:**
- N:1 ← User (back-reference)

**Indexes:**
- idx_onboarding_user_question (user_id, question_key)

**Use Cases:**
- Audit trail: what the user selected in onboarding
- A/B testing different question wording
- Understanding user journey through onboarding
- Rebuilding user profile if needed

---

### 5. **Psychometric Answers Table**
**Purpose:** Tracks responses to personality/preference assessment

**Columns:**
| Column | Type | Constraints | Purpose |
|--------|------|-----------|---------|
| id | String (UUID) | PK | Answer record ID |
| user_id | String (FK) | NOT NULL, Indexed | Links to User |
| question_id | String(100) | NOT NULL | Question identifier |
| dimension | Enum | NULL | Personality dimension (openness, conscientiousness, etc.) |
| answer_value | Float | NOT NULL | Response (typically 1-7 scale) |
| session_id | String(100) | NULL | Assessment session ID (if multiple sittings) |
| sequence_number | Integer | NOT NULL | Order of this question in assessment |
| created_at | DateTime | NOT NULL | Answer timestamp |

**Relationships:**
- N:1 ← User (back-reference)

**Indexes:**
- idx_psychometric_user_session (user_id, session_id)

**Use Cases:**
- Computing personality profile scores
- Tracking assessment progression
- Supporting multi-session assessments
- Analytics on question difficulty/discrimination
- Validating assessment reliability

---

### 6. **Title Feedback Table**
**Purpose:** User feedback on specific movies/series

**Columns:**
| Column | Type | Constraints | Purpose |
|--------|------|-----------|---------|
| id | String (UUID) | PK | Feedback record ID |
| user_id | String (FK) | NOT NULL, Indexed | Links to User |
| title_id | String (FK) | NOT NULL, Indexed | Links to Title |
| feedback_type | Enum | NOT NULL | (interested, not_interested, already_watched, will_watch_later) |
| rating | Integer | NULL | Optional 1-10 rating |
| notes | Text | NULL | User notes/comments |
| recommendation_log_id | String (FK) | NULL | Links to recommendation that prompted this |
| created_at | DateTime | NOT NULL | Feedback timestamp |
| updated_at | DateTime | NOT NULL | Update timestamp |

**Relationships:**
- N:1 ← User (back-reference)
- N:1 → Title (back-reference)
- N:1 ← RecommendationsLog (back-reference, optional)

**Indexes:**
- idx_feedback_user_title (user_id, title_id)
- idx_feedback_type

**Use Cases:**
- Primary training data for recommendation algorithm
- Understanding recommendation effectiveness (was_shown → had_feedback)
- User rating history
- Content filtering based on "already watched"
- Analytics: conversion from recommendation to feedback

---

### 7. **Titles Table**
**Purpose:** Movie/Series metadata cache

**Columns:**
| Column | Type | Constraints | Purpose |
|--------|------|-----------|---------|
| id | String | PK | External ID (TMDB, IMDb, or custom) |
| title | String(500) | NOT NULL, Indexed | Movie/series title |
| description | Text | NULL | Full plot description |
| content_type | Enum | DEFAULT='movie' | Content type (movie, series, documentary, special) |
| release_date | DateTime | NULL | Original release date |
| runtime_minutes | Integer | NULL | Duration (for movies) |
| seasons | Integer | NULL | Number of seasons (for series) |
| episodes | Integer | NULL | Total episodes (for series) |
| imdb_rating | Float | NULL | IMDB rating (0-10) |
| pin_code | Enum | NULL | Content rating (G, PG, R, PG-13, NC-17, TV-Y, TV-14, TV-MA, etc.) |
| poster_url | String(500) | NULL | Poster image URL |
| backdrop_url | String(500) | NULL | Backdrop image URL |
| trailer_url | String(500) | NULL | Trailer video URL |
| imdb_id | String(50) | NULL, Indexed | IMDb ID for linking |
| tmdb_id | String(50) | NULL, Indexed | TMDB ID for linking |
| directors | JSON | DEFAULT=[] | Array of director names |
| writers | JSON | DEFAULT=[] | Array of writer names |
| cast | JSON | DEFAULT=[] | Array of actor names |
| tags | JSON | DEFAULT=[] | Genre tags, themes, keywords |
| metadata | JSON | DEFAULT={} | Flexible metadata for future use |
| first_seen_at | DateTime | NOT NULL | When title was added to database |
| updated_at | DateTime | NOT NULL | Last metadata update |

**Relationships:**
- M:N ← Platform (through TitlePlatformMap)
- 1:N → TitleFeedback (cascade delete)
- 1:N → RecommendationsLog (cascade delete)

**Indexes:**
- idx_title_name (title)
- idx_title_imdb
- idx_title_tmdb
- idx_title_type (for filtering by content type)

**Use Cases:**
- Content database for recommendations
- Display recommendations with full metadata
- Filter by content type, rating, genres
- Linking to external APIs (TMDB, IMDb)
- Analytics on popular titles

---

### 8. **Platforms Table**
**Purpose:** Streaming services (Netflix, Prime Video, etc.)

**Columns:**
| Column | Type | Constraints | Purpose |
|--------|------|-----------|---------|
| id | String (UUID) | PK | Platform identifier |
| name | String(100) | UNIQUE, NOT NULL | Platform name (Netflix, Prime Video, etc.) |
| logo_url | String(500) | NULL | Logo image URL |
| color_hex | String(7) | NULL | Brand color (e.g., #E50914 for Netflix) |
| is_active | Boolean | DEFAULT=True | Is platform currently available |
| priority_order | Integer | DEFAULT=100 | Display priority (higher = first) |
| created_at | DateTime | NOT NULL | Record creation |
| updated_at | DateTime | NOT NULL | Last update |

**Relationships:**
- 1:N → UserSubscription (cascade delete)
- M:N ← Title (through TitlePlatformMap)

**Indexes:**
- idx_platform_active

**Use Cases:**
- Filter available streaming services
- Display platform logos in UI
- Manage which platforms to consider in recommendations
- User subscription management

---

### 9. **Title Platform Map Table**
**Purpose:** Many-to-many relationship between Titles and Platforms

**Columns:**
| Column | Type | Constraints | Purpose |
|--------|------|-----------|---------|
| id | String (UUID) | PK | Map record ID |
| title_id | String (FK) | NOT NULL, Indexed | Links to Title |
| platform_id | String (FK) | NOT NULL, Indexed | Links to Platform |
| available_from | DateTime | NULL | When title became available |
| available_until | DateTime | NULL | When title will be removed (time-limited) |
| is_available | Boolean | DEFAULT=True | Current availability status |
| platform_url | String(500) | NULL | Direct URL to title on platform |
| created_at | DateTime | NOT NULL | Record creation |
| updated_at | DateTime | NOT NULL | Last update |

**Constraints:**
- UNIQUE(title_id, platform_id) - one entry per title-platform pair

**Indexes:**
- idx_title_id
- idx_platform_id

**Use Cases:**
- Determine which platforms have a specific title
- Filter recommendations to available platforms only
- Track title availability over time
- Notify users when titles leave platforms
- Direct linking to streaming services

---

### 10. **Recommendations Log Table**
**Purpose:** Analytics table tracking all recommendations given

**Columns:**
| Column | Type | Constraints | Purpose |
|--------|------|-----------|---------|
| id | String (UUID) | PK | Recommendation log ID |
| user_id | String (FK) | NOT NULL, Indexed | User who received recommendation |
| title_id | String (FK) | NOT NULL, Indexed | Recommended title |
| match_score | Float | NOT NULL | How well it matches (0-100) |
| rank_position | Integer | NOT NULL | Position in recommendation list (1, 2, 3...) |
| recommendation_reason | String(200) | NULL | Why recommended (e.g., "genre_match", "similar_cast") |
| algorithm_version | String(50) | NULL | Which algorithm generated this (v1.0, v2.1, etc.) |
| model_id | String(100) | NULL | Which model instance (for A/B testing) |
| was_shown | Boolean | DEFAULT=True | Was recommendation displayed to user |
| was_clicked | Boolean | DEFAULT=False | Did user click on it |
| had_feedback | Boolean | DEFAULT=False | Did user provide feedback (linked in TitleFeedback) |
| session_id | String(100) | NULL | Recommendation session ID (group related recommendations) |
| created_at | DateTime | NOT NULL | When recommendation was generated |
| updated_at | DateTime | NOT NULL | Last status update |

**Relationships:**
- N:1 ← User (back-reference)
- N:1 → Title (back-reference)
- 1:1 ← TitleFeedback (optional back-reference)

**Indexes:**
- idx_recommendations_user
- idx_recommendations_session
- idx_recommendations_rank
- idx_recommendations_feedback

**Use Cases:**
- Core analytics table for recommendation effectiveness
- Calculate click-through rate: clicked / shown
- Calculate feedback rate: had_feedback / shown
- A/B test different algorithms (algorithm_version, model_id)
- Understand which positions convert best (rank_position)
- Track recommendation delivery (was_shown flag)
- Session-based recommendation analysis

---

## Enum Types

### ContentTypeEnum
```python
MOVIE = "movie"
SERIES = "series"
DOCUMENTARY = "documentary"
SPECIAL = "special"
```

### FeedbackTypeEnum
```python
INTERESTED = "interested"
NOT_INTERESTED = "not_interested"
ALREADY_WATCHED = "already_watched"
WILL_WATCH_LATER = "will_watch_later"
```

### PinCodeEnum (Content Ratings)
```python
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
```

### OnboardingQuestionTypeEnum
```python
MULTIPLE_CHOICE = "multiple_choice"
CHECKBOX = "checkbox"
SLIDER = "slider"
TEXT = "text"
LIKERT = "likert"
```

### PsychometricDimensionEnum
```python
OPENNESS = "openness"
CONSCIENTIOUSNESS = "conscientiousness"
EXTRAVERSION = "extraversion"
AGREEABLENESS = "agreeableness"
NEUROTICISM = "neuroticism"
```

---

## Data Relationships Diagram

```
Users (1)
├── (1:1) → UserProfile
├── (1:N) → UserSubscription → (N:1) → Platform
├── (1:N) → OnboardingAnswer
├── (1:N) → PsychometricAnswer
├── (1:N) → TitleFeedback → (N:1) → Title
└── (1:N) → RecommendationsLog
    ├── (N:1) → Title
    │   └── (M:N via TitlePlatformMap) → Platform
    └── (1:1, optional) ← TitleFeedback
```

---

## Pydantic Schemas

### Schema Naming Convention

For each model, three main Pydantic schemas are provided:

```
<Model>Create   - Request body for POST (creation)
<Model>Update   - Request body for PUT/PATCH (updates)
<Model>Response - Response for GET (read-only fields included)
<Model>Detail   - Response with nested relationships
```

### Example: User Schemas

```python
class UserCreate(BaseModel):
    """POST request to create user"""
    email: Optional[str]
    phone: Optional[str]
    
class UserUpdate(BaseModel):
    """PATCH request to update user"""
    email: Optional[str]
    phone: Optional[str]
    is_active: Optional[bool]
    
class UserResponse(BaseModel):
    """GET response with read-only fields"""
    id: str
    email: Optional[str]
    created_at: datetime
    updated_at: datetime
    
class UserDetail(UserResponse):
    """GET response with nested relationships"""
    profile: Optional[UserProfileResponse]
    subscriptions: List[UserSubscriptionResponse]
```

### Complete Schema List

1. **User Models**
   - UserCreate, UserUpdate, UserResponse, UserDetail

2. **User Profile Models**
   - UserProfileCreate, UserProfileUpdate, UserProfileResponse

3. **User Subscription Models**
   - UserSubscriptionCreate, UserSubscriptionUpdate, UserSubscriptionResponse

4. **Onboarding Answer Models**
   - OnboardingAnswerCreate, OnboardingAnswerResponse

5. **Psychometric Answer Models**
   - PsychometricAnswerCreate, PsychometricAnswerResponse

6. **Title Feedback Models**
   - TitleFeedbackCreate, TitleFeedbackUpdate, TitleFeedbackResponse

7. **Title Models**
   - TitleCreate, TitleUpdate, TitleResponse, TitleDetail

8. **Platform Models**
   - PlatformCreate, PlatformUpdate, PlatformResponse

9. **Title Platform Map Models**
   - TitlePlatformMapCreate, TitlePlatformMapUpdate, TitlePlatformMapResponse

10. **Recommendations Log Models**
    - RecommendationLogCreate, RecommendationLogResponse, RecommendationLogDetail

11. **Analytics Models**
    - RecommendationAnalytics, UserAnalytics

12. **Generic Models**
    - BaseResponse, ErrorResponse, PaginatedResponse

---

## Analytics Capabilities

The schema supports comprehensive analytics through:

1. **Recommendation Effectiveness**
   - Track recommendations shown (was_shown)
   - Track click-through (was_clicked)
   - Track feedback conversion (had_feedback)
   - Calculate CTR = clicked / shown
   - Calculate feedback rate = had_feedback / shown

2. **User Behavior**
   - Last active timestamp (last_active_at)
   - Preference evolution (track onboarding and psychometric completion times)
   - Content consumption (title_feedback records)
   - Session tracking (session_id in recommendations_log)

3. **Algorithm Performance**
   - Algorithm version tracking (algorithm_version)
   - Model variant testing (model_id for A/B testing)
   - Match score distribution (match_score analysis)
   - Rank position effectiveness (rank_position analysis)

4. **Content Analytics**
   - Popular titles (feedback count per title)
   - Platform-specific analytics (availability filtering)
   - Genre affinities (genre_affinities in UserProfile)
   - Content type preferences (preferred_content_types)

5. **Business Metrics**
   - User retention (subscription lifecycle tracking)
   - Churn prediction (last_active_at monitoring)
   - Recommendation engagement (was_shown metrics)
   - Conversion funnel (onboarding completion tracking)

---

## Migration Considerations

### From Old Schema to New Schema

If migrating from the previous 7-table schema:

1. **User** table - mostly preserved, added email, phone, last_active_at
2. **UserProfile** - new table, extract from existing User.preferences_data
3. **UserSubscription** - new table, may need to infer from existing data
4. **OnboardingAnswer** - new table, extract from User.preferences_data
5. **PsychometricAnswer** - new table for Assessment details
6. **TitleFeedback** - replaces TitleRefinement with richer structure
7. **Title** - replaces Movie table with extended metadata
8. **Platform** - new table, create from unique OTT services
9. **TitlePlatformMap** - new mapping table
10. **RecommendationsLog** - replaces RecommendationRecord with analytics

### Using Alembic for Migrations (Recommended)

```bash
alembic revision --autogenerate -m "Migrate to 10-table schema"
alembic upgrade head
```

---

## File Locations

- **Models:** `/backend/app/models/models.py`
- **Schemas:** `/backend/app/schemas/schemas.py`
- **Database Config:** `/backend/app/db/config.py`

---

## Next Steps

1. ✅ SQLAlchemy models defined
2. ✅ Pydantic schemas created
3. ⏳ Update route handlers to use new schemas
4. ⏳ Create database initialization scripts
5. ⏳ Implement database migrations (if migrating from old schema)
6. ⏳ Add API endpoints for CRUD operations
7. ⏳ Implement analytics queries
8. ⏳ Add data validation hooks

---

**Version:** 1.0.0  
**Last Updated:** March 2026  
**Status:** Schema Implementation Complete - Ready for API Integration
