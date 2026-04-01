"""
Data Mapping Utilities for Data Ingestion Pipeline

Handles transformation of raw data (from CSV or APIs) into normalized schema.
Supports multiple data sources with consistent normalization.
"""

from typing import Dict, List, Optional, Any
from datetime import datetime
import json
import re
from dataclasses import dataclass, field


# ==================== Data Transfer Objects ====================

@dataclass
class RawTitleData:
    """Raw title data from source (CSV, API, etc.)"""
    title: str
    content_type: str  # movie, series, doc
    
    # Optional fields
    description: Optional[str] = None
    release_date: Optional[str] = None
    release_year: Optional[int] = None
    runtime_minutes: Optional[int] = None
    imdb_id: Optional[str] = None
    tmdb_id: Optional[str] = None
    watchmode_id: Optional[str] = None
    
    # Ratings
    imdb_rating: Optional[float] = None
    tmdb_rating: Optional[float] = None
    
    # Classification
    genres: List[str] = field(default_factory=list)
    languages: List[str] = field(default_factory=list)
    directors: List[str] = field(default_factory=list)
    cast: List[str] = field(default_factory=list)
    pin_code: Optional[str] = None
    origin_country: Optional[str] = None
    original_language: Optional[str] = None
    
    # Platforms
    platforms: List[str] = field(default_factory=list)  # ["Netflix", "Prime"]
    
    # URLs
    poster_url: Optional[str] = None
    backdrop_url: Optional[str] = None
    
    # Metadata
    data_source: str = "unknown"
    external_ids: Dict[str, str] = field(default_factory=dict)


