# Zustand Store - Complete API Reference

## Store Hook Usage

```typescript
import { useRecommendationStore } from '@/store/recommendationStore';

const {
  // State
  onboarding,
  recommendations,
  loading,
  error,
  
  // Methods
  goToStep,
  completeStep,
  updateUserProfile,
  updatePreferences,
  getPreferences,
  setAssessmentResult,
  getAssessmentResult,
  addRefinement,
  removeRefinement,
  getRefinements,
  clearRefinements,
  hasRefinement,
  setRecommendations,
  getRecommendations,
  clearRecommendations,
  setLoading,
  setError,
  reset,
  getProgress,
} = useRecommendationStore();
```

---

## Onboarding Navigation

| Method | Parameters | Returns | Purpose |
|--------|-----------|---------|---------|
| `goToStep()` | `step: OnboardingStep` | `void` | Move to a specific step |
| `completeStep()` | `step: OnboardingStep` | `void` | Mark step as completed |
| `getProgress()` | None | `0-100` | Get completion percentage |

**Example**:
```typescript
goToStep(OnboardingStep.PSYCHOMETRIC);
completeStep(OnboardingStep.ONBOARDING);
const progress = getProgress();  // 50
```

---

## User Preferences Management

| Method | Parameters | Returns | Purpose |
|--------|-----------|---------|---------|
| `updateUserProfile()` | `profile: Partial<UserProfile>` | `void` | Update user info |
| `updatePreferences()` | `prefs: Partial<UserPreferences>` | `void` | Update preferences (auto-saves) |
| `getPreferences()` | None | `Partial<UserPreferences>` | Get current preferences |

**Example**:
```typescript
updatePreferences({
  ottServices: ['Netflix', 'Prime Video'],
  genres: ['Drama', 'Sci-Fi'],
  languages: ['English'],
});

const prefs = getPreferences();
console.log(prefs.genres);  // ['Drama', 'Sci-Fi']
```

---

## Psychometric Assessment

| Method | Parameters | Returns | Purpose |
|--------|-----------|---------|---------|
| `setAssessmentResult()` | `result: AssessmentResult` | `void` | Store assessment results |
| `getAssessmentResult()` | None | `Partial<AssessmentResult>` | Get assessment results |

**Example**:
```typescript
setAssessmentResult({
  userId: 'user123',
  responses: [
    { questionId: 'energy', value: 7, timestamp: '2026-03-24T...' },
    { questionId: 'mood', value: 8, timestamp: '2026-03-24T...' },
  ],
  discoveredGenreAffinities: [
    { genre: 'Drama', score: 85 },
    { genre: 'Comedy', score: 70 },
  ],
  personalityTraits: ['contemplative', 'focused'],
  recommendedMoodTags: ['cathartic', 'moving'],
});

const assessment = getAssessmentResult();
console.log(assessment.personalityTraits);  // ['contemplative', 'focused']
```

---

## Title Refinements (Feedback)

| Method | Parameters | Returns | Purpose |
|--------|-----------|---------|---------|
| `addRefinement()` | `refinement: TitleRefinement` | `void` | Add like/dislike for a title |
| `removeRefinement()` | `refinementId: string` | `void` | Remove feedback for a title |
| `getRefinements()` | None | `TitleRefinement[]` | Get all refinements |
| `clearRefinements()` | None | `void` | Clear all refinements |
| `hasRefinement()` | `titleId: string` | `boolean` | Check if title has feedback |

**Example**:
```typescript
// User likes a title
addRefinement({
  id: 'tt0111161',
  title: 'The Shawshank Redemption',
  liked: true,
  reason: 'Great acting',
  timestamp: new Date().toISOString(),
});

// User dislikes a title
addRefinement({
  id: 'tt0468569',
  title: 'Horror Movie',
  liked: false,
  timestamp: new Date().toISOString(),
});

// Check status
if (hasRefinement('tt0111161')) {
  console.log('Already rated this');
}

// Get all
const refinements = getRefinements();
console.log(refinements.length);  // 2

// Remove
removeRefinement('tt0111161');

// Clear all
clearRefinements();
```

---

## Recommendations Management

| Method | Parameters | Returns | Purpose |
|--------|-----------|---------|---------|
| `setRecommendations()` | `recs: Recommendation[]` | `void` | Store recommendations (from API) |
| `getRecommendations()` | None | `Recommendation[]` | Get recommendations from store |
| `clearRecommendations()` | None | `void` | Clear all recommendations |

**Example**:
```typescript
// After fetching from API
const response = await fetch('/api/recommendations', {
  method: 'POST',
  body: JSON.stringify({
    preferences: getPreferences(),
    assessment: getAssessmentResult(),
    refinements: getRefinements(),
  }),
});
const data = await response.json();
setRecommendations(data);

// Get recommendations
const recs = getRecommendations();
recs.forEach((rec) => {
  console.log(`${rec.movie.title}: ${rec.matchScore}%`);
});

// Clear
clearRecommendations();
```

---

## UI State Management

| Method | Parameters | Returns | Purpose |
|--------|-----------|---------|---------|
| `setLoading()` | `loading: boolean` | `void` | Set loading state |
| `setError()` | `error: string \| null` | `void` | Set error message |

**Example**:
```typescript
setLoading(true);
try {
  const data = await fetchData();
  setRecommendations(data);
  setError(null);
} catch (err) {
  setError(err.message);
} finally {
  setLoading(false);
}
```

---

## Utility Methods

| Method | Parameters | Returns | Purpose |
|--------|-----------|---------|---------|
| `reset()` | None | `void` | Clear all state (start fresh) |
| `getProgress()` | None | `0-100` | Get completion percentage |

