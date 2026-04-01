"""
SQLAlchemy ORM Models for Data Ingestion Pipeline

Normalized tables for titles, platforms, and metadata.
Architecture supports both CSV and API-based data sources.
"""

from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Float, DateTime, Boolean, JSON, Text,
    ForeignKey, Table, Index, UniqueConstraint, ARRAY
)
from sqlalchemy.orm import relationship
from app.db.config import Base
import uuid


# ==================== Association Tables ====================

title_platform_association = Table(
    'title_platform_association',
    Base.metadata,
    Column('title_id', String, ForeignKey('titles_normalized.id'), primary_key=True),
    Column('platform_id', String, ForeignKey('platforms.id'), primary_key=True),
    Column('created_at', DateTime, default=datetime.utcnow),
    Index('idx_title_platform', 'title_id', 'platform_id'),
)

title_mood_tag_association = Table(
    'title_mood_tag_association',
    Base.metadata,
    Column('title_id', String, ForeignKey('titles_normalized.id'), primary_key=True),
    Column('mood_tag_id', String, ForeignKey('mood_tags.id'), primary_key=True),
    Column('confidence_score', Float, default=1.0),  # 0-1 score
    Index('idx_title_mood', 'title_id'),
)

title_complexity_tag_association = Table(
    'title_complexity_tag_association',
    Base.metadata,
    Column('title_id', String, ForeignKey('titles_normalized.id'), primary_key=True),
    Column('complexity_tag_id', String, ForeignKey('complexity_tags.id'), primary_key=True),
    Column('confidence_score', Float, default=1.0),
    Index('idx_title_complexity', 'title_id'),
)


# ==================== Platforms Table ====================

class Platform(Base):
    """
    OTT Platform metadata.
    
    Stores normalized platform information.
    Platforms: Netflix, Amazon Prime, Disney+, Hulu, HBO Max, etc.
    """
    __tablename__ = "platforms"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), unique=True, nullable=False, index=True)  # Netflix, Amazon Prime, etc.
    code = Column(String(50), unique=True, nullable=False)  # netflix, prime, disney+, etc.
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True, index=True)
    logo_url = Column(String(500), nullable=True)
    region = Column(String(50), default="global")  # global, US, EU, etc.
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    last_verified_at = Column(DateTime, nullable=True)
    
    # Relationships
    titles = relationship(
        "TitleNormalized",
        secondary=title_platform_association,
        back_populates="platforms"
    )
    
    __table_args__ = (
        Index('idx_platform_code', 'code'),
        Index('idx_platform_region', 'region'),
    )


# ==================== Titles (Normalized) Table ====================

class TitleNormalized(Base):
    """
    Normalized titles table.
    
    Stores core movie/series metadata with deduplication support.
    Single source of truth for all title information.
    """
    __tablename__ = "titles_normalized"
    
    # Primary identifiers
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    title = Column(String(500), nullable=False, index=True)
    
    # External IDs for deduplication and API integration
    tmdb_id = Column(String(50), unique=True, nullable=True, index=True)  # TMDB ID
    imdb_id = Column(String(50), unique=True, nullable=True, index=True)  # IMDb ID
    watchmode_id = Column(String(50), unique=True, nullable=True, index=True)  # Watchmode ID
    external_ids = Column(JSON, default={})  # Additional IDs: {source: id}
    
    # Content metadata
    content_type = Column(String(50), nullable=False, index=True)  # movie, series, documentary, special
    description = Column(Text, nullable=True)
    poster_url = Column(String(500), nullable=True)
    backdrop_url = Column(String(500), nullable=True)
    release_date = Column(String(10), nullable=True, index=True)  # YYYY-MM-DD
    release_year = Column(Integer, nullable=True, index=True)
    runtime_minutes = Column(Integer, nullable=True)  # For movies
    total_episodes = Column(Integer, nullable=True)  # For series
    seasons_count = Column(Integer, nullable=True)  # For series
    
    # Ratings and scoring
    imdb_rating = Column(Float, nullable=True)  # 0-10
    tmdb_rating = Column(Float, nullable=True)  # 0-10
    user_rating = Column(Float, default=0.0)  # Calculated from feedback
    review_count = Column(Integer, default=0)
    
    # Classification
    pin_code = Column(String(20), nullable=True)  # G, PG, PG-13, R, TV-MA, etc.
    origin_country = Column(String(100), nullable=True)
    original_language = Column(String(10), nullable=True)  # ISO 639-1 code
    
    # Structured content data
    genres = Column(JSON, default=[])  # ["Drama", "Thriller"]
    languages = Column(JSON, default=["en"])  # ["en", "es", "fr"]
    directors = Column(JSON, default=[])  # ["Director Name 1", "Director Name 2"]
    cast = Column(JSON, default=[])  # ["Actor 1", "Actor 2", ...]
    production_companies = Column(JSON, default=[])
    
    # Content warnings and family-safe flags
    is_family_safe = Column(Boolean, default=True, index=True)
    content_warnings = Column(JSON, default=[])  # ["violence", "language", "sexual_content"]
    
    # Data quality flags
    is_verified = Column(Boolean, default=False, index=True)
    is_duplicate = Column(Boolean, default=False, index=True)
    duplicate_of_id = Column(String, ForeignKey('titles_normalized.id'), nullable=True)
    data_source = Column(String(50), default="csv")  # csv, tmdb, watchmode, manual
    
    # Auditing
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    last_verified_at = Column(DateTime, nullable=True)
    
    # Relationships
    platforms = relationship(
        "Platform",
        secondary=title_platform_association,
        back_populates="titles"
    )
    mood_tags = relationship(
        "MoodTag",
        secondary=title_mood_tag_association,
        back_populates="titles"
    )
    complexity_tags = relationship(
        "ComplexityTag",
        secondary=title_complexity_tag_association,
        back_populates="titles"
    )
    
    __table_args__ = (
        Index('idx_title_release_year', 'release_year'),
        Index('idx_title_content_type', 'content_type'),
        Index('idx_title_pin_code', 'pin_code'),
        Index('idx_title_family_safe', 'is_family_safe'),
        Index('idx_title_created_at', 'created_at'),
    )


