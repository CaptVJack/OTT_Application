# Recommendation Engine - Quick Reference

## Import Statement
```python
from app.services.recommendation_engine import (
    HybridRecommendationEngine,
    UserPreferences,
    PsychometricProfile,
    UserFeedback,
    TitleMetadata,
    RecommendationResult,
)
```

## Main Engine Usage

### Create Engine
```python
engine = HybridRecommendationEngine(
    diversity_weight=0.1,    # Optional, default 0.1
    novelty_weight=0.05,     # Optional, default 0.05
)
```

### Call Recommendation
```python
results = engine.recommend(
    user_prefs: UserPreferences,        # User's stated preferences
    psychometric: PsychometricProfile,  # Current mood/energy/state
    feedback: UserFeedback,             # Historical liked/disliked/skipped
    catalog: List[TitleMetadata],       # Titles to score
    top_k: int = 20,                    # Return top N recommendations
) -> List[RecommendationResult]
```

## Input Data Models

### UserPreferences
```python
UserPreferences(
    user_id: str = "user_123",
    country: str = "US",
    subscribed_platforms: List[str] = ["Netflix", "Prime Video"],
    favorite_genres: List[str] = ["Action", "Sci-Fi", "Drama"],  # Ordered
    preferred_languages: List[str] = ["English"],
    preferred_content_types: List[str] = ["movie", "series"],
)
```

### PsychometricProfile
```python
PsychometricProfile(
    user_id: str = "user_123",
    energy_level: float = 7.0,          # 1-10: Tired → Energetic
    emotional_mood: float = 7.5,        # 1-10: Sad → Happy
    attention_span: float = 8.0,        # 1-10: Scattered → Focused
    social_context: str = "alone",      # alone, family, kids, friends, partner
    time_commitment: float = 7.0,       # 1-10: No time → Plenty of time
)
```

### UserFeedback
```python
UserFeedback(
    user_id: str = "user_123",
    liked_titles: List[str] = ["tt1375666", "tt0468569"],  # title_ids
    disliked_titles: List[str] = [],
    skipped_titles: List[str] = [],
)
```

### TitleMetadata
```python
TitleMetadata(
    title_id: str = "tt0111161",
    title: str = "The Shawshank Redemption",
    content_type: str = "movie",                    # movie, series, documentary
    genres: List[str] = ["Drama", "Adventure"],
    mood_tags: List[str] = ["dark", "hopeful"],
    complexity_tags: List[str] = ["serious", "character-driven"],
    languages: List[str] = ["English"],
    runtime_minutes: int = 142,
    directors: List[str] = ["Frank Darabont"],
    cast: List[str] = ["Tim Robbins", "Morgan Freeman"],
    year: int = 1994,
    imdb_rating: float = 9.3,
    available_platforms: List[str] = ["Netflix", "HuluPlus"],
    available_country: str = "US",
    popularity_score: float = 85.5,
)
```

## Output Model

### RecommendationResult
```python
RecommendationResult(
    rank: int = 1,                          # 1-20
    title_id: str = "tt0111161",
    title: str = "The Shawshank Redemption",
    match_score: float = 92.5,              # 0-100
    explanation: str = "Matches your favorite genres...",
    components: Dict[str, float] = {       # Component breakdown
        "explicit_preferences": 85,
        "psychometric_fit": 95,
        "feedback_boost": 90,
        "content_quality": 85,
    }
)
```

---

## Common Patterns

### Load From Database
```python
from app.models.models import User, UserProfile, PsychometricAnswer, UserFeedback

user_db = db.query(User).filter_by(id=user_id).first()
profile = user_db.profile

prefs = UserPreferences(
    user_id=user_id,
    country=profile.country,
    subscribed_platforms=[s.platform for s in user_db.subscriptions],
    favorite_genres=profile.favorite_genres,
    preferred_languages=[profile.language],
    preferred_content_types=profile.preferred_content_types,
)

# Get latest psychometric assessment
latest_assessment = db.query(PsychometricAnswer)\
    .filter_by(user_id=user_id)\
    .order_by(PsychometricAnswer.created_at.desc())\
    .first()

psychometric = PsychometricProfile(
    user_id=user_id,
    energy_level=latest_assessment.energy_level,
    emotional_mood=latest_assessment.emotional_mood,
    attention_span=latest_assessment.attention_span,
    social_context=latest_assessment.social_context,
    time_commitment=latest_assessment.time_commitment,
)

# Get feedback
feedback_db = db.query(UserFeedback).filter_by(user_id=user_id).all()
feedback = UserFeedback(
    user_id=user_id,
    liked_titles=[f.title_id for f in feedback_db if f.feedback_type=="interested"],
    disliked_titles=[f.title_id for f in feedback_db if f.feedback_type=="not_interested"],
    skipped_titles=[f.title_id for f in feedback_db if f.feedback_type=="will_watch_later"],
)

# Load catalog
catalog_db = db.query(Title).all()
catalog = [title_db_to_metadata(t) for t in catalog_db]

# Generate recommendations
results = engine.recommend(prefs, psychometric, feedback, catalog)
```

### Batch Processing
```python
from app.services.recommendation_engine import RecommendationEngineWithPandas
import pandas as pd

engine = HybridRecommendationEngine()
pandas_engine = RecommendationEngineWithPandas(engine)

# Convert catalog to DataFrame
catalog_df = pd.read_csv("titles.csv")

# Score for single user (vectorized)
scored_df = pandas_engine.score_catalog_for_user(
    user_prefs=prefs,
    psychometric=psychometric,
    feedback=feedback,
    catalog_df=catalog_df,
)

# Get top 20
top_20 = scored_df.nlargest(20, 'total_score')
results = [SomeConversionFunction(row) for _, row in top_20.iterrows()]
```

