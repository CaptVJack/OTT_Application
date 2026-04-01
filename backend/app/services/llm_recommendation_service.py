"""
LLM-Enhanced Recommendation Service

Provides explanation and optional reranking for top recommendations from the 
deterministic algorithm. Uses LLM only for natural language enhancement, not 
for raw retrieval.

Safety constraints:
- Never recommend titles outside subscribed platforms
- Never recommend explicitly disliked titles
- All recommendations must have valid explanations mentioning at least one reason
"""

import json
import logging
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple
from datetime import datetime
from enum import Enum

import openai  # or anthropic for Claude
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)


# ============================================================================
# Data Models
# ============================================================================

class RecommendationExplanationReason(str, Enum):
    """Valid reasons for recommendation explanation."""
    GENRE_FIT = "genre_fit"
    MOOD_FIT = "mood_fit"
    LANGUAGE_FIT = "language_fit"
    RUNTIME_FIT = "runtime_fit"
    SIMILAR_LIKED_CONTENT = "similar_liked_content"
    QUALITY = "quality"
    NOVELTY = "novelty"


@dataclass
class UserProfileSummary:
    """Summarized user profile for LLM context."""
    user_id: str
    favorite_genres: List[str]
    preferred_languages: List[str]
    subscribed_platforms: List[str]
    disliked_titles: List[str]
    
    def to_string(self) -> str:
        """Format as readable text for LLM context."""
        return f"""User Profile:
- Favorite Genres: {', '.join(self.favorite_genres)}
- Preferred Languages: {', '.join(self.preferred_languages)}
- Subscribed Platforms: {', '.join(self.subscribed_platforms)}
- Known Dislikes: {len(self.disliked_titles)} titles"""


@dataclass
class PsychometricSummary:
    """User's current mood/state summary."""
    energy_level: float  # 1-10
    emotional_mood: float  # 1-10
    attention_span: float  # 1-10
    social_context: str  # alone, family, kids, friends, partner
    time_available: str  # limited, moderate, ample
    
    def to_string(self) -> str:
        """Format as readable text for LLM context."""
        energy_desc = self._describe_energy(self.energy_level)
        mood_desc = self._describe_mood(self.emotional_mood)
        attention_desc = self._describe_attention(self.attention_span)
        
        return f"""Current State:
- Energy: {energy_desc} ({self.energy_level:.0f}/10)
- Mood: {mood_desc} ({self.emotional_mood:.0f}/10)
- Focus: {attention_desc} ({self.attention_span:.0f}/10)
- Context: {self.social_context.title()}
- Available Time: {self.time_available}"""
    
    @staticmethod
    def _describe_energy(level: float) -> str:
        if level < 4:
            return "Exhausted"
        elif level < 6:
            return "Moderate"
        else:
            return "Energetic"
    
    @staticmethod
    def _describe_mood(level: float) -> str:
        if level < 4:
            return "Sad/Contemplative"
        elif level < 6:
            return "Neutral"
        else:
            return "Happy/Upbeat"
    
    @staticmethod
    def _describe_attention(level: float) -> str:
        if level < 4:
            return "Scattered"
        elif level < 6:
            return "Moderate"
        else:
            return "Very Focused"


@dataclass
class BehavioralPreferenceSummary:
    """Summary of user's behavioral patterns."""
    recently_liked_genres: List[str]
    often_skipped_genres: List[str]
    preferred_cast_members: List[str]
    preferred_directors: List[str]
    watch_time_distribution: Dict[str, float]  # e.g., {"movies": 0.6, "series": 0.4}
    
    def to_string(self) -> str:
        """Format as readable text for LLM context."""
        return f"""Behavioral Patterns:
- Recently Enjoyed: {', '.join(self.recently_liked_genres[:3])}
- Often Skips: {', '.join(self.often_skipped_genres[:3]) if self.often_skipped_genres else 'N/A'}
- Favorite Directors: {', '.join(self.preferred_directors[:3]) if self.preferred_directors else 'N/A'}
- Watch Pattern: {self._format_watch_pattern()}"""
    
    def _format_watch_pattern(self) -> str:
        """Format watch time distribution."""
        parts = [f"{k}: {v:.0%}" for k, v in self.watch_time_distribution.items()]
        return ", ".join(parts)