@dataclass
class NormalizedTitleData:
    """Normalized title data for database insertion"""
    title: str
    content_type: str
    
    # IDs
    tmdb_id: Optional[str] = None
    imdb_id: Optional[str] = None
    watchmode_id: Optional[str] = None
    
    # Clean metadata
    description: Optional[str] = None
    release_date: Optional[str] = None
    release_year: Optional[int] = None
    runtime_minutes: Optional[int] = None
    
    # Ratings
    imdb_rating: Optional[float] = None
    tmdb_rating: Optional[float] = None
    
    # Clean arrays
    genres: List[str] = field(default_factory=list)
    languages: List[str] = field(default_factory=list)
    directors: List[str] = field(default_factory=list)
    cast: List[str] = field(default_factory=list)
    
    # Classification
    pin_code: Optional[str] = None
    origin_country: Optional[str] = None
    original_language: Optional[str] = None
    
    # Tags (to be populated by tag generation)
    mood_tags: List[str] = field(default_factory=list)
    complexity_tags: List[str] = field(default_factory=list)
    is_family_safe: bool = True
    content_warnings: List[str] = field(default_factory=list)
    
    # Platform mappings
    platforms: List[str] = field(default_factory=list)
    
    # URLs
    poster_url: Optional[str] = None
    backdrop_url: Optional[str] = None
    
    # Metadata
    data_source: str = "unknown"
    external_ids: Dict[str, str] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for database insertion"""
        return {
            'title': self.title,
            'content_type': self.content_type,
            'tmdb_id': self.tmdb_id,
            'imdb_id': self.imdb_id,
            'watchmode_id': self.watchmode_id,
            'description': self.description,
            'release_date': self.release_date,
            'release_year': self.release_year,
            'runtime_minutes': self.runtime_minutes,
            'imdb_rating': self.imdb_rating,
            'tmdb_rating': self.tmdb_rating,
            'genres': self.genres,
            'languages': self.languages,
            'directors': self.directors,
            'cast': self.cast,
            'pin_code': self.pin_code,
            'origin_country': self.origin_country,
            'original_language': self.original_language,
            'is_family_safe': self.is_family_safe,
            'content_warnings': self.content_warnings,
            'poster_url': self.poster_url,
            'backdrop_url': self.backdrop_url,
            'data_source': self.data_source,
            'external_ids': self.external_ids,
        }


class DataMapper:
    """Maps and normalizes raw data from various sources"""
    
    # Valid content types
    VALID_CONTENT_TYPES = {'movie', 'series', 'documentary', 'special'}
    
    # Valid rating codes
    VALID_PIN_CODES = {'G', 'PG', 'PG-13', 'R', 'NC-17', 'TV-Y', 'TV-Y7', 'TV-14', 'TV-MA', 'UNRATED'}
    
    # Language ISO 639-1 codes mapping
    LANGUAGE_CODES = {
        'english': 'en', 'spanish': 'es', 'french': 'fr', 'german': 'de',
        'italian': 'it', 'portuguese': 'pt', 'russian': 'ru', 'japanese': 'ja',
        'hindi': 'hi', 'korean': 'ko', 'chinese': 'zh', 'arabic': 'ar'
    }
    
    @staticmethod
    def normalize_title(raw_title: str) -> str:
        """
        Normalize title for deduplication.
        
        - Remove leading/trailing whitespace
        - Convert to title case
        - Remove special characters that don't affect meaning
        """
        if not raw_title:
            return ""
        
        title = raw_title.strip().title()
        # Remove extra whitespace
        title = re.sub(r'\s+', ' ', title)
        return title
    
    @staticmethod
    def normalize_content_type(content_type: str) -> str:
        """Normalize content type to standard values"""
        if not content_type:
            return "movie"
        
        ct = content_type.lower().strip()
        
        # Map variations to standard types
        movie_variants = {'movie', 'film', 'mov'}
        series_variants = {'series', 'tv', 'show', 'tvshow', 'tv show', 'season'}
        doc_variants = {'documentary', 'doc', 'docuseries'}
        special_variants = {'special', 'stand-up', 'standup'}
        
        if ct in movie_variants:
            return 'movie'
        elif ct in series_variants:
            return 'series'
        elif ct in doc_variants:
            return 'documentary'
        elif ct in special_variants:
            return 'special'
        else:
            return 'movie'  # Default
    
    @staticmethod
    def normalize_genres(genres: Any) -> List[str]:
        """
        Normalize genres from various input formats.
        
        Handles:
        - Comma-separated strings: "Drama, Thriller, Crime"
        - JSON lists: ["Drama", "Thriller"]
        - Pipe-separated: "Drama | Thriller"
        """
        if not genres:
            return []
        
        if isinstance(genres, list):
            return [g.strip().title() for g in genres if g]
        
        if isinstance(genres, str):
            # Try different separators
            separators = [',', '|', ';']
            for sep in separators:
                if sep in genres:
                    return [g.strip().title() for g in genres.split(sep) if g.strip()]
            # Single genre
            return [genres.strip().title()]
        
        return []
    
    @staticmethod
    def normalize_languages(languages: Any) -> List[str]:
        """
        Normalize languages to ISO 639-1 codes.
        
        Handles:
        - Full names: "English, Spanish"
        - Codes: "en, es"
        - Mixed: "English, es"
        """
        if not languages:
            return ['en']  # Default to English
        
        if isinstance(languages, list):
            lang_list = languages
        elif isinstance(languages, str):
            # Split by common separators
            lang_list = re.split(r'[,;|]', languages)
        else:
            return ['en']
        
        codes = set()
        for lang in lang_list:
            lang_clean = lang.strip().lower()
            
            # Check if it's already a code
            if len(lang_clean) == 2:
                codes.add(lang_clean)
            # Check mapping
            elif lang_clean in DataMapper.LANGUAGE_CODES:
                codes.add(DataMapper.LANGUAGE_CODES[lang_clean])
            else:
                # Try substring matching
                for full_name, code in DataMapper.LANGUAGE_CODES.items():
                    if full_name.startswith(lang_clean) or lang_clean.startswith(full_name[:3]):
                        codes.add(code)
                        break
        
        return sorted(list(codes)) if codes else ['en']
    
    @staticmethod
    def normalize_cast(cast: Any) -> List[str]:
        """
        Normalize cast/actors from various formats.
        
        Handles:
        - Comma-separated: "Actor 1, Actor 2"
        - JSON lists
        - Pipe-separated
        """
        if not cast:
            return []
        
        if isinstance(cast, list):
            return [a.strip() for a in cast if a and isinstance(a, str)]
        
        if isinstance(cast, str):
            # Try different separators
            separators = [',', '|', ';']
            for sep in separators:
                if sep in cast:
                    return [a.strip() for a in cast.split(sep) if a.strip()]
            # Single actor
            return [cast.strip()] if cast.strip() else []
        
        return []
    
    @staticmethod
    def normalize_directors(directors: Any) -> List[str]:
        """Normalize directors (same as cast)"""
        return DataMapper.normalize_cast(directors)
    
    @staticmethod
    def normalize_rating(rating: Any, source: str = 'imdb') -> Optional[float]:
        """
        Parse and validate ratings (0-10 scale).
        
        Handles different formats and scales.
        """
        if not rating:
            return None
        
        try:
            if isinstance(rating, str):
                rating = float(rating.replace('%', '').strip())
            else:
                rating = float(rating)
            
            # Check scale
            if rating > 10:
                rating = rating / 10  # Assume 100-point scale
            
            # Validate range
            if 0 <= rating <= 10:
                return round(rating, 1)
        except (ValueError, TypeError):
            pass
        
        return None
    
    @staticmethod
    def normalize_year(release_date: Any) -> Optional[int]:
        """
        Extract year from various date formats.
        
        Handles:
        - YYYY-MM-DD
        - YYYY
        - MM/DD/YYYY
        """
        if not release_date:
            return None
        
        if isinstance(release_date, int):
            if 1900 <= release_date <= datetime.now().year + 1:
                return release_date
            return None
        
        if isinstance(release_date, str):
            # Try YYYY-MM-DD format
            if len(release_date) >= 4 and release_date[:4].isdigit():
                year = int(release_date[:4])
                if 1900 <= year <= datetime.now().year + 1:
                    return year
        
        return None
    
    @staticmethod
    def normalize_date(date_str: Any) -> Optional[str]:
        """
        Normalize date to YYYY-MM-DD format.
        
        Handles various formats and returns ISO format.
        """
        if not date_str:
            return None
        
        if isinstance(date_str, str):
            # Already in YYYY-MM-DD format
            if re.match(r'^\d{4}-\d{2}-\d{2}$', date_str):
                return date_str
            
            # Try to parse other formats
            try:
                # MM/DD/YYYY
                if '/' in date_str:
                    parts = date_str.split('/')
                    if len(parts) == 3 and len(parts[2]) == 4:
                        return f"{parts[2]}-{parts[0]:0>2}-{parts[1]:0>2}"
                
                # YYYY-MM or just YYYY
                if len(date_str) == 4 and date_str.isdigit():
                    return f"{date_str}-01-01"
            except:
                pass
        
        return None
    
    @staticmethod
    def normalize_platforms(platforms: Any) -> List[str]:
        """
        Normalize platform names.
        
        Maps variations to canonical names.
        """
        if not platforms:
            return []
        
        # Canonical platform mappings
        platform_mappings = {
            'netflix': 'Netflix',
            'prime': 'Amazon Prime Video',
            'amazon': 'Amazon Prime Video',
            'prime video': 'Amazon Prime Video',
            'disney': 'Disney+',
            'disney+': 'Disney+',
            'hbo': 'HBO Max',
            'hbo max': 'HBO Max',
            'hulu': 'Hulu',
            'peacock': 'Peacock',
            'applettv': 'Apple TV+',
            'apple': 'Apple TV+',
            'appletv+': 'Apple TV+',
            'paramount': 'Paramount+',
            'paramount+': 'Paramount+',
            'paramount plus': 'Paramount+',
        }
        
        if isinstance(platforms, list):
            platform_list = platforms
        elif isinstance(platforms, str):
            # Split by common separators
            platform_list = re.split(r'[,;|]', platforms)
        else:
            return []
        
        normalized = []
        for p in platform_list:
            if p and isinstance(p, str):
                p_clean = p.strip().lower()
                if p_clean in platform_mappings:
                    normalized.append(platform_mappings[p_clean])
                else:
                    # Use as-is if not in mapping
                    normalized.append(p.strip())
        
        return list(set(normalized))  # Remove duplicates
    
    @staticmethod
    def normalize_pin_code(pin_code: Any) -> Optional[str]:
        """Validate and normalize PIN code"""
        if not pin_code:
            return None
        
        code = pin_code.strip().upper()
        if code in DataMapper.VALID_PIN_CODES:
            return code
        
        return None
    
    @classmethod
    def raw_to_normalized(cls, raw: RawTitleData) -> NormalizedTitleData:
        """
        Convert raw data to normalized format.
        
        This is the main transformation method.
        """
        return NormalizedTitleData(
            title=cls.normalize_title(raw.title),
            content_type=cls.normalize_content_type(raw.content_type),
            tmdb_id=raw.tmdb_id,
            imdb_id=raw.imdb_id,
            watchmode_id=raw.watchmode_id,
            description=raw.description,
            release_date=cls.normalize_date(raw.release_date),
            release_year=cls.normalize_year(raw.release_year or raw.release_date),
            runtime_minutes=raw.runtime_minutes,
            imdb_rating=cls.normalize_rating(raw.imdb_rating, 'imdb'),
            tmdb_rating=cls.normalize_rating(raw.tmdb_rating, 'tmdb'),
            genres=cls.normalize_genres(raw.genres),
            languages=cls.normalize_languages(raw.languages),
            directors=cls.normalize_directors(raw.directors),
            cast=cls.normalize_cast(raw.cast),
            pin_code=cls.normalize_pin_code(raw.pin_code),
            origin_country=raw.origin_country,
            original_language=cls.normalize_languages(raw.original_language)[0] if raw.original_language else None,
            platforms=cls.normalize_platforms(raw.platforms),
            poster_url=raw.poster_url,
            backdrop_url=raw.backdrop_url,
            data_source=raw.data_source,
            external_ids=raw.external_ids,
        )
