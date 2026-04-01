"""
Example usages and tests for the Hybrid Recommendation Engine.

Demonstrates:
1. Creating mock data
2. Running recommendations
3. Analyzing results
4. Integration with different data sources
5. Preparing for LLM enhancement

Author: CinemaMatch
Version: 1.0.0
"""

import pandas as pd
import numpy as np
from datetime import datetime
from typing import List

from .recommendation_engine import (
    UserPreferences,
    PsychometricProfile,
    UserFeedback,
    TitleMetadata,
    HybridRecommendationEngine,
    RecommendationEngineWithPandas,
    RecommendationResult,
)


# ==================== Mock Data Generators ====================

def create_sample_user_preferences() -> UserPreferences:
    """Create a sample user with explicit preferences."""
    return UserPreferences(
        user_id="user_001",
        country="US",
        subscribed_platforms=["Netflix", "Prime Video", "HBO Max"],
        favorite_genres=["Action", "Sci-Fi", "Thriller", "Drama"],
        preferred_languages=["English", "Spanish"],
        preferred_content_types=["movie", "series"],
    )


def create_sample_psychometric() -> PsychometricProfile:
    """Create a sample psychometric profile (user is moderately energized, happy mood)."""
    return PsychometricProfile(
        user_id="user_001",
        energy_level=7.0,  # Energetic
        emotional_mood=7.5,  # Happy, light
        attention_span=8.0,  # High focus, can handle complex plots
        social_context="alone",  # Watching solo
        time_commitment=7.0,  # Has decent time, can watch movie or series
    )


def create_sample_feedback() -> UserFeedback:
    """Create sample user feedback history."""
    return UserFeedback(
        user_id="user_001",
        liked_titles=["tt0111161", "tt0068646", "tt0050083"],  # Shawshank, Godfather, 12 Angry Men
        disliked_titles=["tt0063522"],  # Generic bad movie
        skipped_titles=["tt0123456", "tt0234567"],
    )


