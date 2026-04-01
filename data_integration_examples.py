"""
Data Integration Pipeline - Example Data Generators

Generates realistic mock datasets for testing and demonstration.
Use these to test the pipeline before connecting to real data.

Run standalone:
    python data_integration_examples.py

This creates sample CSV files in ./data/ directory.
"""

import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime, timedelta
import random
import logging

# ============================================================================
# LOGGING
# ============================================================================

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# ============================================================================
# SAMPLE DATA DEFINITIONS
# ============================================================================

MOVIES = [
    {'title': 'Inception', 'year': 2010, 'genre': 'Sci-Fi|Action|Thriller'},
    {'title': 'The Shawshank Redemption', 'year': 1994, 'genre': 'Drama'},
    {'title': 'The Dark Knight', 'year': 2008, 'genre': 'Action|Crime|Drama'},
    {'title': 'Forrest Gump', 'year': 1994, 'genre': 'Drama|Romance'},
    {'title': 'Pulp Fiction', 'year': 1994, 'genre': 'Crime|Drama'},
    {'title': 'The Matrix', 'year': 1999, 'genre': 'Action|Sci-Fi'},
    {'title': 'Fight Club', 'year': 1999, 'genre': 'Drama|Thriller'},
    {'title': 'Goodfellas', 'year': 1990, 'genre': 'Crime|Drama'},
    {'title': 'The Godfather', 'year': 1972, 'genre': 'Crime|Drama'},
    {'title': 'Interstellar', 'year': 2014, 'genre': 'Adventure|Sci-Fi|Drama'},
    {'title': 'Breaking Bad', 'year': 2008, 'genre': 'Crime|Drama'},
    {'title': 'Game of Thrones', 'year': 2011, 'genre': 'Adventure|Drama|Fantasy'},
    {'title': 'The Office', 'year': 2005, 'genre': 'Comedy'},
    {'title': 'Stranger Things', 'year': 2016, 'genre': 'Drama|Fantasy|Horror'},
    {'title': 'The Crown', 'year': 2016, 'genre': 'Biography|Drama|History'},
    {'title': 'Sherlock', 'year': 2010, 'genre': 'Crime|Drama|Mystery'},
    {'title': 'Daredevil', 'year': 2015, 'genre': 'Action|Crime|Drama'},
]

PLATFORMS = ['Netflix', 'Prime Video', 'Disney+', 'HBO Max', 'Hulu']
TAGS_POOL = [
    'emotional', 'thrilling', 'compelling', 'witty', 'dark',
    'suspenseful', 'intense', 'thought-provoking', 'atmospheric',
    'visually stunning', 'great acting', 'good plot', 'character driven'
]

IMDB_RATINGS = {
    'Inception': 8.8,
    'The Shawshank Redemption': 9.3,
    'The Dark Knight': 9.0,
    'Forrest Gump': 8.8,
    'Pulp Fiction': 8.9,
    'The Matrix': 8.7,
    'Fight Club': 8.8,
    'Goodfellas': 8.7,
    'The Godfather': 9.2,
    'Interstellar': 8.6,
    'Breaking Bad': 9.5,
    'Game of Thrones': 9.2,
    'The Office': 9.0,
    'Stranger Things': 8.7,
    'The Crown': 8.6,
    'Sherlock': 9.1,
    'Daredevil': 8.0,
}


# ============================================================================
# GENERATOR FUNCTIONS
# ============================================================================

