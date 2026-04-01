"""
Data Validation & Quality Checking Module

Validates input datasets and checks output quality.

Usage:
    python data_validation.py
"""

import pandas as pd
import numpy as np
import logging
from pathlib import Path
from typing import Dict, List, Tuple

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# ============================================================================
# INPUT VALIDATION
# ============================================================================

class InputValidator:
    """Validates input datasets before pipeline execution."""
    
    @staticmethod
    def validate_ott_dataset(df: pd.DataFrame) -> Tuple[bool, List[str]]:
        """
        Validate OTT dataset structure.
        
        Args:
            df: DataFrame to validate
            
        Returns:
            (is_valid, list_of_errors)
        """
        errors = []
        
        # Check required columns
        required = ['title', 'genres', 'year']
        missing = [c for c in required if c not in df.columns]
        if missing:
            errors.append(f"Missing columns: {', '.join(missing)}")
        
        # Check data types
        if 'title' in df.columns:
            if df['title'].dtype != 'object':
                errors.append("Column 'title' should be string")
            if df['title'].isnull().sum() > len(df) * 0.1:
                errors.append("'title' has > 10% null values")
        
        if 'year' in df.columns:
            if not pd.api.types.is_numeric_dtype(df['year']):
                errors.append("Column 'year' should be numeric")
        
        if 'genres' in df.columns:
            if df['genres'].dtype != 'object':
                errors.append("Column 'genres' should be string")
        
        # Check data count
        if len(df) == 0:
            errors.append("Dataset is empty (0 rows)")
        
        return len(errors) == 0, errors
    
    @staticmethod
    def validate_movielens_dataset(df: pd.DataFrame) -> Tuple[bool, List[str]]:
        """
        Validate MovieLens dataset structure.
        
        Args:
            df: DataFrame to validate
            
        Returns:
            (is_valid, list_of_errors)
        """
        errors = []
        
        required = ['movieId', 'title', 'genres', 'rating']
        missing = [c for c in required if c not in df.columns]
        if missing:
            errors.append(f"Missing columns: {', '.join(missing)}")
        
        if 'rating' in df.columns:
            if not pd.api.types.is_numeric_dtype(df['rating']):
                errors.append("Column 'rating' should be numeric")
            ratings_valid = df['rating'].between(0, 5.5, inclusive='both').sum()
            if ratings_valid < len(df) * 0.9:
                errors.append("Rating values outside expected 0-5 range (>10%)")
        
        if 'movieId' in df.columns:
            if df['movieId'].isnull().sum() > 0:
                errors.append("Column 'movieId' has null values")
        
        if len(df) == 0:
            errors.append("Dataset is empty (0 rows)")
        
        return len(errors) == 0, errors
    
    @staticmethod
    def validate_imdb_dataset(df: pd.DataFrame) -> Tuple[bool, List[str]]:
        """
        Validate IMDb dataset structure.
        
        Args:
            df: DataFrame to validate
            
        Returns:
            (is_valid, list_of_errors)
        """
        errors = []
        
        required = ['tconst', 'primaryTitle', 'genres', 'averageRating', 'startYear']
        missing = [c for c in required if c not in df.columns]
        
        # Allow slight variations in column names
        if missing:
            possible_cols = df.columns.tolist()
            errors.append(
                f"Missing key columns. Expected {required}, Found {possible_cols}"
            )
        
        if 'averageRating' in df.columns:
            if not pd.api.types.is_numeric_dtype(df['averageRating']):
                errors.append("Column 'averageRating' should be numeric")
            ratings_valid = df['averageRating'].between(0, 10, inclusive='both').sum()
            if ratings_valid < len(df) * 0.9:
                errors.append("Rating values outside 0-10 range (>10%)")
        
        if len(df) == 0:
            errors.append("Dataset is empty (0 rows)")
        
        return len(errors) == 0, errors
    
    @staticmethod
    def validate_tags_dataset(df: pd.DataFrame) -> Tuple[bool, List[str]]:
        """
        Validate tags dataset structure.
        
        Args:
            df: DataFrame to validate
            
        Returns:
            (is_valid, list_of_errors)
        """
        errors = []
        
        required = ['movieId', 'tag']
        missing = [c for c in required if c not in df.columns]
        if missing:
            errors.append(f"Missing columns: {', '.join(missing)}")
        
        if 'tag' in df.columns:
            if df['tag'].isnull().sum() > len(df) * 0.05:
                errors.append("'tag' has > 5% null values")
        
        if len(df) == 0:
            errors.append("Dataset is empty (0 rows)")
        
        return len(errors) == 0, errors


# ============================================================================
# OUTPUT VALIDATION
# ============================================================================