def create_sample_catalog() -> List[TitleMetadata]:
    """Create a sample movie catalog (20 titles)."""
    return [
        TitleMetadata(
            title_id="tt1375666",
            title="Inception",
            content_type="movie",
            genres=["Sci-Fi", "Action", "Thriller"],
            mood_tags=["intense", "mind-bending", "dark"],
            complexity_tags=["complex", "philosophical"],
            languages=["English", "French"],
            runtime_minutes=148,
            num_episodes=None,
            directors=["Christopher Nolan"],
            cast=["Leonardo DiCaprio", "Marion Cotillard"],
            year=2010,
            imdb_rating=8.8,
            available_platforms=["Netflix", "Prime Video"],
            available_country="US",
            popularity_score=95.0,
        ),
        TitleMetadata(
            title_id="tt0816692",
            title="Interstellar",
            content_type="movie",
            genres=["Sci-Fi", "Drama", "Adventure"],
            mood_tags=["epic", "emotional", "hopeful"],
            complexity_tags=["complex", "philosophical"],
            languages=["English"],
            runtime_minutes=169,
            num_episodes=None,
            directors=["Christopher Nolan"],
            cast=["Matthew McConaughey", "Anne Hathaway"],
            year=2014,
            imdb_rating=8.6,
            available_platforms=["Netflix", "Paramount+"],
            available_country="US",
            popularity_score=92.0,
        ),
        TitleMetadata(
            title_id="tt0137523",
            title="Fight Club",
            content_type="movie",
            genres=["Drama", "Thriller"],
            mood_tags=["dark", "intense", "provocative"],
            complexity_tags=["complex", "psychological"],
            languages=["English"],
            runtime_minutes=139,
            num_episodes=None,
            directors=["David Fincher"],
            cast=["Brad Pitt", "Edward Norton"],
            year=1999,
            imdb_rating=8.8,
            available_platforms=["HBO Max", "Prime Video"],
            available_country="US",
            popularity_score=94.0,
        ),
        TitleMetadata(
            title_id="tt0111161",
            title="The Shawshank Redemption",
            content_type="movie",
            genres=["Drama"],
            mood_tags=["hopeful", "emotional", "uplifting"],
            complexity_tags=["simple", "character-driven"],
            languages=["English"],
            runtime_minutes=142,
            num_episodes=None,
            directors=["Frank Darabont"],
            cast=["Tim Robbins", "Morgan Freeman"],
            year=1994,
            imdb_rating=9.3,
            available_platforms=["Netflix"],
            available_country="US",
            popularity_score=98.0,
        ),
        TitleMetadata(
            title_id="tt0068646",
            title="The Godfather",
            content_type="movie",
            genres=["Drama", "Crime"],
            mood_tags=["dark", "intense"],
            complexity_tags=["complex", "epic"],
            languages=["English", "Italian"],
            runtime_minutes=175,
            num_episodes=None,
            directors=["Francis Ford Coppola"],
            cast=["Marlon Brando", "Al Pacino"],
            year=1972,
            imdb_rating=9.2,
            available_platforms=["Paramount+", "Prime Video"],
            available_country="US",
            popularity_score=97.0,
        ),
        TitleMetadata(
            title_id="tt4154756",
            title="Avengers: Endgame",
            content_type="movie",
            genres=["Action", "Adventure", "Sci-Fi"],
            mood_tags=["epic", "emotional", "intense"],
            complexity_tags=["complex", "action-packed"],
            languages=["English"],
            runtime_minutes=181,
            num_episodes=None,
            directors=["Anthony and Joe Russo"],
            cast=["Robert Downey Jr.", "Chris Evans"],
            year=2019,
            imdb_rating=8.4,
            available_platforms=["Disney+", "Prime Video"],
            available_country="US",
            popularity_score=96.0,
        ),
        TitleMetadata(
            title_id="tt0133093",
            title="The Matrix",
            content_type="movie",
            genres=["Sci-Fi", "Action"],
            mood_tags=["mind-bending", "dark", "intense"],
            complexity_tags=["complex", "philosophical"],
            languages=["English"],
            runtime_minutes=136,
            num_episodes=None,
            directors=["Lana Wachowski", "Lilly Wachowski"],
            cast=["Keanu Reeves", "Laurence Fishburne"],
            year=1999,
            imdb_rating=8.7,
            available_platforms=["HBO Max"],
            available_country="US",
            popularity_score=93.0,
        ),
        TitleMetadata(
            title_id="tt0109830",
            title="Forrest Gump",
            content_type="movie",
            genres=["Drama", "Comedy"],
            mood_tags=["light", "hopeful", "heartwarming"],
            complexity_tags=["simple", "character-driven"],
            languages=["English"],
            runtime_minutes=142,
            num_episodes=None,
            directors=["Robert Zemeckis"],
            cast=["Tom Hanks", "Sally Field"],
            year=1994,
            imdb_rating=8.8,
            available_platforms=["Netflix", "Prime Video"],
            available_country="US",
            popularity_score=91.0,
        ),
        TitleMetadata(
            title_id="tt0468569",
            title="The Dark Knight",
            content_type="movie",
            genres=["Action", "Crime", "Drama"],
            mood_tags=["dark", "intense", "psychological"],
            complexity_tags=["complex", "psychological"],
            languages=["English"],
            runtime_minutes=152,
            num_episodes=None,
            directors=["Christopher Nolan"],
            cast=["Christian Bale", "Heath Ledger"],
            year=2008,
            imdb_rating=9.0,
            available_platforms=["HBO Max", "Prime Video"],
            available_country="US",
            popularity_score=95.0,
        ),
        TitleMetadata(
            title_id="tt3896198",
            title="The Grand Budapest Hotel",
            content_type="movie",
            genres=["Adventure", "Comedy", "Crime"],
            mood_tags=["whimsical", "light", "artistic"],
            complexity_tags=["simple", "stylized"],
            languages=["English"],
            runtime_minutes=99,
            num_episodes=None,
            directors=["Wes Anderson"],
            cast=["Ralph Fiennes", "Tony Revolori"],
            year=2014,
            imdb_rating=8.1,
            available_platforms=["Netflix"],
            available_country="US",
            popularity_score=85.0,
        ),
        # Series examples
        TitleMetadata(
            title_id="tt0944947",
            title="Game of Thrones",
            content_type="series",
            genres=["Drama", "Fantasy", "Action"],
            mood_tags=["dark", "intense", "political"],
            complexity_tags=["complex", "epic"],
            languages=["English"],
            runtime_minutes=0,
            num_episodes=73,
            directors=["Multiple"],
            cast=["Emilia Clarke", "Kit Harington"],
            year=2011,
            imdb_rating=9.2,
            available_platforms=["HBO Max"],
            available_country="US",
            popularity_score=99.0,
        ),
        TitleMetadata(
            title_id="tt0903747",
            title="Breaking Bad",
            content_type="series",
            genres=["Drama", "Crime", "Thriller"],
            mood_tags=["dark", "intense", "psychological"],
            complexity_tags=["complex", "character-driven"],
            languages=["English", "Spanish"],
            runtime_minutes=0,
            num_episodes=62,
            directors=["Vince Gilligan"],
            cast=["Bryan Cranston", "Aaron Paul"],
            year=2008,
            imdb_rating=9.5,
            available_platforms=["Netflix"],
            available_country="US",
            popularity_score=98.0,
        ),
        TitleMetadata(
            title_id="tt1475582",
            title="Sherlock",
            content_type="series",
            genres=["Crime", "Drama", "Thriller"],
            mood_tags=["intellectual", "dark"],
            complexity_tags=["complex", "puzzle-based"],
            languages=["English"],
            runtime_minutes=0,
            num_episodes=13,
            directors=["Mark Gatiss", "Paul McGuigan"],
            cast=["Benedict Cumberbatch", "Martin Freeman"],
            year=2010,
            imdb_rating=9.1,
            available_platforms=["Netflix", "Prime Video"],
            available_country="US",
            popularity_score=90.0,
        ),
        TitleMetadata(
            title_id="tt2488496",
            title="The Crown",
            content_type="series",
            genres=["Biography", "Drama", "History"],
            mood_tags=["elegant", "dramatic"],
            complexity_tags=["complex", "historical"],
            languages=["English"],
            runtime_minutes=0,
            num_episodes=50,
            directors=["Multiple"],
            cast=["Claire Foy", "Olivia Colman"],
            year=2016,
            imdb_rating=8.6,
            available_platforms=["Netflix"],
            available_country="US",
            popularity_score=89.0,
        ),
        TitleMetadata(
            title_id="tt0790736",
            title="The Office",
            content_type="series",
            genres=["Comedy", "Drama"],
            mood_tags=["light", "humorous", "heartwarming"],
            complexity_tags=["simple", "character-driven"],
            languages=["English"],
            runtime_minutes=0,
            num_episodes=201,
            directors=["Multiple"],
            cast=["Steve Carell", "Rainn Wilson"],
            year=2005,
            imdb_rating=9.0,
            available_platforms=["Netflix", "Peacock"],
            available_country="US",
            popularity_score=88.0,
        ),
        TitleMetadata(
            title_id="tt0108778",
            title="Friends",
            content_type="series",
            genres=["Comedy", "Romance"],
            mood_tags=["light", "funny", "heartwarming"],
            complexity_tags=["simple", "lighthearted"],
            languages=["English"],
            runtime_minutes=0,
            num_episodes=236,
            directors=["Multiple"],
            cast=["Jennifer Aniston", "Brad Pitt"],
            year=1994,
            imdb_rating=8.9,
            available_platforms=["HBO Max", "Netflix"],
            available_country="US",
            popularity_score=87.0,
        ),
        TitleMetadata(
            title_id="tt0285331",
            title="Daredevil",
            content_type="series",
            genres=["Action", "Crime", "Drama"],
            mood_tags=["dark", "intense"],
            complexity_tags=["complex", "action-packed"],
            languages=["English"],
            runtime_minutes=0,
            num_episodes=39,
            directors=["Multiple"],
            cast=["Charlie Cox", "Deborah Ann Woll"],
            year=2015,
            imdb_rating=8.6,
            available_platforms=["Netflix"],
            available_country="US",
            popularity_score=84.0,
        ),
    ]


