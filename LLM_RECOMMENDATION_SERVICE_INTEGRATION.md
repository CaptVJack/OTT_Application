# LLM Recommendation Service - Integration Guide

## Overview

The **RecommendationLLMService** is a specialized LLM-powered enhancement layer for the deterministic recommendation algorithm. It provides:

- **Personalized explanations** for why titles are recommended
- **Optional reranking** based on current user mood/context
- **Safety validation** ensuring constraints are never violated
- **Fallback mechanism** for graceful degradation when LLM unavailable

### Key Design Principle

**LLM is never used for raw retrieval.** The deterministic algorithm generates top candidates; LLM only explains and optionally reorders them.

---

## Service Interface

### Core Methods

#### 1. `explain_recommendations()`

Generates brief, personalized explanations for top recommendations.

```python
response = llm_service.explain_recommendations(
    recommendations: List[CandidateRecommendation],
    user_profile: UserProfileSummary,
    psychometric: PsychometricSummary,
    behavior: BehavioralPreferenceSummary,
    use_fallback_if_error: bool = True,
) -> LLMRecommendationResponse
```

**Returns:**
- List of `ExplanationResponse` objects with:
  - `title_id`, `title`: Recommendation metadata
  - `explanation`: 1-2 sentence personalized explanation
  - `reasons`: List of why it fits (genre_fit, mood_fit, language_fit, runtime_fit, similar_liked_content, quality, novelty)
  - `confidence`: 0.0-1.0 (LLM confidence in explanation)
  - `used_llm`: Boolean indicating if LLM was used vs fallback
  - `model_used`: Which model generated the response

#### 2. `rerank_recommendations()`

Reranks top 20 recommendations into optimal top 10 based on current mood.

```python
reranked_ids, reason, used_llm = llm_service.rerank_recommendations(
    recommendations: List[CandidateRecommendation],
    user_profile: UserProfileSummary,
    psychometric: PsychometricSummary,
    behavior: BehavioralPreferenceSummary,
    top_k: int = 10,
    use_fallback_if_error: bool = True,
) -> Tuple[List[str], Optional[str], bool]
```

**Returns:**
- `reranked_ids`: List of reranked title IDs in optimal order
- `reason`: Natural language explanation of reranking strategy (e.g., "Prioritized character-driven dramas based on your contemplative mood")
- `used_llm`: Boolean indicating if LLM was used

---

## Input Data Models

### UserProfileSummary
```python
@dataclass
class UserProfileSummary:
    user_id: str
    favorite_genres: List[str]           # e.g., ["Drama", "Sci-Fi", "Thriller"]
    preferred_languages: List[str]       # e.g., ["English", "Spanish"]
    subscribed_platforms: List[str]      # e.g., ["Netflix", "Prime Video", "HBO Max"]
    disliked_titles: List[str]           # e.g., ["tt0816692", "tt1345836"]
```

### PsychometricSummary
```python
@dataclass
class PsychometricSummary:
    energy_level: float           # 1-10 (1=exhausted, 10=energetic)
    emotional_mood: float         # 1-10 (1=sad, 10=happy)
    attention_span: float         # 1-10 (1=scattered, 10=very focused)
    social_context: str           # "alone" | "family" | "kids" | "friends" | "partner"
    time_available: str           # "limited" | "moderate" | "ample"
```

### BehavioralPreferenceSummary
```python
@dataclass
class BehavioralPreferenceSummary:
    recently_liked_genres: List[str]     # Genres user watched recently
    often_skipped_genres: List[str]      # Genres user abandons
    preferred_cast_members: List[str]    # Favorite actors
    preferred_directors: List[str]       # Favorite directors
    watch_time_distribution: Dict[str, float]  # {"movies": 0.65, "series": 0.35}
```

### CandidateRecommendation
```python
@dataclass
class CandidateRecommendation:
    rank: int
    title_id: str
    title: str
    match_score: float                   # 0-100
    genres: List[str]
    mood_tags: List[str]
    languages: List[str]
    runtime_minutes: int
    directors: List[str]
    cast: List[str]
    year: int
    imdb_rating: float
    available_platforms: List[str]
    components: Dict[str, float]         # {explicit, psychometric, feedback, quality}
```

---

## Output Data Models

### ExplanationResponse
```python
class ExplanationResponse(BaseModel):
    title_id: str
    title: str
    explanation: str                     # Personalized 1-2 sentence explanation
    reasons: List[str]                  # At least one of: genre_fit, mood_fit, 
                                        # language_fit, runtime_fit, 
                                        # similar_liked_content, quality, novelty
    confidence: float                    # 0.0-1.0
```

**Example:**
```json
{
  "title_id": "tt0111161",
  "title": "The Shawshank Redemption",
  "explanation": "This acclaimed drama perfectly matches your love of character-driven storytelling. At 142 minutes, it allows you to settle in for a meaningful watch—ideal for your current contemplative mood.",
  "reasons": ["genre_fit", "mood_fit", "runtime_fit", "language_fit"],
  "confidence": 0.95
}
```

