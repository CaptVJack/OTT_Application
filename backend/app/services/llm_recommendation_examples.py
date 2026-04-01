"""
LLM Recommendation Service - Examples and Usage Patterns

Demonstrates how to use the RecommendationLLMService for:
1. Explaining recommendations
2. Reranking based on current mood
3. Handling fallback when LLM unavailable
4. Integration with the deterministic engine
"""

import json
from datetime import datetime

# Import service components
from llm_recommendation_service import (
    RecommendationLLMService,
    UserProfileSummary,
    PsychometricSummary,
    BehavioralPreferenceSummary,
    CandidateRecommendation,
    ExplanationResponse,
)


# ============================================================================
# Example 1: Basic Explanation Generation
# ============================================================================

def example_basic_explanations():
    """Generate explanations for top recommendations."""
    
    print("\n" + "="*80)
    print("EXAMPLE 1: Generate Explanations for Top Recommendations")
    print("="*80)
    
    # Create user profile
    user_profile = UserProfileSummary(
        user_id="user_123",
        favorite_genres=["Drama", "Sci-Fi", "Thriller"],
        preferred_languages=["English", "Spanish"],
        subscribed_platforms=["Netflix", "Prime Video", "HBO Max"],
        disliked_titles=["tt0816692", "tt1345836"],  # Transformers, etc
    )
    
    # Create psychometric profile (user is relaxed, happy, limited time)
    psychometric = PsychometricSummary(
        energy_level=4.0,  # Tired
        emotional_mood=6.5,  # Neutral to happy
        attention_span=7.0,  # Focused
        social_context="alone",
        time_available="limited",
    )
    
    # Create behavioral summary
    behavior = BehavioralPreferenceSummary(
        recently_liked_genres=["Drama", "Sci-Fi", "Mystery"],
        often_skipped_genres=["Horror", "Action"],
        preferred_cast_members=["Tom Hanks", "Meryl Streep"],
        preferred_directors=["Christopher Nolan", "Denis Villeneuve"],
        watch_time_distribution={"movies": 0.65, "series": 0.35},
    )
    
    # Create candidate recommendations from algorithm
    recommendations = [
        CandidateRecommendation(
            rank=1,
            title_id="tt0111161",
            title="The Shawshank Redemption",
            match_score=92.5,
            genres=["Drama"],
            mood_tags=["hopeful", "intense"],
            languages=["English"],
            runtime_minutes=142,
            directors=["Frank Darabont"],
            cast=["Tim Robbins", "Morgan Freeman"],
            year=1994,
            imdb_rating=9.3,
            available_platforms=["Netflix"],
            components={"explicit": 85, "psychometric": 95, "feedback": 90, "quality": 85},
        ),
        CandidateRecommendation(
            rank=2,
            title_id="tt0468569",
            title="The Dark Knight",
            match_score=88.3,
            genres=["Action", "Crime", "Drama"],
            mood_tags=["dark", "intense"],
            languages=["English"],
            runtime_minutes=152,
            directors=["Christopher Nolan"],
            cast=["Christian Bale", "Heath Ledger"],
            year=2008,
            imdb_rating=9.0,
            available_platforms=["HBO Max"],
            components={"explicit": 80, "psychometric": 90, "feedback": 85, "quality": 90},
        ),
        CandidateRecommendation(
            rank=3,
            title_id="tt0816692",
            title="Inception",
            match_score=89.1,
            genres=["Sci-Fi", "Action", "Thriller"],
            mood_tags=["complex", "thrilling"],
            languages=["English"],
            runtime_minutes=148,
            directors=["Christopher Nolan"],
            cast=["Leonardo DiCaprio", "Ellen Page"],
            year=2010,
            imdb_rating=8.8,
            available_platforms=["Prime Video"],
            components={"explicit": 90, "psychometric": 88, "feedback": 80, "quality": 88},
        ),
    ]
    
    # Initialize LLM service
    service = RecommendationLLMService(
        llm_provider="openai",
        model="gpt-4-turbo",
        temperature=0.7,
    )
    
    # Generate explanations
    response = service.explain_recommendations(
        recommendations=recommendations,
        user_profile=user_profile,
        psychometric=psychometric,
        behavior=behavior,
        use_fallback_if_error=True,
    )
    
    # Display results
    print(f"\nGenerated {len(response.explanations)} explanations")
    print(f"Model Used: {response.model_used}")
    print(f"Used LLM: {response.used_llm}")
    
    for exp in response.explanations:
        print(f"\n{exp.rank_position}. {exp.title}")
        print(f"   Explanation: {exp.explanation}")
        print(f"   Reasons: {', '.join(exp.reasons)}")
        print(f"   Confidence: {exp.confidence:.0%}")