### Component Analysis
```python
# Understand what drives recommendations
import pandas as pd

components_data = []
for rec in results:
    for component, score in rec.components.items():
        components_data.append({
            'title': rec.title,
            'component': component,
            'score': score,
        })

df = pd.DataFrame(components_data)
print(df.groupby('component')['score'].mean())
# Component importance across all recommendations
```

---

## Configuration Tuning

### Default Weights (30/40/20/10)
```python
# Current: Psychometric as primary (40%)
engine = HybridRecommendationEngine()
# Weights in _score_titles():
#   30% explicit preferences
#   40% psychometric fit       ← PRIMARY
#   20% feedback boost
#   10% content quality
```

### Adjust for Different Scenarios

**Scenario 1: New User (No Feedback)**
- Increase explicit preferences weight → 40%
- Reduce feedback weight → 10%
- Keep psychometric high → 40%

**Scenario 2: Power User (Strong Feedback)**
- Increase feedback weight → 30%
- Reduce explicit preferences → 20%
- Keep psychometric → 40%
- Reduce quality weight → 10%

**Scenario 3: More Diverse Results**
```python
engine = HybridRecommendationEngine(
    diversity_weight=0.2,  # Increased from 0.1
    novelty_weight=0.10,   # Increased from 0.05
)
```

**Scenario 4: Popular Content Focus**
```python
engine = HybridRecommendationEngine(
    novelty_weight=0.0,  # Disable novelty adjustment
    # Results will favor blockbusters
)
```

---

## Testing Sample Data

### Quick Test
```python
from app.services.recommendation_examples import (
    create_sample_user_preferences,
    create_sample_psychometric,
    create_sample_feedback,
    create_sample_catalog,
)

engine = HybridRecommendationEngine()
results = engine.recommend(
    user_prefs=create_sample_user_preferences(),
    psychometric=create_sample_psychometric(),
    feedback=create_sample_feedback(),
    catalog=create_sample_catalog(),
    top_k=20,
)

for rec in results:
    print(f"{rec.rank}. {rec.title}: {rec.match_score:.0f}%")
```

### Psychometric Variations
```python
# Test how recommendations change with mood
tired_psycho = PsychometricProfile(
    energy_level=2.0,
    emotional_mood=3.0,
    attention_span=4.0,
    social_context="alone",
    time_commitment=2.0,
)

energetic_psycho = PsychometricProfile(
    energy_level=9.0,
    emotional_mood=8.0,
    attention_span=9.0,
    social_context="alone",
    time_commitment=8.0,
)

tired_results = engine.recommend(..., psychometric=tired_psycho)
energetic_results = engine.recommend(..., psychometric=energetic_psycho)

# Compare top recommendations
print("Tired:", [r.title for r in tired_results[:5]])
print("Energetic:", [r.title for r in energetic_results[:5]])
```

---

## Debugging Tips

### Check Filtering
```python
filtered = engine._filter_titles(user_prefs, catalog)
print(f"Filtered {len(catalog)} → {len(filtered)} titles")
# If very few: Check genre/language/platform filters
```

### Check Scoring
```python
scored = engine._score_titles(
    filtered, user_prefs, psychometric, feedback
)
# Look at top scores
print([(t.title, score) for t, score in sorted(
    zip(filtered, scores), key=lambda x: x[1], reverse=True
)[:10]])
```

### Check Explanations
```python
for rec in results[:5]:
    print(f"{rec.title}")
    print(f"  Score: {rec.match_score:.0f}")
    print(f"  Explanation: {rec.explanation}")
    print(f"  Components: {rec.components}")
```

---

## Performance Notes

| Catalog Size | Time | Method |
|--------------|------|--------|
| 100 titles | ~2ms | Sequential (current) |
| 1,000 titles | ~20ms | Sequential |
| 10,000 titles | ~200ms | Sequential |
| 100,000 titles | ~2s | Sequential |

**Optimization:** Use RecommendationEngineWithPandas for 10k+ catalogs (10x faster)

---

## Common Errors & Solutions

| Error | Cause | Solution |
|-------|-------|----------|
| `No qualifying titles` | Filter too strict | Add genre/platform/language combinations |
| `All same genre` | Diversity weight too low | Increase `diversity_weight` to 0.2+ |
| `All blockbusters` | Novelty weight 0 | Set `novelty_weight` > 0.05 |
| `Ignores mood` | Psychometric weight checked | Verify `_score_titles()` weights |
| `LookupError` | Title not in metadata | Check title_id exists in catalog |

---

## Related Files

- **Implementation:** [recommendation_engine.py](backend/app/services/recommendation_engine.py)
- **Examples:** [recommendation_examples.py](backend/app/services/recommendation_examples.py)
- **Full Guide:** [RECOMMENDATION_ENGINE_GUIDE.md](RECOMMENDATION_ENGINE_GUIDE.md)
- **Implementation Summary:** [RECOMMENDATION_ENGINE_IMPLEMENTATION_SUMMARY.md](RECOMMENDATION_ENGINE_IMPLEMENTATION_SUMMARY.md)
- **Database Schema:** [DATABASE_SCHEMA_COMPLETE.md](DATABASE_SCHEMA_COMPLETE.md)

---

**Status:** ✅ Ready for Use  
**Version:** 1.0.0  
**Last Updated:** March 2026