### LLMRecommendationResponse
```python
class LLMRecommendationResponse(BaseModel):
    explanations: List[ExplanationResponse]
    reranked_top_10: Optional[List[str]] = None
    reranking_reason: Optional[str] = None
    used_llm: bool                      # False if fallback used
    generated_at: str                   # ISO timestamp
    model_used: str                     # e.g., "gpt-4-turbo" or "fallback_deterministic"
```

---

## Safety Constraints (Enforced)

### 1. Platform Availability
- ✅ Only recommend titles from `subscribed_platforms`
- ✅ Never recommend titles outside user's streaming subscriptions

### 2. Explicit Dislikes
- ✅ Never recommend titles in `disliked_titles`
- ✅ Validation removes any LLM-suggested disliked titles

### 3. Explanation Requirements
- ✅ Every explanation must mention at least ONE valid reason
- ✅ If LLM forgets, system adds "quality" as fallback
- ✅ Explains must be substantive (minimum 10 characters)

### 4. Recommendation Validity
- ✅ All reranked titles must come from original candidate list
- ✅ No new titles introduced by reranking
- ✅ Invalid suggestions are filtered out

---

## Prompt Templates

### Explanation Generation Template

```
You are a helpful entertainment recommendation assistant. Your job is to provide 
brief, personalized explanations for why specific titles are recommended to a user.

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

Respond with ONLY valid JSON array (no other text)...
```

### Reranking Template

```
You are an expert entertainment curator. Given a user's profile, current mood, 
and top 20 recommendations from an algorithm, your job is to reorder them into 
the optimal top 10 for THIS MOMENT.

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

Respond with ONLY a JSON object (no other text)...
```

---

## Fallback Mechanism

When LLM is unavailable (timeout, API error, invalid response), the service gracefully falls back to **deterministic explanations**:

```python
def _fallback_explanations(...) -> LLMRecommendationResponse:
    """Generates explanations without LLM"""
```

### Fallback Logic

For each recommendation, checks:

1. **Genre Fit** → If any matching favorite genres
2. **Mood Fit** → If mood tags align with psychometric state
3. **Language Fit** → If preferred language available
4. **Runtime Fit** → If duration matches available time
5. **Quality Fallback** → If nothing else, explains IMDb rating

**Example Fallback Explanation:**
```
"This title matches your love of drama and is perfect for a 142-minute watch 
session, available in English."
```

### Benefits

- ✅ Zero downtime - always returns explanations
- ✅ Transparent - `used_llm: false` indicates fallback
- ✅ Deterministic - consistent results regardless of LLM state
- ✅ Cost-effective - no LLM call when unavailable

---

## API Endpoints

### Endpoint 1: Generate Explanations

```
POST /api/recommendations/explain?user_id=user_123&top_k=10
```

**Query Parameters:**
- `user_id` (required): User ID
- `top_k` (optional): Number of recommendations to explain (5-20, default 10)

**Request Body:** None (user data loaded from database)

**Response:**
```json
{
  "explanations": [
    {
      "title_id": "tt0111161",
      "title": "The Shawshank Redemption",
      "explanation": "...",
      "reasons": ["genre_fit", "mood_fit"],
      "confidence": 0.95
    }
  ],
  "used_llm": true,
  "model_used": "gpt-4-turbo",
  "generated_at": "2026-03-18T15:30:00Z"
}
```

### Endpoint 2: Rerank Recommendations

```
POST /api/recommendations/{user_id}/rerank?top_k=10
```

**Path Parameters:**
- `user_id`: User ID

**Query Parameters:**
- `top_k` (optional): Return top K (5-20, default 10)

**Response:**
```json
{
  "reranked_titles": ["tt0111161", "tt0468569", "..."],
  "reranking_reason": "Prioritized character-driven dramas based on your contemplative mood.",
  "used_llm": true
}
```

---

## Integration with Deterministic Engine

### Typical Workflow

```python
# Step 1: Get top 20 from deterministic algorithm
from recommendation_engine import HybridRecommendationEngine

engine = HybridRecommendationEngine()
algorithm_results = engine.recommend(
    user_prefs=user_prefs,
    psychometric=psychometric,
    feedback=feedback,
    catalog=catalog,
    top_k=20,
)

# Step 2: Convert to CandidateRecommendation format
candidates = [
    CandidateRecommendation(
        rank=r.rank,
        title_id=r.title_id,
        title=r.title,
        match_score=r.match_score,
        # ... other fields ...
    )
    for r in algorithm_results
]

# Step 3: Call LLM service for explanations
llm_service = RecommendationLLMService(
    llm_provider="openai",
    model="gpt-4-turbo",
)

response = llm_service.explain_recommendations(
    recommendations=candidates,
    user_profile=user_profile,
    psychometric=psychometric,
    behavior=behavior,
    use_fallback_if_error=True,  # Safe fallback
)

# Step 4: Optional reranking
reranked_ids, reason, used_llm = llm_service.rerank_recommendations(
    recommendations=candidates,
    user_profile=user_profile,
    psychometric=psychometric,
    behavior=behavior,
    top_k=10,
    use_fallback_if_error=True,
)

# Step 5: Build final response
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
    "llm_enhanced": response.used_llm,
    "reranked": used_llm,
}
```