# ==================== Example 1: Basic Recommendation ====================

def example_basic_recommendation():
    """Run a basic recommendation for a single user."""
    print("\n" + "="*60)
    print("EXAMPLE 1: Basic Recommendation")
    print("="*60)
    
    # Setup
    engine = HybridRecommendationEngine()
    user_prefs = create_sample_user_preferences()
    psychometric = create_sample_psychometric()
    feedback = create_sample_feedback()
    catalog = create_sample_catalog()
    
    # Generate recommendations
    recommendations = engine.recommend(
        user_prefs=user_prefs,
        psychometric=psychometric,
        feedback=feedback,
        catalog=catalog,
        top_k=10
    )
    
    # Display results
    print(f"\nTop 10 Recommendations for {user_prefs.user_id}:")
    print(f"Current state: Energy={psychometric.energy_level}, Mood={psychometric.emotional_mood}")
    print(f"Attention={psychometric.attention_span}, Time={psychometric.time_commitment}\n")
    
    for rec in recommendations:
        print(f"{rec.rank}. {rec.title}")
        print(f"   Score: {rec.match_score:.1f}/100")
        print(f"   Reasoning: {rec.explanation}")
        print(f"   Components: {', '.join(f'{k}={v:.0f}' for k, v in rec.components.items())}")
        print()
    
    return recommendations


