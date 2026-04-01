"""
Hybrid Recommendation Engine for Movie/Series Recommendations

A multi-stage pipeline that combines:
1. Explicit preference filtering (country, platforms, genres, language, content type)
2. Psychometric-aware weighting (energy level, mood, attention span, social context, time)
3. Content-based boosting from user feedback (like/dislike patterns)
4. Novelty injection to avoid repetitive recommendations
5. Final ranking with explanation generation

Algorithm is fully deterministic and ready for LLM reranking integration.

Author: CinemaMatch
Version: 1.0.0
"""

from dataclasses import dataclass
from typing import List, Dict, Optional, Tuple, Set
import pandas as pd
import numpy as np
from datetime import datetime


# ==================== Data Models ====================

@dataclass
class UserPreferences:
    """Explicit user preferences from onboarding"""
    user_id: str
    country: str
    subscribed_platforms: List[str]
    favorite_genres: List[str]  # Ordered by preference
    preferred_languages: List[str]
    preferred_content_types: List[str]  # movie, series, documentary, special


@dataclass
class PsychometricProfile:
    """User's current psychometric state from assessment"""
    user_id: str
    energy_level: float  # 1-10, 1=exhausted, 10=energetic
    emotional_mood: float  # 1-10, 1=sad/dark, 10=happy/light
    attention_span: float  # 1-10, 1=scattered, 10=focused
    social_context: str  # alone, family, kids, friends, partner
    time_commitment: float  # 1-10, 1=5 mins available, 10=6+ hours


@dataclass
class UserFeedback:
    """User's feedback history on titles"""
    user_id: str
    liked_titles: List[str]  # title_ids user explicitly liked
    disliked_titles: List[str]  # title_ids user disliked
    skipped_titles: List[str]  # title_ids user skipped/passed


@dataclass
class TitleMetadata:
    """Complete title information from catalog"""
    title_id: str
    title: str
    content_type: str  # movie, series, documentary, special
    genres: List[str]  # Primary genres
    mood_tags: List[str]  # happy, dark, tense, romantic, etc.
    complexity_tags: List[str]  # light, complex, philosophical, etc.
    languages: List[str]  # Supported languages
    runtime_minutes: int  # For movies; 0 or avg for series
    num_episodes: Optional[int]  # For series
    directors: List[str]
    cast: List[str]
    year: int
    imdb_rating: float  # 0-10
    available_platforms: List[str]  # Which platforms have this
    available_country: str  # Country availability
    popularity_score: float  # 0-100, for novelty calculation


@dataclass
class RecommendationResult:
    """Single recommendation with explanation"""
    title_id: str
    title: str
    match_score: float  # 0-100
    rank: int  # Position 1-20
    explanation: str  # Human-readable reason for recommendation
    components: Dict[str, float]  # Component breakdown for debugging


# ==================== Main Recommendation Engine ====================