**Example**:
```typescript
// Start over
reset();
navigate('/onboarding');

// Show progress
const progress = getProgress();
<ProgressBar value={progress} />
```

---

## State Objects Reference

### `onboarding: OnboardingState`
```typescript
{
  currentStep: OnboardingStep;        // Current route
  completedSteps: OnboardingStep[];   // Array of completed steps
  userProfile: Partial<UserProfile>;  // User data (nested object)
  assessmentResult: Partial<AssessmentResult>;
  selectedRefinements: TitleRefinement[];
}
```

### `recommendations: Recommendation[]`
```typescript
[
  {
    id: string;
    movie: Movie;
    matchScore: number;  // 0-100
    explanations: RecommendationExplanation[];
    rank: number;
  },
  // ... more recommendations
]
```

### `loading: boolean`
```typescript
true   // During async operations
false  // Ready for display
```

### `error: string | null`
```typescript
null           // No error
"API failed"   // Error message
```

---

## OnboardingStep Enum

```typescript
enum OnboardingStep {
  WELCOME = 'welcome',
  ONBOARDING = 'onboarding',
  PSYCHOMETRIC = 'psychometric',
  REFINE = 'refine',
  REVIEW = 'review',
  RESULTS = 'results',
}
```

---

## Type Interfaces Summary

### UserPreferences
```typescript
{
  country?: string;
  ottServices: string[];           // ['Netflix', 'Prime Video']
  languages: string[];             // ['English', 'Spanish']
  genres: string[];                // ['Drama', 'Sci-Fi']
  contentTypes: string[];          // ['Movies', 'TV Shows']
  psychometricAnswers?: Record<string, string | number>;
  genreAffinities: GenreAffinity[];
  genreWeights: Record<string, number>;
  streamsPreference: string[];
  contentRating: ContentRating[];
  languagePreferences: string[];
}
```

### TitleRefinement
```typescript
{
  id: string;                 // Movie ID
  title: string;              // Display title
  liked: boolean;             // true | false
  reason?: string;            // Optional note
  timestamp: string;          // ISO datetime
}
```

### Recommendation
```typescript
{
  id: string;
  movie: Movie;
  matchScore: number;         // 0-100
  explanations: [{
    type: string;            // 'genre-match', 'mood-match', etc.
    text: string;
    confidence: number;       // 0.0-1.0
  }];
  rank: number;
}
```

---

## localStorage Persistence Details

**Key**: `cinema-match-store`

**What persists**:
```json
{
  "onboarding": {
    "currentStep": "psychometric",
    "completedSteps": ["onboarding"],
    "userProfile": {
      "preferences": {
        "ottServices": ["Netflix"],
        "genres": ["Drama"]
      }
    },
    "assessmentResult": { ... },
    "selectedRefinements": [ ... ]
  }
}
```

**What doesn't persist**:
- `recommendations` (fetched fresh)
- `loading` (UI state)
- `error` (UI state)

---

## Common Patterns

### Pattern 1: Form Submission → Store → Navigate
```typescript
const handleSubmit = () => {
  updatePreferences(formData);
  completeStep(OnboardingStep.ONBOARDING);
  goToStep(OnboardingStep.PSYCHOMETRIC);
  navigate('/psychometric');
};
```

### Pattern 2: Get Data Before API Call
```typescript
const handleGenerateRecs = async () => {
  const prefs = getPreferences();
  const assessment = getAssessmentResult();
  const refinements = getRefinements();
  
  const response = await fetch('/api/recommendations', {
    method: 'POST',
    body: JSON.stringify({ prefs, assessment, refinements }),
  });
  
  const data = await response.json();
  setRecommendations(data);
};
```

### Pattern 3: Check Before Proceeding
```typescript
const proceedIfValid = () => {
  const prefs = getPreferences();
  if (!prefs.ottServices?.length) {
    setError('Select at least one streaming service');
    return false;
  }
  return true;
};
```

### Pattern 4: Display with Loading State
```typescript
return (
  <div>
    {loading && <Spinner />}
    {error && <Error message={error} />}
    {recommendations.map(rec => (
      <RecommendationCard key={rec.id} {...rec} />
    ))}
  </div>
);
```

---

## Devtools Integration

```typescript
import { devtools } from 'zustand/middleware';

export const useRecommendationStore = create<RecommendationStore>()(
  devtools(
    persist(
      (set, get) => ({ /* store logic */ }),
      { name: 'cinema-match-store' }
    ),
    { name: 'RecommendationStore' }
  )
);
```

Then use Redux DevTools browser extension to inspect and debug store.

---

## Debugging Commands

```javascript
// In browser console

// Get entire store state
useRecommendationStore.getState()

// Get just preferences
useRecommendationStore().getPreferences()

// Get assessment
useRecommendationStore().getAssessmentResult()

// Get progress
useRecommendationStore().getProgress()

// Clear localStorage (start fresh)
localStorage.removeItem('cinema-match-store')

// View localStorage content
JSON.parse(localStorage.getItem('cinema-match-store') || '{}')
```

---

## Quick Lookup Reference

```typescript
// Update preferences
store.updatePreferences({ genres: ['Drama'] })

// Move to next step
store.goToStep(OnboardingStep.PSYCHOMETRIC)
store.completeStep(OnboardingStep.ONBOARDING)

// Add title feedback
store.addRefinement({ id: 'tt001', title: '...', liked: true })

// Store recommendations
store.setRecommendations(apiResponse)

// Handle errors
store.setError('Something went wrong')
store.setLoading(true/false)

// Start over
store.reset()
```

---

**Version**: 1.0  
**Last Updated**: March 2026  
**Status**: Complete & Production Ready
