"""
Movie Data Integration Pipeline

Merges 4 movie datasets (OTT metadata, MovieLens, IMDb, Tags) into a single
master dataset with normalized formats, derived fields, and quality checks.

Module Structure:
  - Configuration: Dataset paths and column mappings
  - Data Loading: Read datasets from CSV/TSV files
  - Merging: Map and join datasets on title/movieId
  - Cleaning: Remove duplicates, normalize genres, handle missing values
  - Derivation: Create popularity_score, mood_tags, complexity_tags
  - Export: Save master dataset to CSV

Author: Data Engineering Team
Version: 1.0.0
"""

import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import logging
from datetime import datetime

# ============================================================================
# CONFIGURATION - CUSTOMIZE THESE FOR YOUR DATASETS
# ============================================================================

class DatasetConfig:
    """Configuration for dataset paths and column names."""
    
    # File paths - modify these to point to your actual data
    OTT_DATASET_PATH = "./data/ott_metadata.csv"
    MOVIELENS_PATH = "./data/movielens.csv"
    IMDB_PATH = "./data/imdb.tsv"
    TAGS_PATH = "./data/tags.csv"
    
    OUTPUT_PATH = "./output/movies_master.csv"
    
    # ========================================================================
    # COLUMN MAPPINGS - Modify these based on your actual dataset columns
    # ========================================================================
    
    # OTT Dataset columns (example structure - modify as needed)
    OTT_COLUMNS = {
        'title_col': 'title',              # Movie/show title
        'genres_col': 'genres',            # Pipe-separated or list
        'year_col': 'year',                # Release year
        'runtime_col': 'runtime_minutes',  # Include if available
        'rating_col': 'rating',            # Like 'PG-13', 'R', etc.
        'imdb_rating_col': 'imdb_rating',  # IMDb score
        'platforms_col': 'available_on',   # Netflix|Prime|Disney+
    }
    
    # MovieLens columns (standard format)
    MOVIELENS_COLUMNS = {
        'movieid_col': 'movieId',          # Primary ID
        'title_col': 'title',              # Title (often "Title (Year)")
        'genres_col': 'genres',            # Pipe-separated genres
        'rating_col': 'rating',            # User rating (1-5)
        'user_col': 'userId',              # User ID (we'll aggregate)
        'timestamp_col': 'timestamp',      # Rating timestamp
    }
    
    # IMDb columns (TSV format from IMDb datasets)
    IMDB_COLUMNS = {
        'tconst_col': 'tconst',            # IMDb ID (tt0111161)
        'title_col': 'primaryTitle',       # Title
        'genres_col': 'genres',            # Pipe-separated
        'year_col': 'startYear',           # Start year
        'runtime_col': 'runtimeMinutes',   # Runtime
        'rating_col': 'averageRating',     # IMDb average rating (0-10)
        'votes_col': 'numVotes',           # Number of votes
    }
    
    # Tags dataset columns
    TAGS_COLUMNS = {
        'movieid_col': 'movieId',          # MovieId (from MovieLens)
        'tag_col': 'tag',                  # Tag text
        'relevance_col': 'relevance',      # Relevance score if available
    }
    
    # Genre mappings for normalization
    GENRE_MAPPINGS = {
        'sci-fi': 'Sci-Fi',
        'scifi': 'Sci-Fi',
        'science-fiction': 'Sci-Fi',
        'action': 'Action',
        'comedy': 'Comedy',
        'drama': 'Drama',
        'thriller': 'Thriller',
        'horror': 'Horror',
        'romance': 'Romance',
        'animation': 'Animation',
        'adventure': 'Adventure',
        'crime': 'Crime',
        'documentary': 'Documentary',
        'fantasy': 'Fantasy',
        'mystery': 'Mystery',
        'musical': 'Musical',
        'history': 'History',
    }


# ============================================================================
# SETUP LOGGING
# ============================================================================