class OutputValidator:
    """Validates output master dataset quality."""
    
    @staticmethod
    def validate_master_dataset(df: pd.DataFrame) -> Tuple[bool, List[str]]:
        """
        Validate master dataset completeness and quality.
        
        Args:
            df: Master DataFrame to validate
            
        Returns:
            (is_valid, list_of_errors)
        """
        warnings = []
        errors = []
        
        # Check required columns
        required = ['title', 'year', 'genres', 'popularity_score',
                   'mood_tags', 'complexity_tags', 'recommendation_weight']
        missing = [c for c in required if c not in df.columns]
        if missing:
            errors.append(f"Missing columns: {', '.join(missing)}")
        
        # Check row count
        if len(df) == 0:
            errors.append("Master dataset is empty")
        
        # Check for nulls
        null_pct = df.isnull().sum() / len(df) * 100
        high_null_cols = null_pct[null_pct > 20]
        if len(high_null_cols) > 0:
            warnings.append(f"Columns with >20% nulls: {high_null_cols.to_dict()}")
        
        # Check popularity_score range
        if 'popularity_score' in df.columns:
            out_of_range = (
                (df['popularity_score'] < 0) | 
                (df['popularity_score'] > 100)
            ).sum()
            if out_of_range > 0:
                warnings.append(f"{out_of_range} popularity_scores outside 0-100 range")
        
        # Check recommendation_weight range
        if 'recommendation_weight' in df.columns:
            out_of_range = (
                (df['recommendation_weight'] < 0) | 
                (df['recommendation_weight'] > 1)
            ).sum()
            if out_of_range > 0:
                warnings.append(f"{out_of_range} recommendation_weights outside 0-1 range")
        
        # Check duplicates
        if 'title' in df.columns and 'year' in df.columns:
            dups = df.duplicated(subset=['title', 'year']).sum()
            if dups > 0:
                warnings.append(f"{dups} duplicate title+year combinations")
        
        # Check list columns are pipe-separated strings
        list_cols = ['genres', 'mood_tags', 'complexity_tags', 'tags']
        for col in list_cols:
            if col in df.columns:
                if not pd.api.types.is_string_dtype(df[col]):
                    warnings.append(f"Column '{col}' should be string (not {df[col].dtype})")
        
        is_valid = len(errors) == 0
        all_issues = errors + warnings
        
        return is_valid, all_issues
    
    @staticmethod
    def check_data_quality(df: pd.DataFrame) -> Dict:
        """
        Generate data quality report.
        
        Args:
            df: DataFrame to analyze
            
        Returns:
            Dictionary of quality metrics
        """
        report = {
            'total_rows': len(df),
            'total_columns': len(df.columns),
            'duplicate_titles': df.duplicated(subset=['title']).sum() if 'title' in df.columns else 0,
            'null_percentages': (df.isnull().sum() / len(df) * 100).to_dict(),
            'completeness_score': (df.notna().sum() / len(df) / len(df.columns) * 100).mean(),
        }
        
        if 'popularity_score' in df.columns:
            report['popularity_score'] = {
                'min': df['popularity_score'].min(),
                'max': df['popularity_score'].max(),
                'mean': df['popularity_score'].mean(),
                'median': df['popularity_score'].median(),
            }
        
        if 'genres' in df.columns:
            total_genres = df['genres'].str.split('|').apply(len).sum()
            report['genre_stats'] = {
                'total_genre_assignments': total_genres,
                'avg_genres_per_movie': total_genres / len(df),
            }
        
        if 'mood_tags' in df.columns:
            total_moods = df['mood_tags'].str.split('|').apply(len).sum()
            report['mood_stats'] = {
                'total_mood_tags': total_moods,
                'avg_moods_per_movie': total_moods / len(df),
            }
        
        return report


# ============================================================================
# COMPARISON UTILITIES
# ============================================================================

class DatasetComparison:
    """Compare input and output datasets."""
    
    @staticmethod
    def compare_sources(ott: pd.DataFrame,
                       movielens: pd.DataFrame,
                       imdb: pd.DataFrame,
                       master: pd.DataFrame) -> Dict:
        """
        Compare input and output datasets.
        
        Args:
            ott: OTT dataset
            movielens: MovieLens dataset
            imdb: IMDb dataset
            master: Master dataset
            
        Returns:
            Comparison report
        """
        return {
            'ott_rows': len(ott),
            'movielens_rows': len(movielens),
            'imdb_rows': len(imdb),
            'master_rows': len(master),
            'master_vs_ott': f"{len(master)/len(ott)*100:.1f}%" if len(ott) > 0 else "N/A",
            'deduplication_loss': len(ott) - len(master),
            'merge_success_rate': f"{len(master)/max(len(ott), 1)*100:.1f}%",
        }