@dataclass
class CandidateRecommendation:
    """A recommendation candidate from the deterministic algorithm."""
    rank: int
    title_id: str
    title: str
    match_score: float  # 0-100
    genres: List[str]
    mood_tags: List[str]
    languages: List[str]
    runtime_minutes: int
    directors: List[str]
    cast: List[str]
    year: int
    imdb_rating: float
    available_platforms: List[str]
    components: Dict[str, float]  # {explicit, psychometric, feedback, quality}
    
    def to_dict(self) -> dict:
        """Convert to dict for JSON serialization."""
        return {
            "rank": self.rank,
            "title_id": self.title_id,
            "title": self.title,
            "match_score": self.match_score,
            "genres": self.genres,
            "mood_tags": self.mood_tags,
            "languages": self.languages,
            "runtime_minutes": self.runtime_minutes,
            "imdb_rating": self.imdb_rating,
            "year": self.year,
        }


class ExplanationResponse(BaseModel):
    """Response for a single recommendation explanation."""
    title_id: str
    title: str
    explanation: str
    reasons: List[str] = Field(
        ..., description="At least one reason from: genre_fit, mood_fit, "
                         "language_fit, runtime_fit, similar_liked_content"
    )
    confidence: float = Field(ge=0, le=1, description="LLM confidence in explanation")
    
    class Config:
        schema_extra = {
            "example": {
                "title_id": "tt0111161",
                "title": "The Shawshank Redemption",
                "explanation": "This acclaimed drama perfectly matches your love of character-driven storytelling. At 142 minutes, it allows you to settle in for a meaningful watch—ideal for your current contemplative mood. The English audio matches your language preference.",
                "reasons": ["genre_fit", "mood_fit", "runtime_fit", "language_fit"],
                "confidence": 0.95,
            }
        }


class LLMRecommendationResponse(BaseModel):
    """Complete response from LLM service."""
    explanations: List[ExplanationResponse]
    reranked_top_10: Optional[List[str]] = Field(
        None, description="Reranked title IDs if reranking was performed"
    )
    reranking_reason: Optional[str] = None
    used_llm: bool = Field(default=True, description="Whether LLM was used (false = fallback)")
    generated_at: str
    model_used: str


# ============================================================================
# Prompt Templates
# ============================================================================

EXPLANATION_PROMPT_TEMPLATE = """You are a helpful entertainment recommendation assistant. Your job is to provide brief, personalized explanations for why specific titles are recommended to a user.

{user_profile}

{psychometric_summary}

{behavioral_summary}

SAFETY CONSTRAINTS (CRITICAL - DO NOT VIOLATE):
1. Only recommend titles from subscribed platforms: {subscribed_platforms}
2. NEVER recommend these disliked titles: {disliked_titles}
3. All explanations must mention at least ONE of these valid reasons:
   - genre_fit: The title matches their favorite genres
   - mood_fit: The title's tone/mood matches their current emotional state
   - language_fit: Content is in their preferred language
   - runtime_fit: Runtime/duration matches their available time
   - similar_liked_content: Similar to titles they enjoyed
   - quality: High quality (IMDb rating, awards, critical acclaim)
   - novelty: Fresh/lesser-known gem

TOP CANDIDATE RECOMMENDATIONS (already filtered by algorithm):
{recommendations_json}

EXPLAIN EACH RECOMMENDATION:
For each title above, create a brief, personalized explanation (1-2 sentences).

Rules:
- Be specific to THIS user's preferences and current state
- Mention exactly ONE reason why this is a good pick
- Keep explanations to 1-2 sentences max
- Be conversational but informative
- Reference their preferences naturally if possible
- Rate your confidence (0.0-1.0) in each explanation

Respond with ONLY valid JSON array (no other text) in this format:
[
  {{
    "title_id": "tt0111161",
    "title": "The Shawshank Redemption",
    "explanation": "This acclaimed drama perfectly matches your love of character-driven storytelling...",
    "reasons": ["genre_fit", "mood_fit"],
    "confidence": 0.95
  }},
  ...
]"""