# ==================== Example 2: Different Psychometric States ====================

def example_psychometric_variations():
    """Show how recommendations change based on psychometric state."""
    print("\n" + "="*60)
    print("EXAMPLE 2: Recommendations by Psychometric State")
    print("="*60)
    
    engine = HybridRecommendationEngine()
    user_prefs = create_sample_user_preferences()
    feedback = create_sample_feedback()
    catalog = create_sample_catalog()
    
    # Test different psychometric states
    states = [
        ("Tired and Sad", PsychometricProfile(
            user_id="user_001",
            energy_level=2.0,  # Very tired
            emotional_mood=3.0,  # Sad
            attention_span=3.0,  # Low focus
            social_context="alone",
            time_commitment=2.0,  # Very limited time
        )),
        ("Energetic and Happy", PsychometricProfile(
            user_id="user_001",
            energy_level=9.0,  # Very energetic
            emotional_mood=9.0,  # Very happy
            attention_span=9.0,  # Hyper-focused
            social_context="alone",
            time_commitment=9.0,  # Lots of time
        )),
        ("Family Time", PsychometricProfile(
            user_id="user_001",
            energy_level=6.0,
            emotional_mood=7.0,
            attention_span=6.0,
            social_context="kids",
            time_commitment=5.0,
        )),
    ]
    
    for state_name, psychometric in states:
        print(f"\n--- {state_name} ---")
        recommendations = engine.recommend(
            user_prefs=user_prefs,
            psychometric=psychometric,
            feedback=feedback,
            catalog=catalog,
            top_k=3
        )
        
        for rec in recommendations:
            print(f"  {rec.rank}. {rec.title} ({rec.match_score:.0f})")


# ==================== Example 3: Pandas Vectorized Processing ====================

def example_pandas_processing():
    """Use pandas-optimized version for faster catalog scoring."""
    print("\n" + "="*60)
    print("EXAMPLE 3: Pandas Vectorized Processing")
    print("="*60)
    
    # Create catalog as DataFrame
    catalog = create_sample_catalog()
    catalog_data = []
    
    for title in catalog:
        catalog_data.append({
            'title_id': title.title_id,
            'title': title.title,
            'content_type': title.content_type,
            'genres': title.genres,
            'mood_tags': title.mood_tags,
            'complexity_tags': title.complexity_tags,
            'languages': title.languages,
            'runtime_minutes': title.runtime_minutes,
            'imdb_rating': title.imdb_rating,
            'available_platforms': title.available_platforms,
            'available_country': title.available_country,
            'popularity_score': title.popularity_score,
        })
    
    catalog_df = pd.DataFrame(catalog_data)
    
    # Setup
    engine = HybridRecommendationEngine()
    pandas_engine = RecommendationEngineWithPandas(engine)
    user_prefs = create_sample_user_preferences()
    psychometric = create_sample_psychometric()
    feedback = create_sample_feedback()
    
    # Score catalog
    scored = pandas_engine.score_catalog_for_user(
        user_prefs=user_prefs,
        psychometric=psychometric,
        feedback=feedback,
        catalog_df=catalog_df
    )
    
    print(f"\nCatalog scoring results:")
    print(scored[['title', 'pref_score', 'psych_score', 'total_score']].head(10))