def generate_ott_dataset(num_movies: int = 100, 
                        output_path: str = './data/ott_metadata.csv') -> pd.DataFrame:
    """
    Generate OTT (Over-the-Top) metadata dataset.
    
    CSV Columns:
    - title: Movie/show title
    - year: Release year
    - genres: Pipe-separated genres
    - runtime_minutes: Duration (or 0 for series)
    - rating: Content rating (G, PG, PG-13, R, etc.)
    - imdb_rating: IMDb score
    - available_on: Pipe-separated platform list
    
    Args:
        num_movies: Number of movies to generate
        output_path: Output CSV path
        
    Returns:
        Generated DataFrame
    """
    logger.info(f"Generating OTT dataset ({num_movies} rows)...")
    
    data = []
    
    # Use sample movies and repeat/vary as needed
    for i in range(num_movies):
        movie = MOVIES[i % len(MOVIES)]
        
        # Add some variation
        is_series = random.random() < 0.3
        platforms = random.sample(PLATFORMS, k=random.randint(1, 4))
        runtime = 0 if is_series else random.randint(90, 200)
        ratings = ['G', 'PG', 'PG-13', 'R', 'NC-17']
        rating = random.choice(ratings)
        
        imdb_rating = IMDB_RATINGS.get(movie['title'], 7.0)
        imdb_rating += random.uniform(-0.2, 0.2)  # Add noise
        imdb_rating = max(0, min(10, imdb_rating))  # Clamp 0-10
        
        data.append({
            'title': f"{movie['title']} ({movie['year']})" if i < len(MOVIES) else f"{movie['title']} V{i//len(MOVIES)}",
            'year': movie['year'],
            'genres': movie['genre'],
            'runtime_minutes': runtime,
            'rating': rating,
            'imdb_rating': round(imdb_rating, 1),
            'available_on': '|'.join(platforms),
            'type': 'series' if is_series else 'movie',
        })
    
    df = pd.DataFrame(data)
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    logger.info(f"✓ Saved {len(df)} rows to {output_path}")
    
    return df


def generate_movielens_dataset(num_ratings: int = 500,
                              output_path: str = './data/movielens.csv') -> pd.DataFrame:
    """
    Generate MovieLens ratings dataset.
    
    CSV Columns:
    - userId: User ID
    - movieId: MovieId
    - title: Movie title (with year)
    - genres: Pipe-separated genres
    - rating: User rating (0.5-5.0)
    - timestamp: Rating timestamp
    
    Args:
        num_ratings: Number of ratings to generate
        output_path: Output CSV path
        
    Returns:
        Generated DataFrame
    """
    logger.info(f"Generating MovieLens dataset ({num_ratings} rows)...")
    
    data = []
    base_date = datetime(2020, 1, 1)
    
    for i in range(num_ratings):
        movie = random.choice(MOVIES)
        user_id = random.randint(1, 1000)
        rating = round(random.choice([0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0]), 1)
        
        # Nudge rating toward IMDb rating
        imdb_rating = IMDB_RATINGS.get(movie['title'], 7.0)
        if random.random() < 0.6:  # 60% correlation with IMDb
            rating = round(imdb_rating / 2, 1)  # Convert 0-10 to 0-5
        
        timestamp = int((base_date + timedelta(days=random.randint(1, 1461))).timestamp())
        
        data.append({
            'userId': user_id,
            'movieId': i % len(MOVIES) + 1,
            'title': f"{movie['title']} ({movie['year']})",
            'genres': movie['genre'],
            'rating': rating,
            'timestamp': timestamp,
        })
    
    df = pd.DataFrame(data)
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    logger.info(f"✓ Saved {len(df)} rows to {output_path}")
    
    return df


def generate_imdb_dataset(num_movies: int = 100,
                         output_path: str = './data/imdb.tsv') -> pd.DataFrame:
    """
    Generate IMDb dataset (TSV format).
    
    TSV Columns:
    - tconst: IMDb ID (tt0000001, etc.)
    - primaryTitle: Title
    - genres: Pipe-separated genres
    - startYear: Year
    - runtimeMinutes: Duration
    - averageRating: IMDb rating (0-10)
    - numVotes: Number of votes
    
    Args:
        num_movies: Number of movies
        output_path: Output TSV path
        
    Returns:
        Generated DataFrame
    """
    logger.info(f"Generating IMDb dataset ({num_movies} rows)...")
    
    data = []
    
    for i in range(num_movies):
        movie = MOVIES[i % len(MOVIES)]
        imdb_id = f"tt{str(1000000 + i).zfill(7)}"
        imdb_rating = IMDB_RATINGS.get(movie['title'], 7.0)
        imdb_rating += random.uniform(-0.3, 0.3)
        imdb_rating = max(0, min(10, imdb_rating))
        
        data.append({
            'tconst': imdb_id,
            'primaryTitle': movie['title'],
            'genres': movie['genre'],
            'startYear': movie['year'],
            'runtimeMinutes': random.randint(90, 180),
            'averageRating': round(imdb_rating, 1),
            'numVotes': random.randint(10000, 1000000),
        })
    
    df = pd.DataFrame(data)
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, sep='\t', index=False)
    logger.info(f"✓ Saved {len(df)} rows to {output_path}")
    
    return df