# ==================== Mood Tags Table ====================

class MoodTag(Base):
    """
    Mood-based tags for content.
    
    Categorical tags that describe the emotional/mood experience:
    - Energetic, Relaxing, Intense, Thoughtful, Romantic, etc.
    """
    __tablename__ = "mood_tags"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(100), unique=True, nullable=False, index=True)
    slug = Column(String(100), unique=True, nullable=False)  # lowercase, hyphenated
    description = Column(Text, nullable=True)
    category = Column(String(50), nullable=False)  # emotional, energy, social, etc.
    emoji = Column(String(10), nullable=True)  # 😊, 🎬, etc.
    color_code = Column(String(7), nullable=True)  # #FF5733, etc.
    
    is_active = Column(Boolean, default=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    titles = relationship(
        "TitleNormalized",
        secondary=title_mood_tag_association,
        back_populates="mood_tags"
    )
    
    __table_args__ = (
        Index('idx_mood_category', 'category'),
        Index('idx_mood_slug', 'slug'),
    )


# ==================== Complexity Tags Table ====================

class ComplexityTag(Base):
    """
    Complexity-based tags for content.
    
    Tags describing content complexity, binge-ability, and engagement:
    - Light-hearted, Mind-bending, Epic, Limited-series, etc.
    """
    __tablename__ = "complexity_tags"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(100), unique=True, nullable=False, index=True)
    slug = Column(String(100), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    category = Column(String(50), nullable=False)  # narrative, pacing, structure, etc.
    
    # Tag characteristics
    is_bingeable = Column(Boolean, default=False)  # Can watch multiple episodes back-to-back
    requires_attention = Column(Boolean, default=False)  # Needs focus, not background viewing
    is_episodic = Column(Boolean, default=False)  # Standalone episodes vs. serialized
    episode_commitment = Column(String(50), nullable=True)  # low, medium, high
    
    is_active = Column(Boolean, default=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    titles = relationship(
        "TitleNormalized",
        secondary=title_complexity_tag_association,
        back_populates="complexity_tags"
    )
    
    __table_args__ = (
        Index('idx_complexity_category', 'category'),
        Index('idx_complexity_slug', 'slug'),
    )


# ==================== Data Source Metadata ====================

class DataSourceLog(Base):
    """
    Audit log for data ingestion processes.
    
    Tracks which data came from which source, when it was imported,
    and data quality metrics.
    """
    __tablename__ = "data_source_logs"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    source_type = Column(String(50), nullable=False)  # csv, tmdb, watchmode
    source_file = Column(String(500), nullable=True)  # File path or API endpoint
    
    # Import statistics
    total_records = Column(Integer, default=0)
    successful_imports = Column(Integer, default=0)
    failed_imports = Column(Integer, default=0)
    duplicate_matches = Column(Integer, default=0)
    
    # Execution stats
    started_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    completed_at = Column(DateTime, nullable=True)
    duration_seconds = Column(Float, nullable=True)
    
    # Error tracking
    error_messages = Column(JSON, default=[])  # [{"row": 5, "error": "..."}]
    warnings = Column(JSON, default=[])
    
    # Data quality
    data_quality_score = Column(Float, nullable=True)  # 0-100
    validation_errors = Column(Integer, default=0)
    
    is_complete = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    
    __table_args__ = (
        Index('idx_source_type', 'source_type'),
        Index('idx_created_at', 'created_at'),
    )