# ==================== Example 4: Analyze Recommendation Components ====================

def example_component_analysis():
    """Analyze which components drive recommendations."""
    print("\n" + "="*60)
    print("EXAMPLE 4: Component Analysis")
    print("="*60)
    
    engine = HybridRecommendationEngine()
    user_prefs = create_sample_user_preferences()
    psychometric = create_sample_psychometric()
    feedback = create_sample_feedback()
    catalog = create_sample_catalog()
    
    recommendations = engine.recommend(
        user_prefs=user_prefs,
        psychometric=psychometric,
        feedback=feedback,
        catalog=catalog,
        top_k=20
    )
    
    # Aggregate component contributions
    component_totals = {
        'explicit_preferences': 0,
        'psychometric_fit': 0,
        'feedback_boost': 0,
        'content_quality': 0,
    }
    
    for rec in recommendations:
        for component, score in rec.components.items():
            if component in component_totals:
                component_totals[component] += score
    
    print("\nComponent contributions to top 20 recommendations:")
    for component, total in sorted(component_totals.items(), key=lambda x: x[1], reverse=True):
        avg = total / len(recommendations)
        print(f"  {component:25s}: {avg:6.1f} avg (total: {total:.0f})")


# ==================== Example 5: Export for LLM Reranking ====================

def example_llm_preparation():
    """Prepare recommendations for LLM reranking."""
    print("\n" + "="*60)
    print("EXAMPLE 5: Preparing for LLM Reranking")
    print("="*60)
    
    engine = HybridRecommendationEngine()
    user_prefs = create_sample_user_preferences()
    psychometric = create_sample_psychometric()
    feedback = create_sample_feedback()
    catalog = create_sample_catalog()
    
    recommendations = engine.recommend(
        user_prefs=user_prefs,
        psychometric=psychometric,
        feedback=feedback,
        catalog=catalog,
        top_k=10
    )
    
    # Create user profile summary for LLM
    user_summary = f"""
User Profile:
- Genres: {', '.join(user_prefs.favorite_genres)}
- Platforms: {', '.join(user_prefs.subscribed_platforms)}
- Languages: {', '.join(user_prefs.preferred_languages)}
- Current state: Energy {psychometric.energy_level}/10, Mood {psychometric.emotional_mood}/10
- Attention span: {psychometric.attention_span}/10
- Time available: {psychometric.time_commitment}/10
- Context: {psychometric.social_context}
"""
    
    # Format recommendations for LLM
    recommendations_text = "\n".join([
        f"{i+1}. {rec.title} (Score: {rec.match_score:.0f}) - {rec.explanation}"
        for i, rec in enumerate(recommendations)
    ])
    
    llm_prompt = f"""
Based on the user profile and recommendations below, would you reorder these 
recommendations to better match the user's current state? Consider nuanced preferences, 
mood alignment, and content freshness.

{user_summary}

Current ranked recommendations:
{recommendations_text}

Please provide the reordered list with your reasoning.
"""
    
    print("LLM Reranking Prompt:")
    print(llm_prompt)
    
    return recommendations, llm_prompt


# ==================== Main ====================

if __name__ == "__main__":
    print("Hybrid Recommendation Engine - Examples")
    print("=" * 60)
    
    # Run examples
    example_basic_recommendation()
    example_psychometric_variations()
    example_pandas_processing()
    example_component_analysis()
    example_llm_preparation()
    
    print("\n" + "="*60)
    print("Examples complete!")
    print("="*60)