def setup_logging():
    """Configure logging for the pipeline."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('data_integration.log'),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)

logger = setup_logging()


# ============================================================================
# STEP 1: DATA LOADING
# ============================================================================

def load_ott_dataset(path: str = DatasetConfig.OTT_DATASET_PATH) -> pd.DataFrame:
    """
    Load OTT metadata dataset.
    
    Args:
        path: Path to OTT dataset CSV
        
    Returns:
        DataFrame with OTT metadata
    """
    logger.info(f"Loading OTT dataset from: {path}")
    
    try:
        df = pd.read_csv(path)
        logger.info(f"✓ Loaded OTT dataset: {len(df)} rows, {len(df.columns)} columns")
        
        # Rename columns to standard names if needed
        col_map = {v: k.replace('_col', '') for k, v in DatasetConfig.OTT_COLUMNS.items()}
        df = df.rename(columns={v: k for k, v in col_map.items() if v in df.columns})
        
        return df
    except FileNotFoundError:
        logger.error(f"✗ OTT dataset not found at: {path}")
        return pd.DataFrame()


def load_movielens_dataset(path: str = DatasetConfig.MOVIELENS_PATH) -> pd.DataFrame:
    """
    Load MovieLens ratings dataset.
    
    Args:
        path: Path to MovieLens dataset CSV
        
    Returns:
        DataFrame with MovieLens data
    """
    logger.info(f"Loading MovieLens dataset from: {path}")
    
    try:
        df = pd.read_csv(path)
        logger.info(f"✓ Loaded MovieLens dataset: {len(df)} rows, {len(df.columns)} columns")
        
        # Rename columns
        col_map = {v: k.replace('_col', '') for k, v in DatasetConfig.MOVIELENS_COLUMNS.items()}
        df = df.rename(columns={v: k for k, v in col_map.items() if v in df.columns})
        
        return df
    except FileNotFoundError:
        logger.error(f"✗ MovieLens dataset not found at: {path}")
        return pd.DataFrame()


def load_imdb_dataset(path: str = DatasetConfig.IMDB_PATH) -> pd.DataFrame:
    """
    Load IMDb dataset (typically TSV format).
    
    Args:
        path: Path to IMDb dataset (TSV)
        
    Returns:
        DataFrame with IMDb data
    """
    logger.info(f"Loading IMDb dataset from: {path}")
    
    try:
        # IMDb datasets are typically TSV with \N for missing values
        df = pd.read_csv(path, sep='\t', na_values=['\\N'])
        logger.info(f"✓ Loaded IMDb dataset: {len(df)} rows, {len(df.columns)} columns")
        
        # Rename columns
        col_map = {v: k.replace('_col', '') for k, v in DatasetConfig.IMDB_COLUMNS.items()}
        df = df.rename(columns={v: k for k, v in col_map.items() if v in df.columns})
        
        return df
    except FileNotFoundError:
        logger.error(f"✗ IMDb dataset not found at: {path}")
        return pd.DataFrame()


def load_tags_dataset(path: str = DatasetConfig.TAGS_PATH) -> pd.DataFrame:
    """
    Load movie tags dataset.
    
    Args:
        path: Path to tags dataset CSV
        
    Returns:
        DataFrame with tags data
    """
    logger.info(f"Loading tags dataset from: {path}")
    
    try:
        df = pd.read_csv(path)
        logger.info(f"✓ Loaded tags dataset: {len(df)} rows, {len(df.columns)} columns")
        
        # Rename columns
        col_map = {v: k.replace('_col', '') for k, v in DatasetConfig.TAGS_COLUMNS.items()}
        df = df.rename(columns={v: k for k, v in col_map.items() if v in df.columns})
        
        return df
    except FileNotFoundError:
        logger.error(f"✗ Tags dataset not found at: {path}")
        return pd.DataFrame()


# ============================================================================
# STEP 2: TITLE NORMALIZATION & MAPPING
# ============================================================================

def extract_title_and_year(title_str: str) -> Tuple[str, Optional[int]]:
    """
    Extract title and year from format like "Title (Year)".
    
    Args:
        title_str: Title string possibly containing year in parentheses
        
    Returns:
        Tuple of (clean_title, year)
    """
    if pd.isna(title_str):
        return None, None
    
    title_str = str(title_str).strip()
    
    # Try to extract year from end: "Title (2020)"
    if title_str.endswith(')'):
        parts = title_str.rsplit('(', 1)
        if len(parts) == 2:
            potential_year = parts[1].rstrip(')')
            try:
                year = int(potential_year)
                if 1800 <= year <= 2100:  # Reasonable year range
                    return parts[0].strip(), year
            except ValueError:
                pass
    
    return title_str, None


def normalize_title(title: str) -> str:
    """
    Normalize title for matching.
    
    Args:
        title: Title string
        
    Returns:
        Normalized title (lowercase, trimmed, special chars removed)
    """
    if pd.isna(title):
        return ""
    
    title = str(title).lower().strip()
    # Remove common articles
    for article in ['the ', 'a ', 'an ']:
        if title.startswith(article):
            title = title[len(article):]
    
    return title


def create_title_mapping(ott_df: pd.DataFrame, 
                        movielens_df: pd.DataFrame,
                        imdb_df: pd.DataFrame) -> Dict[str, str]:
    """
    Create mapping between different title formats across datasets.
    
    Strategy:
    1. Normalize titles
    2. Match on normalized title + year
    3. Handle duplicates with confidence scores
    
    Args:
        ott_df: OTT metadata DataFrame
        movielens_df: MovieLens DataFrame
        imdb_df: IMDb DataFrame
        
    Returns:
        Dictionary mapping normalized titles to canonical titles
    """
    logger.info("Creating title mapping across datasets...")
    
    title_mapping = {}
    all_titles = []
    
    # Collect all titles with their sources
    for _, row in ott_df.iterrows():
        if 'title' in row and pd.notna(row['title']):
            clean_title, year = extract_title_and_year(row['title'])
            normalized = normalize_title(clean_title)
            all_titles.append({
                'original': row['title'],
                'clean': clean_title,
                'normalized': normalized,
                'year': year,
                'source': 'OTT'
            })
    
    for _, row in movielens_df.iterrows():
        if 'title' in row and pd.notna(row['title']):
            clean_title, year = extract_title_and_year(row['title'])
            normalized = normalize_title(clean_title)
            all_titles.append({
                'original': row['title'],
                'clean': clean_title,
                'normalized': normalized,
                'year': year,
                'source': 'MovieLens'
            })
    
    for _, row in imdb_df.iterrows():
        if 'title' in row and pd.notna(row['title']):
            clean_title = str(row['title']).strip()
            year = row.get('year')
            normalized = normalize_title(clean_title)
            all_titles.append({
                'original': row['title'],
                'clean': clean_title,
                'normalized': normalized,
                'year': year,
                'source': 'IMDb'
            })
    
    # Build mapping (use OTT as canonical if available, else first source)
    title_df = pd.DataFrame(all_titles)
    
    for normalized in title_df['normalized'].unique():
        subset = title_df[title_df['normalized'] == normalized]
        # Prefer OTT source, then most common
        ott_rows = subset[subset['source'] == 'OTT']
        if len(ott_rows) > 0:
            canonical = ott_rows.iloc[0]['clean']
        else:
            canonical = subset.iloc[0]['clean']
        
        title_mapping[normalized] = canonical
    
    logger.info(f"✓ Created mapping for {len(title_mapping)} unique titles")
    return title_mapping


# ============================================================================
# STEP 3: GENRE NORMALIZATION
# ============================================================================

def normalize_genre(genre_str: str, mapping: Dict[str, str] = None) -> str:
    """
    Normalize a single genre using mapping.
    
    Args:
        genre_str: Raw genre string
        mapping: Genre mapping dictionary
        
    Returns:
        Normalized genre
    """
    if mapping is None:
        mapping = DatasetConfig.GENRE_MAPPINGS
    
    if pd.isna(genre_str):
        return None
    
    genre_lower = str(genre_str).lower().strip()
    return mapping.get(genre_lower, CapitalizeGenre(genre_str))


def capitalize_genre(genre: str) -> str:
    """Capitalize genre properly."""
    return ' '.join(word.capitalize() for word in str(genre).split('-'))


def normalize_genres(genres_str: str, separator: str = '|') -> List[str]:
    """
    Normalize multiple genres from pipe-separated or comma-separated string.
    
    Args:
        genres_str: Pipe or comma-separated genres
        separator: Separator character ('|' or ',')
        
    Returns:
        List of normalized genres
    """
    if pd.isna(genres_str) or genres_str == '':
        return []
    
    genres = str(genres_str).split(separator)
    normalized = [normalize_genre(g.strip()) for g in genres if g.strip()]
    
    # Remove None values and duplicates, keep order
    seen = set()
    result = []
    for g in normalized:
        if g and g not in seen:
            seen.add(g)
            result.append(g)
    
    return result


# ============================================================================
# STEP 4: DATA MERGING
# ============================================================================

def prepare_merge_keys(df: pd.DataFrame, source: str) -> pd.DataFrame:
    """
    Prepare DataFrames for merging by adding merge keys.
    
    Args:
        df: DataFrame to prepare
        source: Source dataset name ('OTT', 'MovieLens', 'IMDb', 'Tags')
        
    Returns:
        DataFrame with merge key columns added
    """
    df = df.copy()
    
    if source in ['OTT', 'MovieLens', 'IMDb']:
        # Extract and normalize title
        if 'title' in df.columns:
            df['title_clean'] = df['title'].apply(
                lambda x: extract_title_and_year(x)[0] if pd.notna(x) else None
            )
            df['title_normalized'] = df['title_clean'].apply(normalize_title)
            df['year'] = df.get('year', None)
    
    return df


def merge_datasets(ott_df: pd.DataFrame,
                  movielens_df: pd.DataFrame,
                  imdb_df: pd.DataFrame,
                  tags_df: pd.DataFrame) -> pd.DataFrame:
    """
    Merge all datasets on title or movieId.
    
    Strategy:
    1. Use OTT as base
    2. Left join MovieLens (aggregate ratings by title)
    3. Left join IMDb (on title match)
    4. Left join Tags (aggregated by movieId or title)
    
    Args:
        ott_df: OTT metadata
        movielens_df: MovieLens ratings
        imdb_df: IMDb data
        tags_df: Tags data
        
    Returns:
        Merged DataFrame
    """
    logger.info("Merging datasets...")
    
    # Prepare OTT as base
    merged = ott_df.copy()
    merged['title_clean'] = merged.get('title', '').apply(
        lambda x: extract_title_and_year(x)[0] if pd.notna(x) else None
    )
    merged['title_normalized'] = merged['title_clean'].apply(normalize_title)
    
    # Aggregate MovieLens data by title
    if not movielens_df.empty:
        logger.info("Merging MovieLens ratings...")
        
        movielens_df = movielens_df.copy()
        movielens_df['title_clean'] = movielens_df.get('title', '').apply(
            lambda x: extract_title_and_year(x)[0] if pd.notna(x) else None
        )
        movielens_df['title_normalized'] = movielens_df['title_clean'].apply(normalize_title)
        
        # Aggregate ratings (mean rating, count of ratings, std)
        ml_agg = movielens_df.groupby('title_normalized').agg({
            'rating': ['mean', 'count', 'std'],
            'movieId': 'first'  # Keep a movieId for reference
        }).reset_index()
        
        ml_agg.columns = ['title_normalized', 'movielens_avg_rating', 
                         'movielens_rating_count', 'movielens_rating_std', 
                         'movielens_id']
        
        merged = merged.merge(
            ml_agg,
            on='title_normalized',
            how='left'
        )
        logger.info(f"✓ Merged MovieLens data: {merged['movielens_avg_rating'].notna().sum()} matches")
    
    # Merge IMDb data
    if not imdb_df.empty:
        logger.info("Merging IMDb data...")
        
        imdb_df = imdb_df.copy()
        imdb_df['title_clean'] = imdb_df.get('title', '').apply(
            lambda x: str(x).strip() if pd.notna(x) else None
        )
        imdb_df['title_normalized'] = imdb_df['title_clean'].apply(normalize_title)
        
        # Keep only essential IMDb columns
        imdb_cols = ['title_normalized', 'tconst', 'rating', 'votes', 'runtime', 'year']
        imdb_merge = imdb_df[[c for c in imdb_cols if c in imdb_df.columns]].copy()
        imdb_merge = imdb_merge.rename(columns={
            'rating': 'imdb_rating',
            'votes': 'imdb_votes',
            'runtime': 'imdb_runtime_minutes'
        })
        
        merged = merged.merge(
            imdb_merge,
            on='title_normalized',
            how='left',
            suffixes=('_ott', '_imdb')
        )
        logger.info(f"✓ Merged IMDb data: {merged['imdb_rating'].notna().sum()} matches")
    
    # Merge Tags (aggregate by title or movieId)
    if not tags_df.empty:
        logger.info("Merging Tags data...")
        
        tags_df = tags_df.copy()
        
        # Aggregate tags by movieId
        tags_agg = tags_df.groupby('movieId')['tag'].apply(
            lambda x: '|'.join(x.unique())
        ).reset_index()
        tags_agg = tags_agg.rename(columns={'tag': 'tags'})
        
        # Merge on movielens_id if available
        if 'movielens_id' in merged.columns:
            merged = merged.merge(
                tags_agg,
                left_on='movielens_id',
                right_on='movieId',
                how='left'
            )
            logger.info(f"✓ Merged Tags data: {merged['tags'].notna().sum()} matches")
        else:
            logger.warning("! Could not merge tags (no movielens_id)")
    
    logger.info(f"✓ Merge complete: {len(merged)} rows")
    return merged


# ============================================================================
# STEP 5: DATA CLEANING
# ============================================================================

def remove_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    """
    Remove duplicate rows based on title and year.
    
    Args:
        df: DataFrame
        
    Returns:
        DataFrame with duplicates removed
    """
    logger.info("Removing duplicates...")
    
    # Keep first occurrence of each title+year combination
    if 'title_normalized' in df.columns:
        before = len(df)
        df = df.drop_duplicates(
            subset=['title_normalized', 'year'],
            keep='first'
        )
        logger.info(f"✓ Removed {before - len(df)} duplicates, {len(df)} rows remain")
    
    return df


def normalize_genres_column(df: pd.DataFrame, 
                           genres_col: str = 'genres') -> pd.DataFrame:
    """
    Normalize genres column to consistent format.
    
    Args:
        df: DataFrame
        genres_col: Column name with genres
        
    Returns:
        DataFrame with normalized genres
    """
    logger.info("Normalizing genres...")
    
    if genres_col not in df.columns:
        logger.warning(f"! Column '{genres_col}' not found")
        return df
    
    df = df.copy()
    
    # Normalize genres (handle both pipe and comma separated)
    def normalize(genres_str):
        if pd.isna(genres_str) or genres_str == '':
            return []
        
        # Try pipe separator first, then comma
        if '|' in str(genres_str):
            normalized = normalize_genres(genres_str, '|')
        else:
            normalized = normalize_genres(genres_str, ',')
        
        return normalized
    
    df[genres_col] = df[genres_col].apply(normalize)
    
    logger.info(f"✓ Genres normalized")
    return df


def fill_missing_values(df: pd.DataFrame) -> pd.DataFrame:
    """
    Fill missing values with sensible defaults.
    
    Strategy:
    - Numerical columns: Fill with mean or 0
    - Categorical: Fill with 'Unknown'
    - Text: Fill with empty string
    
    Args:
        df: DataFrame
        
    Returns:
        DataFrame with missing values filled
    """
    logger.info("Filling missing values...")
    
    df = df.copy()
    
    before_nulls = df.isnull().sum().sum()
    
    # Numeric columns
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    for col in numeric_cols:
        if df[col].isnull().sum() > 0:
            # Fill with mean if available, else 0
            fill_value = df[col].mean() if df[col].notna().sum() > 0 else 0
            df[col] = df[col].fillna(fill_value)
    
    # Object/string columns
    str_cols = df.select_dtypes(include=['object']).columns
    for col in str_cols:
        if df[col].isnull().sum() > 0:
            if col in ['genres', 'tags', 'mood_tags', 'complexity_tags']:
                df[col] = df[col].fillna([])  # Empty list for list columns
            else:
                df[col] = df[col].fillna('Unknown')
    
    # List columns
    for col in ['genres', 'tags', 'mood_tags', 'complexity_tags']:
        if col in df.columns:
            df[col] = df[col].apply(lambda x: x if isinstance(x, list) else [])
    
    after_nulls = df.isnull().sum().sum()
    logger.info(f"✓ Filled {before_nulls - after_nulls} missing values")
    
    return df


# ============================================================================
# STEP 6: DERIVED FIELDS
# ============================================================================

def create_popularity_score(df: pd.DataFrame) -> pd.DataFrame:
    """
    Create popularity_score from available ratings and vote counts.
    
    Formula:
    popularity_score = (imdb_rating * imdb_votes^0.5 + ml_avg_rating * ml_count^0.5) / 2
    
    Normalized to 0-100 scale.
    
    Args:
        df: DataFrame
        
    Returns:
        DataFrame with popularity_score column
    """
    logger.info("Creating popularity_score...")
    
    df = df.copy()
    
    # Collect available scores
    scores = []
    
    # IMDb score (0-10 rating, 1-10M votes)
    if 'imdb_rating' in df.columns and 'imdb_votes' in df.columns:
        imdb_score = df['imdb_rating'].fillna(0) * (
            (df['imdb_votes'].fillna(0) + 1) ** 0.5 / 1000
        )
        scores.append(imdb_score / imdb_score.max() * 100)  # Normalize to 0-100
    
    # MovieLens score (0-5 rating, 1-10k votes)
    if 'movielens_avg_rating' in df.columns and 'movielens_rating_count' in df.columns:
        ml_score = (df['movielens_avg_rating'].fillna(0) / 5) * 100 * (
            (df['movielens_rating_count'].fillna(0) + 1) ** 0.3 / 10
        )
        scores.append(ml_score / ml_score.max() * 100)
    
    # Average available scores
    if scores:
        df['popularity_score'] = pd.concat(scores, axis=1).mean(axis=1)
    else:
        df['popularity_score'] = 50  # Default middle score
    
    # Clamp to 0-100
    df['popularity_score'] = df['popularity_score'].clip(0, 100)
    
    logger.info(f"✓ Created popularity_score (mean: {df['popularity_score'].mean():.1f})")
    return df


def create_mood_tags(df: pd.DataFrame) -> pd.DataFrame:
    """
    Derive mood tags from genres, ratings, and available keywords.
    
    Mood mappings:
    - High rating + Drama/Romance → contemplative, moving, emotional
    - Action/Thriller + High rating → intense, thrilling, adrenaline-rushing
    - Comedy → feel-good, lighthearted, funny
    - Dark genres (Horror, Thriller) → dark, intense, tense
    - etc.
    
    Args:
        df: DataFrame
        
    Returns:
        DataFrame with mood_tags column
    """
    logger.info("Creating mood_tags...")
    
    df = df.copy()
    df['mood_tags'] = [[] for _ in range(len(df))]
    
    for idx, row in df.iterrows():
        mood_tags = []
        genres = row.get('genres', [])
        if isinstance(genres, str):
            genres = [g.strip() for g in genres.split('|')]
        
        rating = row.get('imdb_rating', row.get('movielens_avg_rating', 5))
        rating = float(rating) if pd.notna(rating) else 5
        
        # Genre-based mood tags
        genres_lower = [g.lower() for g in genres]
        
        if any(g in genres_lower for g in ['drama', 'romance']):
            mood_tags.extend(['emotional', 'moving'])
            if rating > 7:
                mood_tags.append('contemplative')
        
        if any(g in genres_lower for g in ['comedy']):
            mood_tags.extend(['lighthearted', 'feel-good'])
            if rating > 7:
                mood_tags.append('witty')
        
        if any(g in genres_lower for g in ['action', 'adventure']):
            mood_tags.extend(['intense', 'engaging'])
            if rating > 7:
                mood_tags.append('adrenaline-rushing')
        
        if any(g in genres_lower for g in ['horror', 'thriller']):
            mood_tags.extend(['tense', 'dark'])
            if rating > 7:
                mood_tags.append('gripping')
        
        if any(g in genres_lower for g in ['sci-fi']):
            mood_tags.extend(['thought-provoking'])
            if rating > 7:
                mood_tags.append('mind-bending')
        
        if any(g in genres_lower for g in ['animation', 'family', 'comedy']):
            if 'feel-good' not in mood_tags:
                mood_tags.append('family-friendly')
        
        # Rating-based adjustments
        if rating >= 8:
            mood_tags.append('highly-rated')
        elif rating < 5:
            mood_tags.append('low-rated')
        
        # Remove duplicates, keep order
        seen = set()
        df.at[idx, 'mood_tags'] = [
            tag for tag in mood_tags if not (tag in seen or seen.add(tag))
        ]
    
    logger.info(f"✓ Created mood_tags")
    return df


def create_complexity_tags(df: pd.DataFrame) -> pd.DataFrame:
    """
    Derive complexity tags based on runtime, genres, and ratings.
    
    Complexity categories:
    - Light: Comedy, Family, Animation (< 90 min)
    - Moderate: Drama, Action
    - Complex: Sci-Fi, Thriller, Mystery
    - Philosophical: Drama + high rating, Sci-Fi + high rating
    
    Args:
        df: DataFrame
        
    Returns:
        DataFrame with complexity_tags column
    """
    logger.info("Creating complexity_tags...")
    
    df = df.copy()
    df['complexity_tags'] = [[] for _ in range(len(df))]
    
    for idx, row in df.iterrows():
        complexity_tags = []
        genres = row.get('genres', [])
        if isinstance(genres, str):
            genres = [g.strip() for g in genres.split('|')]
        
        runtime = row.get('runtime_minutes', row.get('imdb_runtime_minutes', 100))
        runtime = float(runtime) if pd.notna(runtime) else 100
        
        rating = row.get('imdb_rating', row.get('movielens_avg_rating', 5))
        rating = float(rating) if pd.notna(rating) else 5
        
        genres_lower = [g.lower() for g in genres]
        
        # Base complexity
        if any(g in genres_lower for g in ['comedy', 'animation', 'family']):
            complexity_tags.append('light')
        
        if any(g in genres_lower for g in ['drama', 'action', 'adventure']):
            complexity_tags.append('moderate')
        
        if any(g in genres_lower for g in ['sci-fi', 'thriller', 'mystery', 'crime']):
            complexity_tags.append('complex')
        
        # Philosophical tag for highly-rated, complex genres
        if rating > 7.5 and any(g in genres_lower for g in ['drama', 'sci-fi', 'mystery']):
            complexity_tags.append('philosophical')
        
        # Fast-paced for short action/thriller movies
        if runtime < 110 and any(g in genres_lower for g in ['action', 'thriller']):
            complexity_tags.append('fast-paced')
        
        # Intricate for long, complex movies
        if runtime > 140 and any(g in genres_lower for g in ['sci-fi', 'drama']):
            complexity_tags.append('intricate')
        
        if not complexity_tags:
            complexity_tags = ['moderate']  # Default
        
        # Remove duplicates
        df.at[idx, 'complexity_tags'] = list(set(complexity_tags))
    
    logger.info(f"✓ Created complexity_tags")
    return df


def create_recommendation_weight(df: pd.DataFrame) -> pd.DataFrame:
    """
    Create recommendation_weight combining popularity, ratings, and data completeness.
    
    Weight formula:
    weight = (popularity_score / 100) * data_completeness * rating_confidence
    
    - Popularity: Already scaled 0-100
    - Data completeness: Ratio of non-null fields
    - Rating confidence: Higher vote count = higher confidence
    
    Args:
        df: DataFrame
        
    Returns:
        DataFrame with recommendation_weight column
    """
    logger.info("Creating recommendation_weight...")
    
    df = df.copy()
    
    # Data completeness (% of key fields filled)
    key_fields = ['title', 'genres', 'imdb_rating', 'movielens_avg_rating',
                  'year', 'runtime_minutes']
    key_fields = [f for f in key_fields if f in df.columns]
    
    data_completeness = df[key_fields].notna().sum(axis=1) / len(key_fields)
    
    # Rating confidence (based on vote count)
    confidence = pd.Series(0.5, index=df.index)
    
    if 'imdb_votes' in df.columns:
        # Normalize votes to 0-1 (assume max reasonable votes is 10M)
        confidence = (df['imdb_votes'].fillna(0) / 10_000_000).clip(0, 1)
    
    if 'movielens_rating_count' in df.columns:
        # Normalize to 0-1 (assume max is 100k ratings)
        ml_confidence = (df['movielens_rating_count'].fillna(0) / 100_000).clip(0, 1)
        confidence = confidence.combine(ml_confidence, max)  # Take max confidence
    
    # Combined weight
    popularity = df.get('popularity_score', 50) / 100
    
    df['recommendation_weight'] = (popularity * 0.6 + 
                                    data_completeness * 0.3 + 
                                    confidence * 0.1)
    
    logger.info(f"✓ Created recommendation_weight (mean: {df['recommendation_weight'].mean():.3f})")
    return df


# ============================================================================
# STEP 7: FINAL CLEANING & EXPORT
# ============================================================================

def select_and_order_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Select final columns and order them logically.
    
    Args:
        df: DataFrame
        
    Returns:
        DataFrame with selected columns in order
    """
    # Define desired columns in order
    final_columns = [
        'title',
        'year',
        'genres',
        'mood_tags',
        'complexity_tags',
        'runtime_minutes',
        'rating',  # Content rating (PG, R, etc.)
        'imdb_rating',
        'imdb_votes',
        'imdb_id',
        'movielens_avg_rating',
        'movielens_rating_count',
        'movielens_id',
        'tags',
        'cast',
        'directors',
        'available_on',
        'platforms',
        'popularity_score',
        'recommendation_weight',
    ]
    
    # Keep only columns that exist
    existing = [c for c in final_columns if c in df.columns]
    
    return df[existing]