class HybridRecommendationEngine:
    """
    Multi-stage recommendation engine combining multiple signals.
    
    Pipeline:
    1. Filter by country, platforms, explicit preferences
    2. Score based on all signals (psychometric, feedback, content match)
    3. Denoise/rerank considering diversity
    4. Generate explanations
    """
    
    def __init__(self, diversity_weight: float = 0.1, novelty_weight: float = 0.05):
        """
        Initialize recommendation engine.
        
        Args:
            diversity_weight: Weight for genre diversity in reranking (0-1)
            novelty_weight: Weight for novelty/popularity inverse (0-1)
        """
        self.diversity_weight = diversity_weight
        self.novelty_weight = novelty_weight
    
    def recommend(
        self,
        user_prefs: UserPreferences,
        psychometric: PsychometricProfile,
        feedback: UserFeedback,
        catalog: List[TitleMetadata],
        top_k: int = 20
    ) -> List[RecommendationResult]:
        """
        Generate personalized recommendations for user.
        
        Args:
            user_prefs: User's explicit preferences
            psychometric: Current psychometric state
            feedback: User's feedback history
            catalog: Available titles
            top_k: Return top N recommendations (default 20)
            
        Returns:
            List[RecommendationResult]: Ranked recommendations with explanations
        """
        # Stage 1: Filter by hard constraints
        filtered = self._filter_titles(user_prefs, catalog, feedback)
        
        if not filtered:
            return []  # No titles match hard constraints
        
        # Stage 2: Score all filtered titles
        scored = self._score_titles(
            filtered,
            user_prefs,
            psychometric,
            feedback
        )
        
        # Stage 3: Apply diversity and novelty reranking
        reranked = self._apply_reranking(scored)
        
        # Stage 4: Take top K and generate explanations
        top_recommendations = reranked[:top_k]
        results = self._generate_results(top_recommendations)
        
        return results
    
    # ==================== Stage 1: Filtering ====================
    
    def _filter_titles(
        self,
        user_prefs: UserPreferences,
        catalog: List[TitleMetadata],
        feedback: Optional[UserFeedback] = None,
    ) -> List[TitleMetadata]:
        """
        Hard filter: Remove titles that don't meet explicit criteria.
        
        Filters:
        - Must be available in user's country
        - Must be available on at least one subscribed platform
        - Must match preferred content type
        - Must have at least one preferred language
        - Must have at least one preferred genre
        
        Args:
            user_prefs: User preferences
            catalog: All available titles
            
        Returns:
            List[TitleMetadata]: Filtered titles
        """
        filtered = []
        
        for title in catalog:
            # 1. Country availability
            if title.available_country != user_prefs.country:
                continue
            
            # 2. Platform availability (must have at least one)
            if not any(p in user_prefs.subscribed_platforms for p in title.available_platforms):
                continue
            
            # 3. Content type match
            if title.content_type not in user_prefs.preferred_content_types:
                continue
            
            # 4. Language match (at least one)
            if not any(lang in user_prefs.preferred_languages for lang in title.languages):
                continue
            
            # 5. Genre match (at least one)
            if not any(genre in user_prefs.favorite_genres for genre in title.genres):
                continue
            
            # 6. Exclude titles user already has feedback on (already decided)
            if feedback:
                decided = set(
                    feedback.liked_titles
                    + feedback.disliked_titles
                    + feedback.skipped_titles
                )
                if title.title_id in decided:
                    continue
            
            filtered.append(title)
        
        return filtered
    
    # ==================== Stage 2: Scoring ====================
    
    def _score_titles(
        self,
        titles: List[TitleMetadata],
        user_prefs: UserPreferences,
        psychometric: PsychometricProfile,
        feedback: UserFeedback
    ) -> List[Tuple[TitleMetadata, float, Dict[str, float]]]:
        """
        Score all filtered titles using multiple signals.
        
        Returns:
            List of (title, total_score, component_scores) tuples
        """
        scored = []
        
        for title in titles:
            components = {}
            
            # Component 1: Explicit preference match (30%)
            pref_score = self._score_explicit_preferences(title, user_prefs)
            components['explicit_preferences'] = pref_score
            
            # Component 2: Psychometric fit (40%)
            psych_score = self._score_psychometric_fit(title, psychometric)
            components['psychometric_fit'] = psych_score
            
            # Component 3: Feedback-based boosting (20%)
            feedback_score = self._score_user_feedback(title, feedback)
            components['feedback_boost'] = feedback_score
            
            # Component 4: Content quality (10%)
            quality_score = self._score_content_quality(title)
            components['content_quality'] = quality_score
            
            # Weighted total (sum of weighted components)
            total_score = (
                0.30 * pref_score +
                0.40 * psych_score +
                0.20 * feedback_score +
                0.10 * quality_score
            )
            
            scored.append((title, total_score, components))
        
        # Sort descending by total score
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored
    
    def _score_explicit_preferences(
        self,
        title: TitleMetadata,
        user_prefs: UserPreferences
    ) -> float:
        """
        Score how well title matches explicit preferences.
        
        Factors:
        - Genre match (higher if in top preferences)
        - Language match (higher if in preferred list)
        - Content type match
        
        Returns:
            Score 0-100
        """
        score = 0.0
        
        # Genre matching: position in preference list (top = higher)
        genre_matches = [
            user_prefs.favorite_genres.index(g) / len(user_prefs.favorite_genres)
            for g in title.genres
            if g in user_prefs.favorite_genres
        ]
        if genre_matches:
            genre_score = 100 * (1 - np.mean(genre_matches))
            score += genre_score * 0.5  # 50% of this component
        
        # Language matching: primary language boost
        primary_lang = user_prefs.preferred_languages[0] if user_prefs.preferred_languages else None
        if primary_lang and primary_lang in title.languages:
            score += 25  # 25% of this component
        
        # Content type bonus
        if title.content_type in user_prefs.preferred_content_types:
            score += 25  # 25% of this component
        
        return min(score, 100.0)
    
    def _score_psychometric_fit(
        self,
        title: TitleMetadata,
        psychometric: PsychometricProfile
    ) -> float:
        """
        Score how well title matches current psychometric state.
        
        Factors:
        - Tired (energy < 4) => prefer light content, not complex
        - Energetic (energy > 7) => prefer complex, engaging content
        - Happy mood => prefer happy/light mood tags
        - Sad mood => prefer dark/emotional mood tags
        - High attention => prefer complex tags
        - Short time => prefer short runtime or series episodes
        - Kids context => strong preference for family-safe content
        
        Returns:
            Score 0-100
        """
        score = 50.0  # Baseline neutral score
        
        # Energy level adjustment
        if psychometric.energy_level < 4:
            # Exhausted: prefer light, simple content
            if 'light' in title.complexity_tags:
                score += 15
            if 'complex' in title.complexity_tags:
                score -= 15
        elif psychometric.energy_level > 7:
            # Energetic: prefer complex, engaging content
            if 'complex' in title.complexity_tags:
                score += 15
            if 'light' in title.complexity_tags:
                score -= 10
        
        # Mood matching
        if psychometric.emotional_mood > 7:
            # Happy mood: prefer happy/light mood tags
            if 'happy' in title.mood_tags or 'light' in title.mood_tags:
                score += 10
            if 'dark' in title.mood_tags or 'intense' in title.mood_tags:
                score -= 5
        elif psychometric.emotional_mood < 4:
            # Sad mood: prefer dark/emotional content for catharsis or escapism
            if 'dark' in title.mood_tags or 'emotional' in title.mood_tags:
                score += 10
            if 'light' in title.mood_tags or 'silly' in title.mood_tags:
                score -= 5
        
        # Attention span adjustment
        if psychometric.attention_span < 4:
            # Low attention: prefer simple narratives
            if 'simple' in title.complexity_tags or title.content_type == 'documentary':
                score += 10
            if 'complex' in title.complexity_tags:
                score -= 20
        elif psychometric.attention_span > 7:
            # High attention: prefer complex narratives
            if 'complex' in title.complexity_tags or 'philosophical' in title.complexity_tags:
                score += 15
        
        # Time commitment adjustment
        if psychometric.time_commitment < 3:
            # Very limited time: prefer short runtime or series
            if title.content_type == 'series':
                score += 20  # Series, can watch episodically
            elif title.runtime_minutes and title.runtime_minutes < 90:
                score += 15  # Short movie
            elif title.runtime_minutes and title.runtime_minutes > 150:
                score -= 20  # Long movie
        elif psychometric.time_commitment < 5:
            # Limited time: slight preference for shorter content
            if title.runtime_minutes and title.runtime_minutes < 105:
                score += 5
            elif title.runtime_minutes and title.runtime_minutes > 150:
                score -= 10
        
        # Social context adjustment
        if psychometric.social_context == 'kids':
            # Family-safe bias
            score += 20  # Assuming family-safe titles flagged somehow
        elif psychometric.social_context == 'partner':
            # Romantic bias (titles with 'romantic' in mood tags)
            if 'romantic' in title.mood_tags:
                score += 15
        elif psychometric.social_context == 'friends':
            # Social/comedy bias
            if 'comedy' in title.genres or 'light' in title.mood_tags:
                score += 10
        
        return min(max(score, 0.0), 100.0)
    
    def _score_user_feedback(
        self,
        title: TitleMetadata,
        feedback: UserFeedback
    ) -> float:
        """
        Content-based boosting from user feedback.
        
        Strategy:
        - Find titles user liked
        - Boost similar titles (same genres, languages, directors, cast, mood/complexity tags)
        - Penalize titles similar to disliked ones
        
        Similarity: shared attributes with user's feedback history
        
        Returns:
            Score 0-100 (with negatives allowed, clamped at calculation stage)
        """
        score = 50.0  # Neutral baseline
        
        # Boost based on liked titles
        for liked_id in feedback.liked_titles[:10]:  # Consider top 10 liked
            # This would require title metadata lookup - assume we have it
            # Placeholder: we'd calculate similarity here
            similarity = self._calculate_title_similarity_to_liked(title)
            score += similarity * 15
        
        # Penalize based on disliked titles
        for disliked_id in feedback.disliked_titles[:5]:  # Consider top 5 disliked
            similarity = self._calculate_title_similarity_to_disliked(title)
            score -= similarity * 20
        
        # Light penalty for skipped titles
        for skipped_id in feedback.skipped_titles[:10]:
            similarity = self._calculate_title_similarity_to_skipped(title)
            score -= similarity * 3
        
        return min(max(score, 0.0), 100.0)
    
    def _calculate_title_similarity_to_liked(self, title: TitleMetadata) -> float:
        """
        Placeholder: Calculate similarity between title and user's liked titles.
        
        TODO: Implement actual similarity lookup from feedback history.
        Current: Returns 0.5 as placeholder
        """
        # Would need access to full liked titles metadata
        return 0.5
    
    def _calculate_title_similarity_to_disliked(self, title: TitleMetadata) -> float:
        """Placeholder: Similarity to disliked titles."""
        return 0.5
    
    def _calculate_title_similarity_to_skipped(self, title: TitleMetadata) -> float:
        """Placeholder: Similarity to skipped titles."""
        return 0.3
    
    def _score_content_quality(self, title: TitleMetadata) -> float:
        """
        Score based on objective content quality metrics.
        
        Factors:
        - IMDb rating (normalized to 0-100)
        - Year (recent content slightly favored)
        
        Returns:
            Score 0-100
        """
        score = 0.0
        
        # IMDb rating: 0-10 => 0-100
        if title.imdb_rating > 0:
            score += title.imdb_rating * 10
        else:
            score += 50  # Unknown rating = neutral
        
        # Slight recency bonus (titles from last 5 years get +5)
        if datetime.now().year - title.year <= 5:
            score += 5
        
        return min(score, 100.0)
    
    # ==================== Stage 3: Reranking ====================
    
    def _apply_reranking(
        self,
        scored: List[Tuple[TitleMetadata, float, Dict[str, float]]]
    ) -> List[Tuple[TitleMetadata, float, Dict[str, float]]]:
        """
        Rerank scored titles to improve diversity and novelty.
        
        Strategy:
        1. Diversify by genre (avoid clustering similar genres)
        2. Inject novelty (not overly popular titles only)
        3. Maintain overall score quality
        
        Args:
            scored: List of (title, score, components) from scoring stage
            
        Returns:
            Reranked list
        """
        if not scored:
            return scored
        
        # Convert to DataFrame for easier manipulation
        df = pd.DataFrame([
            {
                'title_id': title.title_id,
                'title': title.title,
                'score': score,
                'genres': title.genres[0] if title.genres else 'unknown',  # Primary genre
                'popularity': title.popularity_score,
                'metadata': title,
                'components': components
            }
            for title, score, components in scored
        ])
        
        # Apply diversity penalty: reduce score if genre appears too frequently in top results
        df['diversity_penalty'] = 0.0
        seen_genres = {}
        
        for idx, row in df.iterrows():
            primary_genre = row['genres']
            frequency = seen_genres.get(primary_genre, 0)
            
            # Penalty increases with frequency: 0%, 5%, 10%, 15%, etc.
            penalty = frequency * self.diversity_weight
            df.at[idx, 'diversity_penalty'] = penalty
            
            seen_genres[primary_genre] = frequency + 1
        
        # Apply novelty adjustment: boost less popular titles, penalize very popular
        df['novelty_adjustment'] = 0.0
        popularity_mean = df['popularity'].mean()
        popularity_std = df['popularity'].std()
        
        for idx, row in df.iterrows():
            # Z-score normalization: high popularity = positive z-score
            z_score = (row['popularity'] - popularity_mean) / (popularity_std + 1e-6)
            
            # Inverse novelty weight: penalize very popular, boost niche
            novelty_adjustment = -z_score * self.novelty_weight * 5
            df.at[idx, 'novelty_adjustment'] = novelty_adjustment
        
        # Recalculate scores with adjustments
        df['adjusted_score'] = (
            df['score'] -
            df['diversity_penalty'] * df['score'] / 100 +
            df['novelty_adjustment']
        )
        
        # Sort by adjusted score
        df_sorted = df.sort_values('adjusted_score', ascending=False)
        
        # Reconstruct result format
        reranked = [
            (row['metadata'], row['adjusted_score'], row['components'])
            for _, row in df_sorted.iterrows()
        ]
        
        return reranked
    
    # ==================== Stage 4: Results & Explanations ====================
    
    def _generate_results(
        self,
        ranked: List[Tuple[TitleMetadata, float, Dict[str, float]]]
    ) -> List[RecommendationResult]:
        """
        Generate final result objects with explanations.
        
        Args:
            ranked: Reranked (title, score, components) tuples
            
        Returns:
            List[RecommendationResult]: Results with human-readable explanations
        """
        results = []
        
        for rank, (title, score, components) in enumerate(ranked, start=1):
            explanation = self._generate_explanation(title, components)
            
            result = RecommendationResult(
                title_id=title.title_id,
                title=title.title,
                match_score=min(score, 100.0),  # Clamp to 100
                rank=rank,
                explanation=explanation,
                components=components
            )
            results.append(result)
        
        return results
    
    def _generate_explanation(
        self,
        title: TitleMetadata,
        components: Dict[str, float]
    ) -> str:
        """
        Generate human-readable explanation for recommendation.
        
        Uses top components to construct natural language explanation.
        
        Args:
            title: The recommended title
            components: Component score breakdown
            
        Returns:
            str: Explanation like "Great match! You love {genre}, and this has a complex plot if you're energized. {imdb_rating}/10 on IMDb."
        """
        reasons = []
        
        # Sort components by contribution
        sorted_components = sorted(
            components.items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        # Use top 2-3 reasons
        for component_name, score in sorted_components[:3]:
            if component_name == 'explicit_preferences' and score > 60:
                reasons.append(f"matches your favorite genres")
            elif component_name == 'psychometric_fit' and score > 60:
                reasons.append(f"fits your current mood and energy level")
            elif component_name == 'feedback_boost' and score > 60:
                reasons.append(f"similar to titles you've enjoyed")
            elif component_name == 'content_quality' and score > 60:
                reasons.append(f"highly rated ({title.imdb_rating}/10)")
        
        # Fallback if no strong components
        if not reasons:
            reasons.append(f"available on your platforms")
        
        # Construct explanation
        reason_text = ", ".join(reasons)
        explanation = f"We think you'll enjoy this! {reason_text.capitalize()}."
        
        return explanation.strip()


# ==================== Batch Processing with Pandas ====================

class RecommendationEngineWithPandas:
    """
    Pandas-optimized version for batch processing multiple users or performing analytics.
    Uses vectorized operations for efficiency.
    """
    
    def __init__(self, engine: HybridRecommendationEngine):
        self.engine = engine
    
    def score_catalog_for_user(
        self,
        user_prefs: UserPreferences,
        psychometric: PsychometricProfile,
        feedback: UserFeedback,
        catalog_df: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Vectorized scoring of entire catalog for a single user.
        
        Args:
            user_prefs: User preferences
            psychometric: Psychometric profile
            feedback: User feedback
            catalog_df: DataFrame with columns: [title_id, title, content_type, genres, ...]
            
        Returns:
            DataFrame with added 'score' column
        """
        # Filter
        filtered = self._filter_catalog(catalog_df, user_prefs)
        
        # Score components (vectorized)
        filtered['pref_score'] = filtered.apply(
            lambda row: self.engine._score_explicit_preferences(
                self._row_to_title(row),
                user_prefs
            ),
            axis=1
        )
        
        filtered['psych_score'] = filtered.apply(
            lambda row: self.engine._score_psychometric_fit(
                self._row_to_title(row),
                psychometric
            ),
            axis=1
        )
        
        # Combined score
        filtered['total_score'] = (
            0.30 * filtered['pref_score'] +
            0.40 * filtered['psych_score']
        )
        
        return filtered.sort_values('total_score', ascending=False)
    
    def _filter_catalog(
        self,
        catalog_df: pd.DataFrame,
        user_prefs: UserPreferences
    ) -> pd.DataFrame:
        """Vectorized filtering of catalog."""
        # Country filter
        df = catalog_df[catalog_df['available_country'] == user_prefs.country].copy()
        
        # Platform filter (at least one match)
        df['has_platform'] = df['available_platforms'].apply(
            lambda x: any(p in user_prefs.subscribed_platforms for p in x)
        )
        df = df[df['has_platform'] == True]
        
        # Content type filter
        df = df[df['content_type'].isin(user_prefs.preferred_content_types)]
        
        # Language filter (at least one match)
        df['has_language'] = df['languages'].apply(
            lambda x: any(lang in user_prefs.preferred_languages for lang in x)
        )
        df = df[df['has_language'] == True]
        
        # Genre filter (at least one match)
        df['has_genre'] = df['genres'].apply(
            lambda x: any(g in user_prefs.favorite_genres for g in x)
        )
        df = df[df['has_genre'] == True]
        
        return df
    
    def _row_to_title(self, row: pd.Series) -> TitleMetadata:
        """Convert DataFrame row to TitleMetadata object."""
        return TitleMetadata(
            title_id=row['title_id'],
            title=row['title'],
            content_type=row['content_type'],
            genres=row['genres'] if isinstance(row['genres'], list) else [row['genres']],
            mood_tags=row.get('mood_tags', []),
            complexity_tags=row.get('complexity_tags', []),
            languages=row['languages'] if isinstance(row['languages'], list) else [row['languages']],
            runtime_minutes=row.get('runtime_minutes', 0),
            num_episodes=row.get('num_episodes'),
            directors=row.get('directors', []),
            cast=row.get('cast', []),
            year=row.get('year', datetime.now().year),
            imdb_rating=row.get('imdb_rating', 0.0),
            available_platforms=row['available_platforms'] if isinstance(row['available_platforms'], list) else [row['available_platforms']],
            available_country=row['available_country'],
            popularity_score=row.get('popularity_score', 50.0)
        )


# ==================== LLM Integration Hooks ====================

class LLMRerankerHook:
    """
    Placeholder for future LLM-based reranking.
    
    Future implementation would:
    1. Take top 50 deterministic recommendations
    2. Send to LLM with user profile + explanations
    3. Ask LLM to rerank based on nuanced understanding
    4. Return final ranked list
    
    This keeps the deterministic algorithm as baseline,
    with LLM as optional enhancement layer.
    """
    
    def rerank_with_llm(
        self,
        recommendations: List[RecommendationResult],
        user_profile_summary: str,
        llm_model: str = "gpt-4"
    ) -> List[RecommendationResult]:
        """
        TODO: Implement LLM-based reranking.
        
        Args:
            recommendations: Top 50 from deterministic engine
            user_profile_summary: Text summary of user (preferences, mood, etc.)
            llm_model: Which LLM to use (default: gpt-4)
            
        Returns:
            Reranked recommendations (likely top 20)
        """
        # Placeholder
        # 1. Format recommendations for LLM prompt
        # 2. Call LLM API with context
        # 3. Parse response and reorder
        # 4. Return reordered list
        raise NotImplementedError("LLM reranking not yet implemented")


if __name__ == "__main__":
    # Example usage (see test file for full examples)
    print("Hybrid Recommendation Engine loaded.")
    print("Use HybridRecommendationEngine.recommend() to generate recommendations.")