def generate_tags_dataset(num_tags: int = 300,
                         output_path: str = './data/tags.csv') -> pd.DataFrame:
    """
    Generate tags dataset.
    
    CSV Columns:
    - movieId: MovieId (from MovieLens)
    - tag: Tag text
    - relevance: Relevance score (0-1)
    
    Args:
        num_tags: Number of tags
        output_path: Output CSV path
        
    Returns:
        Generated DataFrame
    """
    logger.info(f"Generating tags dataset ({num_tags} rows)...")
    
    data = []
    
    for i in range(num_tags):
        movie_id = random.randint(1, len(MOVIES))
        tag = random.choice(TAGS_POOL)
        relevance = round(random.uniform(0.5, 1.0), 2)
        
        data.append({
            'movieId': movie_id,
            'tag': tag,
            'relevance': relevance,
        })
    
    df = pd.DataFrame(data)
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    logger.info(f"✓ Saved {len(df)} rows to {output_path}")
    
    return df


def generate_all_datasets(output_dir: str = './data/') -> dict:
    """
    Generate all sample datasets.
    
    Args:
        output_dir: Directory to save datasets
        
    Returns:
        Dictionary of generated DataFrames
    """
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    logger.info("=" * 80)
    logger.info("GENERATING SAMPLE DATASETS")
    logger.info("=" * 80 + "\n")
    
    datasets = {
        'ott': generate_ott_dataset(
            num_movies=100,
            output_path=f'{output_dir}ott_metadata.csv'
        ),
        'movielens': generate_movielens_dataset(
            num_ratings=500,
            output_path=f'{output_dir}movielens.csv'
        ),
        'imdb': generate_imdb_dataset(
            num_movies=100,
            output_path=f'{output_dir}imdb.tsv'
        ),
        'tags': generate_tags_dataset(
            num_tags=300,
            output_path=f'{output_dir}tags.csv'
        ),
    }
    
    logger.info("\n" + "=" * 80)
    logger.info("DATASETS GENERATED")
    logger.info("=" * 80)
    logger.info(f"Output directory: {output_dir}")
    logger.info(f"Files created: {len(datasets)}")
    
    return datasets


# ============================================================================
# INSPECTION UTILITIES
# ============================================================================

def inspect_dataset(df: pd.DataFrame, name: str) -> None:
    """
    Print inspection info for a dataset.
    
    Args:
        df: DataFrame
        name: Dataset name
    """
    print(f"\n{'='*80}")
    print(f"{name.upper()} DATASET")
    print(f"{'='*80}")
    print(f"Shape: {df.shape[0]} rows × {df.shape[1]} columns")
    print(f"\nColumns: {', '.join(df.columns)}")
    print(f"\nData Types:\n{df.dtypes}")
    print(f"\nMissing Values:\n{df.isnull().sum()}")
    print(f"\nSample:\n{df.head(3)}")


if __name__ == "__main__":
    # Generate all sample datasets
    datasets = generate_all_datasets()
    
    # Inspect each
    for name, df in datasets.items():
        inspect_dataset(df, name)
    
    logger.info("\n✓ All sample datasets generated successfully!")
    logger.info("Now run: python data_integration_pipeline.py")