def save_master_dataset(df: pd.DataFrame,
                       output_path: str = DatasetConfig.OUTPUT_PATH) -> None:
    """
    Save master dataset to CSV.
    
    Args:
        df: Master DataFrame
        output_path: Output file path
    """
    logger.info(f"Saving master dataset to: {output_path}")
    
    # Create output directory if needed
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    
    # Convert lists to pipe-separated strings for CSV compatibility
    df_export = df.copy()
    
    for col in ['genres', 'mood_tags', 'complexity_tags', 'tags', 'cast', 'directors']:
        if col in df_export.columns:
            df_export[col] = df_export[col].apply(
                lambda x: '|'.join(x) if isinstance(x, list) else str(x)
            )
    
    df_export.to_csv(output_path, index=False, encoding='utf-8')
    
    logger.info(f"✓ Saved {len(df_export)} rows to: {output_path}")
    logger.info(f"✓ Columns: {len(df_export.columns)}")
    logger.info(f"✓ File size: {Path(output_path).stat().st_size / 1024 / 1024:.2f} MB")


# ============================================================================
# MAIN PIPELINE
# ============================================================================

def run_pipeline(ott_path: Optional[str] = None,
                movielens_path: Optional[str] = None,
                imdb_path: Optional[str] = None,
                tags_path: Optional[str] = None,
                output_path: Optional[str] = None) -> pd.DataFrame:
    """
    Run the complete data integration pipeline.
    
    Args:
        ott_path: Path to OTT dataset (optional, defaults to config)
        movielens_path: Path to MovieLens dataset
        imdb_path: Path to IMDb dataset
        tags_path: Path to Tags dataset
        output_path: Path for output CSV
        
    Returns:
        Master DataFrame
    """
    logger.info("=" * 80)
    logger.info("MOVIE DATA INTEGRATION PIPELINE")
    logger.info(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("=" * 80)
    
    try:
        # Use provided paths or defaults
        ott_path = ott_path or DatasetConfig.OTT_DATASET_PATH
        movielens_path = movielens_path or DatasetConfig.MOVIELENS_PATH
        imdb_path = imdb_path or DatasetConfig.IMDB_PATH
        tags_path = tags_path or DatasetConfig.TAGS_PATH
        output_path = output_path or DatasetConfig.OUTPUT_PATH
        
        # ====================================================================
        # PHASE 1: LOAD DATASETS
        # ====================================================================
        logger.info("\n" + "=" * 80)
        logger.info("PHASE 1: LOADING DATASETS")
        logger.info("=" * 80)
        
        ott_df = load_ott_dataset(ott_path)
        movielens_df = load_movielens_dataset(movielens_path)
        imdb_df = load_imdb_dataset(imdb_path)
        tags_df = load_tags_dataset(tags_path)
        
        # ====================================================================
        # PHASE 2: MERGE DATASETS
        # ====================================================================
        logger.info("\n" + "=" * 80)
        logger.info("PHASE 2: MERGING DATASETS")
        logger.info("=" * 80)
        
        merged_df = merge_datasets(ott_df, movielens_df, imdb_df, tags_df)
        
        # ====================================================================
        # PHASE 3: CLEAN DATA
        # ====================================================================
        logger.info("\n" + "=" * 80)
        logger.info("PHASE 3: CLEANING DATA")
        logger.info("=" * 80)
        
        merged_df = remove_duplicates(merged_df)
        merged_df = normalize_genres_column(merged_df, 'genres')
        merged_df = fill_missing_values(merged_df)
        
        # ====================================================================
        # PHASE 4: CREATE DERIVED FIELDS
        # ====================================================================
        logger.info("\n" + "=" * 80)
        logger.info("PHASE 4: CREATING DERIVED FIELDS")
        logger.info("=" * 80)
        
        merged_df = create_popularity_score(merged_df)
        merged_df = create_mood_tags(merged_df)
        merged_df = create_complexity_tags(merged_df)
        merged_df = create_recommendation_weight(merged_df)
        
        # ====================================================================
        # PHASE 5: FINALIZE & EXPORT
        # ====================================================================
        logger.info("\n" + "=" * 80)
        logger.info("PHASE 5: FINALIZING & EXPORTING")
        logger.info("=" * 80)
        
        final_df = select_and_order_columns(merged_df)
        save_master_dataset(final_df, output_path)
        
        # ====================================================================
        # SUMMARY
        # ====================================================================
        logger.info("\n" + "=" * 80)
        logger.info("PIPELINE COMPLETE")
        logger.info("=" * 80)
        logger.info(f"✓ Master dataset: {len(final_df)} rows, {len(final_df.columns)} columns")
        logger.info(f"✓ Output: {output_path}")
        logger.info(f"✓ Duration: Complete")
        
        return final_df
    
    except Exception as e:
        logger.error(f"✗ Pipeline failed: {str(e)}", exc_info=True)
        raise


if __name__ == "__main__":
    # Run pipeline with custom or default paths
    master_df = run_pipeline()
    
    # Display sample of results
    print("\n" + "=" * 80)
    print("MASTER DATASET SAMPLE")
    print("=" * 80)
    print(master_df.head(10).to_string())
    
    print("\n" + "=" * 80)
    print("DATA TYPES & MISSING VALUES")
    print("=" * 80)
    print(master_df.info())