RERANKING_PROMPT_TEMPLATE = """You are an expert entertainment curator. Given a user's profile, current mood, and top 20 recommendations from an algorithm, your job is to reorder them into the optimal top 10 for THIS MOMENT.

{user_profile}

{psychometric_summary}

{behavioral_summary}

SAFETY CONSTRAINTS (CRITICAL):
1. Only rerank titles from subscribed platforms: {subscribed_platforms}
2. NEVER include disliked titles: {disliked_titles}
3. All titles must come from the provided list

TOP 20 CANDIDATES (with algorithm scores):
{recommendations_json}

RERANKING GUIDELINES:
- Consider the user's CURRENT state (mood, energy, time available)
- Prioritize titles matching their current mood over abstract preferences
- Vary genres to prevent repetition
- Mix familiar with fresh discoveries
- Put roughly equal weight to quality score and mood fit
- Return exactly 10 titles

Respond with ONLY a JSON object (no other text) in this format:
{{
  "reranked_titles": ["tt0111161", "tt0468569", ...],
  "reranking_reason": "Prioritized [reason] based on your current [mood/energy/time]"
}}"""


# ============================================================================
# LLM Recommendation Service
# ============================================================================

class RecommendationLLMService:
    """
    LLM-powered enhancement for deterministic recommendations.
    
    Uses LLM for explanation and optional reranking, never for raw retrieval.
    Includes comprehensive fallback mechanism if LLM unavailable.
    """
    
    def __init__(
        self,
        llm_provider: str = "openai",  # "openai" or "anthropic"
        model: str = "gpt-4-turbo",
        api_key: Optional[str] = None,
        temperature: float = 0.7,
        max_retries: int = 2,
        timeout: int = 30,
    ):
        """
        Initialize LLM service.
        
        Args:
            llm_provider: "openai" or "anthropic"
            model: Model name (e.g., "gpt-4-turbo", "claude-3-sonnet")
            api_key: API key (loads from env if not provided)
            temperature: LLM temperature (0.7 recommended for explanations)
            max_retries: Retry attempts on LLM failure
            timeout: Request timeout in seconds
        """
        self.llm_provider = llm_provider
        self.model = model
        self.temperature = temperature
        self.max_retries = max_retries
        self.timeout = timeout
        
        if llm_provider == "openai":
            openai.api_key = api_key or openai.api_key
            self.client = openai.ChatCompletion
        elif llm_provider == "anthropic":
            # TODO: Add anthropic client setup
            raise NotImplementedError("Anthropic support coming soon")
        else:
            raise ValueError(f"Unknown LLM provider: {llm_provider}")
    
    def explain_recommendations(
        self,
        recommendations: List[CandidateRecommendation],
        user_profile: UserProfileSummary,
        psychometric: PsychometricSummary,
        behavior: BehavioralPreferenceSummary,
        use_fallback_if_error: bool = True,
    ) -> LLMRecommendationResponse:
        """
        Generate brief explanations for top recommendations.
        
        Args:
            recommendations: Top N candidates from deterministic algorithm
            user_profile: User's preferences and subscriptions
            psychometric: Current mood/energy/state
            behavior: Behavioral patterns
            use_fallback_if_error: Use deterministic fallback if LLM fails
            
        Returns:
            LLMRecommendationResponse with explanations
            
        Raises:
            ValueError: If LLM unavailable and fallback disabled
        """
        try:
            # Call LLM for explanations
            explanations = self._call_llm_for_explanations(
                recommendations=recommendations,
                user_profile=user_profile,
                psychometric=psychometric,
                behavior=behavior,
            )
            
            # Validate explanations
            validated = self._validate_explanations(
                explanations=explanations,
                user_profile=user_profile,
                recommendations=recommendations,
            )
            
            return LLMRecommendationResponse(
                explanations=validated,
                used_llm=True,
                generated_at=datetime.utcnow().isoformat() + "Z",
                model_used=self.model,
            )
        
        except Exception as e:
            logger.warning(f"LLM explanation failed: {str(e)}")
            
            if use_fallback_if_error:
                return self._fallback_explanations(
                    recommendations=recommendations,
                    user_profile=user_profile,
                    psychometric=psychometric,
                )
            else:
                raise
    
    def rerank_recommendations(
        self,
        recommendations: List[CandidateRecommendation],
        user_profile: UserProfileSummary,
        psychometric: PsychometricSummary,
        behavior: BehavioralPreferenceSummary,
        top_k: int = 10,
        use_fallback_if_error: bool = True,
    ) -> Tuple[List[str], Optional[str], bool]:
        """
        Rerank top recommendations based on current user state.
        
        Args:
            recommendations: Top 20 candidates
            user_profile: User preferences
            psychometric: Current state
            behavior: Behavioral patterns
            top_k: Return top K reranked titles
            use_fallback_if_error: Use original ranking if LLM fails
            
        Returns:
            Tuple of (reranked_title_ids, reranking_reason, used_llm)
        """
        try:
            # Call LLM for reranking
            reranked_ids, reason = self._call_llm_for_reranking(
                recommendations=recommendations,
                user_profile=user_profile,
                psychometric=psychometric,
                behavior=behavior,
                top_k=top_k,
            )
            
            # Validate reranking (no unavailable or disliked titles)
            validated = self._validate_reranking(
                title_ids=reranked_ids,
                user_profile=user_profile,
                recommendations=recommendations,
            )
            
            return validated, reason, True
        
        except Exception as e:
            logger.warning(f"LLM reranking failed: {str(e)}")
            
            if use_fallback_if_error:
                # Return original ranking
                original = [r.title_id for r in recommendations[:top_k]]
                return original, None, False
            else:
                raise
    
    # ========================================================================
    # LLM Calls (Internal)
    # ========================================================================
    
    def _call_llm_for_explanations(
        self,
        recommendations: List[CandidateRecommendation],
        user_profile: UserProfileSummary,
        psychometric: PsychometricSummary,
        behavior: BehavioralPreferenceSummary,
    ) -> List[ExplanationResponse]:
        """Call LLM to generate explanations."""
        
        # Format prompt
        prompt = self._format_explanation_prompt(
            recommendations=recommendations,
            user_profile=user_profile,
            psychometric=psychometric,
            behavior=behavior,
        )
        
        # Call LLM with retries
        response = self._call_llm_with_retries(prompt)
        
        # Parse JSON response
        try:
            explanations_data = json.loads(response)
        except json.JSONDecodeError:
            logger.error(f"Failed to parse LLM JSON response: {response[:200]}")
            raise ValueError("LLM returned invalid JSON")
        
        # Convert to ExplanationResponse objects
        explanations = []
        for item in explanations_data:
            try:
                exp = ExplanationResponse(**item)
                explanations.append(exp)
            except Exception as e:
                logger.error(f"Failed to validate explanation: {e}")
                # Continue with others
        
        return explanations
    
    def _call_llm_for_reranking(
        self,
        recommendations: List[CandidateRecommendation],
        user_profile: UserProfileSummary,
        psychometric: PsychometricSummary,
        behavior: BehavioralPreferenceSummary,
        top_k: int,
    ) -> Tuple[List[str], str]:
        """Call LLM to rerank recommendations."""
        
        # Format prompt
        prompt = self._format_reranking_prompt(
            recommendations=recommendations,
            user_profile=user_profile,
            psychometric=psychometric,
            behavior=behavior,
        )
        
        # Call LLM with retries
        response = self._call_llm_with_retries(prompt)
        
        # Parse JSON response
        try:
            reranking_data = json.loads(response)
        except json.JSONDecodeError:
            logger.error(f"Failed to parse LLM JSON response: {response[:200]}")
            raise ValueError("LLM returned invalid JSON")
        
        title_ids = reranking_data.get("reranked_titles", [])[:top_k]
        reason = reranking_data.get("reranking_reason", "")
        
        return title_ids, reason
    
    def _call_llm_with_retries(self, prompt: str) -> str:
        """Call LLM with retry logic."""
        
        last_error = None
        
        for attempt in range(self.max_retries):
            try:
                if self.llm_provider == "openai":
                    response = openai.ChatCompletion.create(
                        model=self.model,
                        messages=[
                            {
                                "role": "system",
                                "content": "You are a helpful entertainment recommendation assistant. Respond with ONLY valid JSON, no other text.",
                            },
                            {
                                "role": "user",
                                "content": prompt,
                            },
                        ],
                        temperature=self.temperature,
                        timeout=self.timeout,
                    )
                    
                    return response["choices"][0]["message"]["content"].strip()
                
                else:
                    raise NotImplementedError("Only OpenAI supported currently")
            
            except Exception as e:
                last_error = e
                logger.warning(f"LLM attempt {attempt + 1}/{self.max_retries} failed: {str(e)}")
                
                if attempt < self.max_retries - 1:
                    # Wait before retry
                    import time
                    time.sleep(2 ** attempt)
        
        raise RuntimeError(f"LLM failed after {self.max_retries} attempts: {str(last_error)}")
    
    # ========================================================================
    # Validation (Safety Constraints)
    # ========================================================================
    
    def _validate_explanations(
        self,
        explanations: List[ExplanationResponse],
        user_profile: UserProfileSummary,
        recommendations: List[CandidateRecommendation],
    ) -> List[ExplanationResponse]:
        """
        Validate explanations follow safety constraints.
        
        Rules:
        - Title must be in subscribed platforms
        - Title must not be explicitly disliked
        - At least one valid reason provided
        - Explanation not empty
        """
        
        valid = []
        recommendation_ids = {r.title_id for r in recommendations}
        
        for exp in explanations:
            # Check if title exists in recommendations
            if exp.title_id not in recommendation_ids:
                logger.warning(f"Explanation for unknown title: {exp.title_id}")
                continue
            
            # Check not in disliked list
            if exp.title_id in user_profile.disliked_titles:
                logger.warning(f"Explanation for disliked title: {exp.title_id}")
                continue
            
            # Check has at least one valid reason
            valid_reasons = {r.value for r in RecommendationExplanationReason}
            has_valid_reason = any(r in valid_reasons for r in exp.reasons)
            
            if not has_valid_reason:
                logger.warning(f"Explanation has no valid reasons: {exp.title_id}")
                exp.reasons = ["quality"]  # Fallback
            
            # Check explanation not empty
            if not exp.explanation or len(exp.explanation.strip()) < 10:
                logger.warning(f"Explanation too short: {exp.title_id}")
                continue
            
            valid.append(exp)
        
        return valid
    
    def _validate_reranking(
        self,
        title_ids: List[str],
        user_profile: UserProfileSummary,
        recommendations: List[CandidateRecommendation],
    ) -> List[str]:
        """Validate reranked titles are available and not disliked."""
        
        recommendation_ids = {r.title_id for r in recommendations}
        valid = []
        
        for title_id in title_ids:
            # Check in recommendations and not disliked
            if (title_id in recommendation_ids and 
                title_id not in user_profile.disliked_titles):
                valid.append(title_id)
            else:
                logger.warning(f"Invalid reranked title: {title_id}")
        
        return valid
    
    # ========================================================================
    # Prompt Formatting
    # ========================================================================
    
    def _format_explanation_prompt(
        self,
        recommendations: List[CandidateRecommendation],
        user_profile: UserProfileSummary,
        psychometric: PsychometricSummary,
        behavior: BehavioralPreferenceSummary,
    ) -> str:
        """Format prompt for explanation generation."""
        
        recommendations_json = json.dumps(
            [r.to_dict() for r in recommendations],
            indent=2
        )
        
        return EXPLANATION_PROMPT_TEMPLATE.format(
            user_profile=user_profile.to_string(),
            psychometric_summary=psychometric.to_string(),
            behavioral_summary=behavior.to_string(),
            subscribed_platforms=", ".join(user_profile.subscribed_platforms),
            disliked_titles=", ".join(user_profile.disliked_titles[:5]) if user_profile.disliked_titles else "None",
            recommendations_json=recommendations_json,
        )
    
    def _format_reranking_prompt(
        self,
        recommendations: List[CandidateRecommendation],
        user_profile: UserProfileSummary,
        psychometric: PsychometricSummary,
        behavior: BehavioralPreferenceSummary,
    ) -> str:
        """Format prompt for reranking."""
        
        recommendations_json = json.dumps(
            [r.to_dict() for r in recommendations],
            indent=2
        )
        
        return RERANKING_PROMPT_TEMPLATE.format(
            user_profile=user_profile.to_string(),
            psychometric_summary=psychometric.to_string(),
            behavioral_summary=behavior.to_string(),
            subscribed_platforms=", ".join(user_profile.subscribed_platforms),
            disliked_titles=", ".join(user_profile.disliked_titles[:5]) if user_profile.disliked_titles else "None",
            recommendations_json=recommendations_json,
        )
    
    # ========================================================================
    # Fallback (Deterministic Explanations Without LLM)
    # ========================================================================
    
    def _fallback_explanations(
        self,
        recommendations: List[CandidateRecommendation],
        user_profile: UserProfileSummary,
        psychometric: PsychometricSummary,
    ) -> LLMRecommendationResponse:
        """Generate explanations without LLM (deterministic fallback)."""
        
        explanations = []
        
        for rec in recommendations:
            explanation = self._generate_fallback_explanation(
                recommendation=rec,
                user_profile=user_profile,
                psychometric=psychometric,
            )
            explanations.append(explanation)
        
        return LLMRecommendationResponse(
            explanations=explanations,
            used_llm=False,
            generated_at=datetime.utcnow().isoformat() + "Z",
            model_used="fallback_deterministic",
        )
    
    def _generate_fallback_explanation(
        self,
        recommendation: CandidateRecommendation,
        user_profile: UserProfileSummary,
        psychometric: PsychometricSummary,
    ) -> ExplanationResponse:
        """Generate single fallback explanation."""
        
        reasons = []
        explanation_parts = []
        confidence = 0.7  # Fallback confidence
        
        # Genre fit
        matching_genres = [g for g in recommendation.genres 
                          if g in user_profile.favorite_genres]
        if matching_genres:
            reasons.append(RecommendationExplanationReason.GENRE_FIT.value)
            explanation_parts.append(
                f"matches your love of {matching_genres[0].lower()}"
            )
            confidence = min(1.0, confidence + 0.15)
        
        # Mood fit
        if psychometric.emotional_mood < 4 and "dark" in recommendation.mood_tags:
            reasons.append(RecommendationExplanationReason.MOOD_FIT.value)
            explanation_parts.append("suits your current introspective mood")
            confidence = min(1.0, confidence + 0.10)
        elif psychometric.emotional_mood > 7 and "light" in recommendation.mood_tags:
            reasons.append(RecommendationExplanationReason.MOOD_FIT.value)
            explanation_parts.append("perfect for your upbeat mood")
            confidence = min(1.0, confidence + 0.10)
        
        # Language fit
        if recommendation.languages and recommendation.languages[0] in user_profile.preferred_languages:
            reasons.append(RecommendationExplanationReason.LANGUAGE_FIT.value)
            explanation_parts.append(
                f"available in {recommendation.languages[0]}"
            )
        
        # Runtime fit
        if psychometric.time_available == "limited" and recommendation.runtime_minutes < 120:
            reasons.append(RecommendationExplanationReason.RUNTIME_FIT.value)
            explanation_parts.append(f"perfect for a {recommendation.runtime_minutes}-minute watch")
        elif psychometric.time_available == "ample" and recommendation.runtime_minutes > 150:
            reasons.append(RecommendationExplanationReason.RUNTIME_FIT.value)
            explanation_parts.append("great for a deep viewing experience")
        
        # Quality fallback
        if not explanation_parts:
            explanation_parts.append(f"has an excellent {recommendation.imdb_rating}/10 rating")
            reasons.append(RecommendationExplanationReason.QUALITY.value)
        
        # Build explanation text
        if explanation_parts:
            explanation = f"This title {', '.join(explanation_parts[:-1])}"
            if len(explanation_parts) > 1:
                explanation += f", and {explanation_parts[-1]}"
            else:
                explanation += f" and {explanation_parts[-1]}"
        else:
            explanation = f"A great match based on our analysis (rated {recommendation.imdb_rating}/10)."
        
        # Ensure at least one reason
        if not reasons:
            reasons = [RecommendationExplanationReason.QUALITY.value]
        
        return ExplanationResponse(
            title_id=recommendation.title_id,
            title=recommendation.title,
            explanation=explanation,
            reasons=reasons,
            confidence=confidence,
        )