---

## Configuration

### Service Initialization

```python
llm_service = RecommendationLLMService(
    llm_provider="openai",          # "openai" or "anthropic"
    model="gpt-4-turbo",            # Model name
    api_key=None,                   # Loads from env if not provided
    temperature=0.7,                # 0-1 (0=deterministic, 1=creative)
    max_retries=2,                  # Retry attempts on failure
    timeout=30,                     # Request timeout in seconds
)
```

### Environment Variables

```bash
# .env
OPENAI_API_KEY=sk-...
LLM_PROVIDER=openai
LLM_MODEL=gpt-4-turbo
LLM_TEMPERATURE=0.7
```

---

## Error Handling

### Scenario 1: LLM Timeout
- Retries 2x with exponential backoff
- Falls back to deterministic if all retries fail
- Logs warning; never crashes

### Scenario 2: Invalid JSON from LLM
- Attempts to parse response
- Retries if JSON malformed
- Returns deterministic fallback on failure

### Scenario 3: LLM Violates Constraints
- Validation layer catches disliked/unavailable titles
- Removes offending recommendations
- Logs warning for monitoring

### Scenario 4: API Unavailable
- If `use_fallback_if_error=True`, returns fallback explanations
- If `False`, raises `RuntimeError` with clear message

---

## Performance & Cost

### Latency

- **With LLM**: 2-5 seconds (includes prompt formatting + API call)
- **Fallback**: <100ms (pure Python logic)
- **Recommendation**: Use fallback for time-sensitive paths

### Token Usage (OpenAI)

Per recommendation set (10 titles):
- **Prompt**: ~500 tokens (user profile + recommendations)
- **Completion**: ~300 tokens (explanations)
- **Total**: ~800 tokens per request

**Cost estimate**: ~$0.02 per explanation request (at GPT-4 pricing)

### Optimization Tips

1. **Batch processing**: Call once per user session, cache results
2. **Reduce top_k**: Explain top 5-10 instead of top 20
3. **Reranking optional**: Only rerank if user explicitly requests
4. **Fallback as default**: Use fallback for cold starts, LLM for returning users

---

## Testing & Examples

### Example 1: Basic Explanation
```python
# See llm_recommendation_examples.py: example_basic_explanations()
```

### Example 2: Reranking by Mood
```python
# See llm_recommendation_examples.py: example_reranking_by_mood()
```

### Example 3: Fallback Without LLM
```python
# See llm_recommendation_examples.py: example_fallback_without_llm()
```

### Example 4: Error Handling
```python
# See llm_recommendation_examples.py: example_error_handling()
```

---

## Files

| File | Purpose | Details |
|------|---------|---------|
| `llm_recommendation_service.py` | Core service | 500+ lines, all business logic |
| `llm_recommendation_examples.py` | Usage examples | 600+ lines, 7 detailed scenarios |
| `llm_recommendations.py` | API integration | 150+ lines, FastAPI endpoints |
| `main.py` | App initialization | Registers LLM router |

---

## API Reference

### RecommendationLLMService

| Method | Parameters | Returns | Purpose |
|--------|-----------|---------|---------|
| `explain_recommendations()` | recommendations, user_profile, psychometric, behavior, use_fallback | LLMRecommendationResponse | Generate explanations |
| `rerank_recommendations()` | recommendations, user_profile, psychometric, behavior, top_k, use_fallback | (List[str], Optional[str], bool) | Rerank by mood |
| `_call_llm_with_retries()` | prompt | str | Internal: LLM call with retries |
| `_validate_explanations()` | explanations, user_profile, recommendations | List[ExplanationResponse] | Internal: Safety validation |
| `_validate_reranking()` | title_ids, user_profile, recommendations | List[str] | Internal: Reranking validation |
| `_fallback_explanations()` | recommendations, user_profile, psychometric | LLMRecommendationResponse | Internal: Deterministic fallback |

---

## Future Enhancements

- [ ] Anthropic Claude support
- [ ] Multi-language prompt templates
- [ ] Custom prompt injection via configuration
- [ ] Streaming responses for real-time explanations
- [ ] Explanation quality metrics & logging
- [ ] A/B testing different prompt templates
- [ ] Explanation caching for identical requests

---

## License & Attribution

Part of CinemaMatch - Open source movie recommendation engine.

**Version**: 1.0.0  
**Last Updated**: March 2026