# ============================================================================
# Example 2: Reranking Based on Current Mood
# ============================================================================

def example_reranking_by_mood():
    """Rerank recommendations based on current emotional state."""
    
    print("\n" + "="*80)
    print("EXAMPLE 2: Rerank Recommendations Based on Mood")
    print("="*80)
    
    # Create two different mood states
    user_profile = UserProfileSummary(
        user_id="user_456",
        favorite_genres=["Drama", "Comedy", "Animation"],
        preferred_languages=["English"],
        subscribed_platforms=["Netflix", "Disney+"],
        disliked_titles=[],
    )
    
    # Scenario 1: User is tired and sad (evening)
    sad_psychometric = PsychometricSummary(
        energy_level=2.0,
        emotional_mood=3.0,
        attention_span=5.0,
        social_context="alone",
        time_available="ample",
    )
    
    # Scenario 2: User is energetic and happy (morning)
    happy_psychometric = PsychometricSummary(
        energy_level=8.5,
        emotional_mood=8.5,
        attention_span=7.0,
        social_context="friends",
        time_available="limited",
    )
    
    behavior = BehavioralPreferenceSummary(
        recently_liked_genres=["Drama", "Comedy"],
        often_skipped_genres=["Horror"],
        preferred_cast_members=["Dwayne Johnson", "Ryan Reynolds"],
        preferred_directors=["Taika Waititi"],
        watch_time_distribution={"movies": 0.8, "series": 0.2},
    )
    
    # Create top 20 recommendation candidates
    recommendations = [
        CandidateRecommendation(
            rank=i,
            title_id=f"tt{1000000+i}",
            title=title,
            match_score=90 - i,
            genres=genres,
            mood_tags=mood,
            languages=["English"],
            runtime_minutes=90 + (i*5),
            directors=[f"Director {i}"],
            cast=[f"Actor {i}"],
            year=2020 + (i//10),
            imdb_rating=8.5 - (i*0.1),
            available_platforms=["Netflix"] if i % 2 == 0 else ["Disney+"],
            components={"explicit": 85, "psychometric": 85, "feedback": 80, "quality": 85},
        )
        for i, (title, genres, mood) in enumerate([
            ("Forrest Gump", ["Drama"], ["light", "hopeful"]),
            ("It's a Wonderful Life", ["Drama"], ["warm", "heartwarming"]),
            ("The Grand Budapest Hotel", ["Comedy", "Drama"], ["whimsical", "artistic"]),
            ("Paddington 2", ["Comedy", "Family"], ["light", "charming"]),
            ("Spider-Man: Into the Spider-Verse", ["Animation"], ["fun", "energetic"]),
            ("Soul", ["Animation", "Drama"], ["uplifting", "philosophical"]),
            ("The Princess Bride", ["Comedy", "Fantasy"], ["magical", "funny"]),
            ("Singin' in the Rain", ["Comedy", "Musical"], ["joyful", "energetic"]),
            ("Portrait of a Lady on Fire", ["Drama", "Romance"], ["intimate", "emotional"]),
            ("Amélie", ["Comedy", "Romance"], ["whimsical", "charming"]),
            ("About Time", ["Comedy", "Drama"], ["heartwarming", "bittersweet"]),
            ("Knives Out", ["Comedy", "Mystery"], ["clever", "fun"]),
            ("The Lego Movie", ["Animation", "Comedy"], ["fun", "clever"]),
            ("Coco", ["Animation", "Drama"], ["emotional", "beautiful"]),
            ("Toy Story 4", ["Animation", "Comedy"], ["nostalgic", "heartwarming"]),
            ("Encanto", ["Animation", "Comedy"], ["fun", "magical"]),
            ("Ratatouille", ["Animation", "Comedy"], ["inspiring", "warm"]),
            ("Zoolander", ["Comedy"], ["silly", "hilarious"]),
            ("The Adam Project", ["Action", "Comedy"], ["fun", "light"]),
            ("Murder Mystery", ["Comedy", "Mystery"], ["fun", "light"]),
        ], 0)
    ]
    
    service = RecommendationLLMService(
        llm_provider="openai",
        model="gpt-4-turbo",
    )
    
    # Rerank for sad mood
    print("\n--- EVENING (Tired & Sad) ---")
    sad_reranked, sad_reason, used_sad = service.rerank_recommendations(
        recommendations=recommendations[:15],  # Top 15
        user_profile=user_profile,
        psychometric=sad_psychometric,
        behavior=behavior,
        top_k=10,
        use_fallback_if_error=True,
    )
    
    print(f"Reranked for sad mood (used LLM: {used_sad})")
    if sad_reason:
        print(f"Reason: {sad_reason}")
    print(f"Top 10 title IDs: {sad_reranked[:10]}")
    
    # Rerank for happy mood
    print("\n--- MORNING (Energetic & Happy) ---")
    happy_reranked, happy_reason, used_happy = service.rerank_recommendations(
        recommendations=recommendations[:15],
        user_profile=user_profile,
        psychometric=happy_psychometric,
        behavior=behavior,
        top_k=10,
        use_fallback_if_error=True,
    )
    
    print(f"Reranked for happy mood (used LLM: {used_happy})")
    if happy_reason:
        print(f"Reason: {happy_reason}")
    print(f"Top 10 title IDs: {happy_reranked[:10]}")
    
    # Compare
    print("\n--- COMPARISON ---")
    print(f"Evening picks shift focus to: emotional/comforting content")
    print(f"Morning picks shift focus to: fun/energetic content")


# ============================================================================
# Example 3: Fallback Mode (No LLM)
# ============================================================================

def example_fallback_without_llm():
    """Generate explanations without calling LLM (fallback)."""
    
    print("\n" + "="*80)
    print("EXAMPLE 3: Fallback Mode (Deterministic Explanations)")
    print("="*80)
    
    user_profile = UserProfileSummary(
        user_id="user_789",
        favorite_genres=["Action", "Adventure"],
        preferred_languages=["English"],
        subscribed_platforms=["Netflix"],
        disliked_titles=[],
    )
    
    psychometric = PsychometricSummary(
        energy_level=7.0,
        emotional_mood=7.0,
        attention_span=8.0,
        social_context="friends",
        time_available="ample",
    )
    
    behavior = BehavioralPreferenceSummary(
        recently_liked_genres=["Action", "Sci-Fi"],
        often_skipped_genres=[],
        preferred_cast_members=[],
        preferred_directors=["James Cameron"],
        watch_time_distribution={"movies": 0.9, "series": 0.1},
    )
    
    recommendations = [
        CandidateRecommendation(
            rank=1,
            title_id="tt0088763",
            title="The Terminator",
            match_score=85.0,
            genres=["Action", "Sci-Fi"],
            mood_tags=["intense", "thrilling"],
            languages=["English"],
            runtime_minutes=107,
            directors=["James Cameron"],
            cast=["Arnold Schwarzenegger"],
            year=1984,
            imdb_rating=8.1,
            available_platforms=["Netflix"],
            components={"explicit": 85, "psychometric": 90, "feedback": 85, "quality": 80},
        ),
    ]
    
    # Create service
    service = RecommendationLLMService()
    
    # Force fallback by calling internal method directly
    fallback_response = service._fallback_explanations(
        recommendations=recommendations,
        user_profile=user_profile,
        psychometric=psychometric,
    )
    
    print(f"\nUsed LLM: {fallback_response.used_llm}")
    print(f"Model: {fallback_response.model_used}")
    
    for exp in fallback_response.explanations:
        print(f"\n{exp.title}")
        print(f"  Explanation: {exp.explanation}")
        print(f"  Confidence: {exp.confidence:.0%}")


# ============================================================================
# Example 4: Integration with Deterministic Engine
# ============================================================================

def example_integration_with_engine():
    """Show how to integrate LLM service with recommendation engine."""
    
    print("\n" + "="*80)
    print("EXAMPLE 4: Integration with Deterministic Recommendation Engine")
    print("="*80)
    
    # This shows the typical workflow:
    # 1. Get top 20 from deterministic engine
    # 2. Pass to LLM service for explanations
    # 3. Optionally rerank with LLM
    # 4. Return to user
    
    workflow = """
    # Step 1: Get recommendations from deterministic engine
    from recommendation_engine import HybridRecommendationEngine
    from llm_recommendation_service import RecommendationLLMService
    
    engine = HybridRecommendationEngine()
    
    # Get top 20 from algorithm
    algorithm_results = engine.recommend(
        user_prefs=user_prefs,
        psychometric=psychometric,
        feedback=feedback,
        catalog=catalog,
        top_k=20,
    )
    
    # Convert to CandidateRecommendation format
    candidates = [
        CandidateRecommendation(
            rank=r.rank,
            title_id=r.title_id,
            title=r.title,
            match_score=r.match_score,
            genres=r.genres,
            # ... other fields ...
        )
        for r in algorithm_results
    ]
    
    # Step 2: Call LLM service for explanations
    llm_service = RecommendationLLMService()
    
    response = llm_service.explain_recommendations(
        recommendations=candidates,
        user_profile=user_profile,
        psychometric=psychometric,
        behavior=behavior,
        use_fallback_if_error=True,  # Safe fallback
    )
    
    # Step 3: Optional reranking
    reranked_ids, reason, used_llm = llm_service.rerank_recommendations(
        recommendations=candidates,
        user_profile=user_profile,
        psychometric=psychometric,
        behavior=behavior,
        top_k=10,
        use_fallback_if_error=True,
    )
    
    # Step 4: Build final response
    final_response = {
        "top_10": reranked_ids,
        "explanations": [
            {
                "title_id": e.title_id,
                "title": e.title,
                "explanation": e.explanation,
                "reasons": e.reasons,
            }
            for e in response.explanations[:10]
        ],
        "algorithm_version": "1.0.0",
        "llm_enhanced": response.used_llm,
        "reranked": used_llm,
    }
    
    return final_response
    """
    
    print(workflow)


# ============================================================================
# Example 5: Request/Response Structure for API
# ============================================================================

def example_api_request_response():
    """Show JSON request/response structure for API."""
    
    print("\n" + "="*80)
    print("EXAMPLE 5: API Request/Response Structure")
    print("="*80)
    
    # Example request
    api_request = {
        "user_id": "user_123",
        "recommendations": [
            {
                "rank": 1,
                "title_id": "tt0111161",
                "title": "The Shawshank Redemption",
                "match_score": 92.5,
                "genres": ["Drama"],
                "mood_tags": ["hopeful"],
                "languages": ["English"],
                "runtime_minutes": 142,
                "imdb_rating": 9.3,
                "year": 1994,
            },
            # ... more recommendations ...
        ],
        "user_profile": {
            "favorite_genres": ["Drama", "Sci-Fi"],
            "preferred_languages": ["English"],
            "subscribed_platforms": ["Netflix", "Prime"],
            "disliked_titles": [],
        },
        "psychometric": {
            "energy_level": 4.0,
            "emotional_mood": 6.5,
            "attention_span": 7.0,
            "social_context": "alone",
            "time_available": "limited",
        },
        "behavioral": {
            "recently_liked_genres": ["Drama", "Sci-Fi"],
            "often_skipped_genres": ["Horror"],
            "preferred_cast_members": [],
            "preferred_directors": ["Christopher Nolan"],
            "watch_time_distribution": {"movies": 0.65, "series": 0.35},
        },
        "rerank": True,
    }
    
    # Example response
    api_response = {
        "explanations": [
            {
                "title_id": "tt0111161",
                "title": "The Shawshank Redemption",
                "explanation": "This acclaimed drama perfectly matches your love of character-driven storytelling. At 142 minutes, it allows you to settle in for a meaningful watch—ideal for your current contemplative mood.",
                "reasons": ["genre_fit", "mood_fit", "runtime_fit"],
                "confidence": 0.95,
            },
            # ... more explanations ...
        ],
        "reranked_top_10": [
            "tt0111161",
            "tt0468569",
            "tt0816692",
            # ... 7 more ...
        ],
        "reranking_reason": "Prioritized character-driven dramas and sci-fi based on your current contemplative mood.",
        "used_llm": True,
        "generated_at": "2026-03-18T15:30:00Z",
        "model_used": "gpt-4-turbo",
    }
    
    print("\n--- API REQUEST ---")
    print(json.dumps(api_request, indent=2)[:500] + "\n... (truncated)")
    
    print("\n--- API RESPONSE ---")
    print(json.dumps(api_response, indent=2)[:500] + "\n... (truncated)")


# ============================================================================
# Example 6: Error Handling and Validation
# ============================================================================

def example_error_handling():
    """Demonstrate error handling scenarios."""
    
    print("\n" + "="*80)
    print("EXAMPLE 6: Error Handling and Validation")
    print("="*80)
    
    service = RecommendationLLMService()
    
    user_profile = UserProfileSummary(
        user_id="user_test",
        favorite_genres=["Drama"],
        preferred_languages=["English"],
        subscribed_platforms=["Netflix"],
        disliked_titles=["tt_disliked_1"],
    )
    
    psychometric = PsychometricSummary(
        energy_level=5.0,
        emotional_mood=5.0,
        attention_span=5.0,
        social_context="alone",
        time_available="ample",
    )
    
    behavior = BehavioralPreferenceSummary(
        recently_liked_genres=["Drama"],
        often_skipped_genres=[],
        preferred_cast_members=[],
        preferred_directors=[],
        watch_time_distribution={"movies": 1.0},
    )
    
    # Scenario 1: LLM timeout → fallback
    print("\nScenario 1: LLM Timeout")
    print("  → Service automatically falls back to deterministic explanations")
    print("  → Response marked as 'used_llm: false'")
    print("  → User sees explanations without LLM latency")
    
    # Scenario 2: Invalid JSON from LLM → fallback
    print("\nScenario 2: Invalid JSON from LLM")
    print("  → Log warning and retry")
    print("  → After max_retries, fall back to deterministic")
    print("  → Ensures always returns valid response")
    
    # Scenario 3: Disliked title in recommendations
    print("\nScenario 3: LLM Recommends Disliked Title")
    print("  → Validation step detects disliked title")
    print("  → Title removed from results")
    print("  → Never violates user's explicit dislikes")
    
    # Scenario 4: Platform constraint violation
    print("\nScenario 4: Title Outside Subscribed Platforms")
    print("  → Validation detects unavailable platform")
    print("  → Title removed from results")
    print("  → Ensures feasible recommendations only")
    
    # Scenario 5: No valid reason in explanation
    print("\nScenario 5: Explanation Has No Valid Reason")
    print("  → Validation adds 'quality' as fallback reason")
    print("  → Ensures all explanations have at least one reason")
    print("  → Maintains explanation quality standards")


# ============================================================================
# Example 7: Prompt Template Customization
# ============================================================================

def example_prompt_customization():
    """Show how to customize prompts for different LLM models."""
    
    print("\n" + "="*80)
    print("EXAMPLE 7: Prompt Template Customization")
    print("="*80)
    
    prompt_variants = {
        "gpt-4-turbo": {
            "temperature": 0.7,
            "system_message": "You are an expert entertainment curator...",
            "output_format": "JSON array",
            "example_reasoning": "Verbose, step-by-step thoughts",
        },
        "claude-3-sonnet": {
            "temperature": 0.8,
            "system_message": "You are a thoughtful entertainment advisor...",
            "output_format": "JSON object",
            "example_reasoning": "Natural, conversational tone",
        },
        "gpt-3.5-turbo": {
            "temperature": 0.5,
            "system_message": "You are a brief entertainment assistant...",
            "output_format": "JSON array",
            "example_reasoning": "Concise, direct recommendations",
        },
    }
    
    print("\nPrompt templates can be customized per model:")
    print(json.dumps(prompt_variants, indent=2))
    
    print("\nBest practices:")
    print("- OpenAI models: Lower temperature (0.5-0.7) for consistency")
    print("- Claude: Slightly higher temperature (0.7-0.8) for nuance")
    print("- GPT-3.5: Even lower temperature for budget-conscious apps")
    print("- Always test with actual user data before deploying")


# ============================================================================
# Main
# ============================================================================

if __name__ == "__main__":
    import os
    
    # Set API key
    os.environ["OPENAI_API_KEY"] = "your-api-key-here"
    
    # Note: These examples show structure, actual LLM calls require valid API key
    print("\nLLM Recommendation Service - Usage Examples")
    print("=" * 80)
    
    # Show examples (API calls disabled without real key)
    example_api_request_response()
    example_integration_with_engine()
    example_error_handling()
    example_prompt_customization()
    
    print("\n" + "="*80)
    print("For actual LLM examples, set OPENAI_API_KEY environment variable")
    print("and uncomment the live examples above")
    print("="*80)