# ============================================================================
# REPORTING
# ============================================================================

def print_validation_report(df: pd.DataFrame, name: str) -> bool:
    """
    Print validation report for a dataset.
    
    Args:
        df: DataFrame to validate
        name: Dataset name
        
    Returns:
        True if valid, False if errors found
    """
    logger.info(f"\n{'='*80}")
    logger.info(f"VALIDATING: {name}")
    logger.info(f"{'='*80}")
    
    # Select validator
    if 'title' in df.columns and 'available_on' in df.columns:
        validator = InputValidator()
        is_valid, issues = validator.validate_ott_dataset(df)
    elif 'rating' in df.columns and 'timestamp' in df.columns:
        validator = InputValidator()
        is_valid, issues = validator.validate_movielens_dataset(df)
    elif 'tconst' in df.columns or 'primaryTitle' in df.columns:
        validator = InputValidator()
        is_valid, issues = validator.validate_imdb_dataset(df)
    elif 'tag' in df.columns:
        validator = InputValidator()
        is_valid, issues = validator.validate_tags_dataset(df)
    else:
        is_valid, issues = OutputValidator().validate_master_dataset(df)
    
    # Print results
    logger.info(f"Rows: {len(df)} | Columns: {len(df.columns)}")
    
    if is_valid:
        logger.info("✓ VALID")
    else:
        logger.error("✗ INVALID - Issues found:")
        for issue in issues:
            logger.error(f"  - {issue}")
    
    return is_valid


def print_quality_report(df: pd.DataFrame, name: str = "Dataset") -> None:
    """
    Print quality metrics for a dataset.
    
    Args:
        df: DataFrame
        name: Dataset name
    """
    logger.info(f"\n{'='*80}")
    logger.info(f"QUALITY REPORT: {name}")
    logger.info(f"{'='*80}")
    
    report = OutputValidator.check_data_quality(df)
    
    logger.info(f"Rows: {report['total_rows']}")
    logger.info(f"Columns: {report['total_columns']}")
    logger.info(f"Completeness Score: {report['completeness_score']:.1f}%")
    
    if 'popularity_score' in report:
        ps = report['popularity_score']
        logger.info(f"Popularity Score - Mean: {ps['mean']:.1f}, Range: {ps['min']:.1f}-{ps['max']:.1f}")
    
    if 'genre_stats' in report:
        gs = report['genre_stats']
        logger.info(f"Genres - Total: {gs['total_genre_assignments']}, Avg per movie: {gs['avg_genres_per_movie']:.1f}")
    
    if 'mood_stats' in report:
        ms = report['mood_stats']
        logger.info(f"Mood Tags - Total: {ms['total_mood_tags']}, Avg per movie: {ms['avg_moods_per_movie']:.1f}")
    
    logger.info("\nNull Percentages by Column:")
    for col, pct in sorted(report['null_percentages'].items(), key=lambda x: x[1], reverse=True)[:5]:
        if pct > 0:
            logger.info(f"  {col}: {pct:.1f}%")


if __name__ == "__main__":
    # Example: Validate input and output datasets
    
    logger.info("\n" + "="*80)
    logger.info("DATA VALIDATION UTILITY")
    logger.info("="*80)
    
    # Validate inputs
    try:
        ott = pd.read_csv('./data/ott_metadata.csv')
        print_validation_report(ott, "OTT Dataset")
        print_quality_report(ott, "OTT Dataset")
    except FileNotFoundError:
        logger.warning("OTT dataset not found")
    
    try:
        ml = pd.read_csv('./data/movielens.csv')
        print_validation_report(ml, "MovieLens Dataset")
        print_quality_report(ml, "MovieLens Dataset")
    except FileNotFoundError:
        logger.warning("MovieLens dataset not found")
    
    try:
        imdb = pd.read_csv('./data/imdb.tsv', sep='\t', na_values=['\\N'])
        print_validation_report(imdb, "IMDb Dataset")
        print_quality_report(imdb, "IMDb Dataset")
    except FileNotFoundError:
        logger.warning("IMDb dataset not found")
    
    try:
        tags = pd.read_csv('./data/tags.csv')
        print_validation_report(tags, "Tags Dataset")
        print_quality_report(tags, "Tags Dataset")
    except FileNotFoundError:
        logger.warning("Tags dataset not found")
    
    # Validate output
    try:
        master = pd.read_csv('./output/movies_master.csv')
        print_validation_report(master, "Master Dataset")
        print_quality_report(master, "Master Dataset")
    except FileNotFoundError:
        logger.warning("Master dataset not found - run pipeline first")
    
    logger.info("\n" + "="*80)
    logger.info("VALIDATION COMPLETE")
    logger.info("="*80)
