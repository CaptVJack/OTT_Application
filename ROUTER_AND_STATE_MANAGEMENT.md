# React Router & Zustand Setup - Complete Guide

## Overview

This guide documents the complete routing and global state management for the CinemaMatch movie recommendation app using React Router and Zustand.

### Tech Stack
- **Routing**: React Router v6
- **State Management**: Zustand with localStorage persistence
- **Type Safety**: TypeScript interfaces
- **Storage**: localStorage for onboarding progress

---

## 1. Route Structure

### Routes Map

```
/                    → Redirects to /onboarding
├── /onboarding     → User preferences (OTT services, genres, languages)
├── /psychometric   → Personality & mood assessment
├── /refine         → Refine recommendations with title feedback
├── /review         → Review selections before generating
└── /recommendations → Display final personalized recommendations
```

### Route Details

| Route | Component | Purpose | Store Updates |
|-------|-----------|---------|----------------|
| `/onboarding` | `OnboardingScreen1` | Collect preferences | `updatePreferences()` |
| `/psychometric` | `OnboardingScreen2` | Mood/personality assessment | `setAssessmentResult()` |
| `/refine` | `PreferencesPage` | Like/dislike specific titles | `addRefinement()` |
| `/review` | `ReviewPage` | Final confirmation | Mark step complete |
| `/recommendations` | `ResultsPage` | Display recommendations | `setRecommendations()` |

### File: `frontend/src/router.tsx`

```typescript
import { createBrowserRouter, Navigate } from 'react-router-dom';
import App from './App';
import OnboardingScreen1 from '@/pages/OnboardingScreen1';
import OnboardingScreen2 from '@/pages/OnboardingScreen2';

export const router = createBrowserRouter([
  {
    path: '/',
    element: <App />,  // Layout wrapper
    children: [
      {
        index: true,
        element: <Navigate to="/onboarding" replace />,
      },
      {
        path: 'onboarding',
        element: <OnboardingScreen1 />,
      },
      {
        path: 'psychometric',
        element: <OnboardingScreen2 />,
      },
      // ... more routes
    ],
  },
]);
```

---

## 2. Zustand Store Setup

### Store Features

✅ **Global State Management** - Centralized state for entire app  
✅ **localStorage Persistence** - Onboarding progress survives page refresh  
✅ **Type-Safe** - Full TypeScript support  
✅ **Developer Tools** - Devtools middleware available  

### Store Architecture

```
RecommendationStore
├── State
│   ├── onboarding: OnboardingState
│   ├── recommendations: Recommendation[]
│   ├── loading: boolean
│   └── error: string | null
│
├── Onboarding Navigation
│   ├── goToStep(step)
│   └── completeStep(step)
│
├── User Profile & Preferences
│   ├── updateUserProfile(profile)
│   ├── updatePreferences(preferences)
│   └── getPreferences()
│
├── Assessment
│   ├── setAssessmentResult(result)
│   └── getAssessmentResult()
│
├── Title Refinements
│   ├── addRefinement(refinement)
│   ├── removeRefinement(id)
│   ├── getRefinements()
│   ├── clearRefinements()
│   └── hasRefinement(titleId)
│
├── Recommendations
│   ├── setRecommendations(recs)
│   ├── getRecommendations()
│   └── clearRecommendations()
│
├── UI State
│   ├── setLoading(loading)
│   └── setError(error)
│
└── Utility
    ├── reset()
    └── getProgress() → 0-100%
```

### File: `frontend/src/store/recommendationStore.ts`

```typescript
import { create } from 'zustand';
import { persist } from 'zustand/middleware';

export const useRecommendationStore = create<RecommendationStore>()(
  persist(
    (set, get) => ({
      // State
      onboarding: initialOnboardingState,
      recommendations: [],
      loading: false,
      error: null,

      // Actions
      goToStep: (step) => set({ /* ... */ }),
      updatePreferences: (prefs) => set({ /* ... */ }),
      // ... more actions
    }),
    {
      name: 'cinema-match-store',  // localStorage key
      partialize: (state) => ({
        onboarding: state.onboarding,  // Only persist onboarding
      }),
    }
  )
);
```

---

## 3. TypeScript Types

### Key Types

```typescript
// Onboarding Steps
enum OnboardingStep {
  WELCOME = 'welcome',
  ONBOARDING = 'onboarding',
  PSYCHOMETRIC = 'psychometric',
  REFINE = 'refine',
  REVIEW = 'review',
  RESULTS = 'results',
}

// Complete journey state
interface OnboardingState {
  currentStep: OnboardingStep;
  completedSteps: OnboardingStep[];
  userProfile: Partial<UserProfile>;
  assessmentResult: Partial<AssessmentResult>;
  selectedRefinements: TitleRefinement[];
}

// User preferences from screen 1
interface UserPreferences {
  ottServices: string[];      // Netflix, Prime, etc.
  languages: string[];        // English, Spanish, etc.
  genres: string[];           // Drama, Action, etc.
  contentTypes: string[];     // Movies, TV Shows, etc.
  genreAffinities: GenreAffinity[];
  genreWeights: Record<string, number>;
}

// Assessment from screen 2
interface AssessmentResult {
  userId: string;
  responses: PsychometricResponse[];
  discoveredGenreAffinities: GenreAffinity[];
  personalityTraits: string[];  // 'introvert', 'contemplative', etc.
  recommendedMoodTags?: string[];
}

// Recommendation with explanation
interface Recommendation {
  id: string;
  movie: Movie;
  matchScore: number;  // 0-100
  explanations: RecommendationExplanation[];
  rank: number;
}
```

### File: `frontend/src/types/index.ts`

Complete type definitions for:
- User profiles and preferences
- Movies and streaming services
- Recommendations and explanations
- Assessment questions and responses
- Form validation
- API request/response formats

---

## 4. Usage Examples in Components

### Example 1: Onboarding Screen

**File**: `frontend/src/components/examples/OnboardingExample.tsx`

```typescript
// Component collects user preferences
const OnboardingExample: React.FC = () => {
  const navigate = useNavigate();
  
  // Access store
  const {
    onboarding,
    updatePreferences,
    completeStep,
    goToStep,
  } = useRecommendationStore();

  // Handler updates store and navigates
  const handleSubmit = () => {
    // Update store (auto-persists to localStorage)
    updatePreferences({
      ottServices: ['Netflix', 'Prime Video'],
      genres: ['Drama', 'Sci-Fi'],
      languages: ['English'],
    });

    // Mark step completed
    completeStep(OnboardingStep.ONBOARDING);

    // Navigate to next route
    navigate('/psychometric');
  };

  return (
    <form onSubmit={handleSubmit}>
      {/* Checkboxes for OTT services, genres, languages */}
      <button type="submit">Next: Assessment</button>
    </form>
  );
};
```

**Key Points**:
- Hook gives access to store state and actions
- `updatePreferences()` call saves to localStorage automatically
- `completeStep()` tracks progress
- `navigate()` moves to next route

### Example 2: Psychometric Assessment

**File**: `frontend/src/components/examples/PsychometricExample.tsx`

```typescript
const PsychometricExample: React.FC = () => {
  const { setAssessmentResult, completeStep, goToStep } = useRecommendationStore();

  // Collect responses to mood/energy/time questions
  const handleSubmit = () => {
    // Compute personality traits from responses
    const result: AssessmentResult = {
      userId: 'current-user',
      responses: [/* question responses */],
      discoveredGenreAffinities: [
        { genre: 'Drama', score: 85 },
        { genre: 'Comedy', score: 70 },
      ],
      personalityTraits: ['contemplative', 'focused'],
      recommendedMoodTags: ['relaxing', 'cathartic'],
    };

    // Store result
    setAssessmentResult(result);
    completeStep(OnboardingStep.PSYCHOMETRIC);
    navigate('/refine');
  };

  return (
    <form>
      {/* Slider and multiple-choice questions */}
      <button onClick={handleSubmit}>Continue</button>
    </form>
  );
};
```

**Key Points**:
- Slider questions: energy level (1-10)
- Multiple choice: time available, social context
- Compute personality traits from responses
- Store result in `AssessmentResult` format

### Example 3: Recommendations Display

**File**: `frontend/src/components/examples/RecommendationsExample.tsx`

```typescript
const RecommendationsExample: React.FC = () => {
  const {
    recommendations,
    loading,
    error,
    reset,
  } = useRecommendationStore();

  if (loading) return <LoadingSpinner />;
  if (error) return <ErrorMessage error={error} />;
  if (recommendations.length === 0) return <EmptyState />;

  return (
    <div>
      <h1>Your Top Recommendations</h1>
      <div className="grid">
        {recommendations.map((rec) => (
          <RecommendationCard
            key={rec.id}
            recommendation={rec}
            matchScore={rec.matchScore}
          />
        ))}
      </div>
      <button onClick={reset}>Start Over</button>
    </div>
  );
};
```

**Key Points**:
- Read recommendations from store
- Display match scores and explanations
- Show streaming services with links
- Reset store to start new search

---

## 5. localStorage Persistence

### How It Works

```typescript
export const useRecommendationStore = create<RecommendationStore>()(
  persist(
    (set, get) => ({ /* store logic */ }),
    {
      name: 'cinema-match-store',  // Key prefix: 'cinema-match-store'
      partialize: (state) => ({
        onboarding: state.onboarding,  // Only persist onboarding
      }),
    }
  )
);
```

### What Gets Saved

✅ `onboarding.userProfile` - User preferences from screen 1  
✅ `onboarding.assessmentResult` - Assessment from screen 2  
✅ `onboarding.selectedRefinements` - Title feedback  
✅ `onboarding.completedSteps` - Progress tracking  

❌ `recommendations` - NOT persisted (fetched fresh each session)  
❌ `loading` / `error` - NOT persisted (UI state)  

### localStorage Data Example

```json
{
  "cinema-match-store": {
    "onboarding": {
      "currentStep": "psychometric",
      "completedSteps": ["onboarding"],
      "userProfile": {
        "preferences": {
          "ottServices": ["Netflix", "Prime Video"],
          "genres": ["Drama", "Sci-Fi"],
          "languages": ["English"]
        }
      },
      "assessmentResult": {
        "responses": [...],
        "discoveredGenreAffinities": [...]
      },
      "selectedRefinements": [...]
    }
  }
}
```

### User Refresh Experience

1. User completes onboarding screen → stored in localStorage
2. User refreshes browser
3. Page reload → localStorage restored
4. User continues from where they left off ✓

---

## 6. Integration Patterns

### Pattern 1: Navigate with Data

```typescript
// Update store, complete step, navigate
const handleNext = () => {
  updatePreferences(formData);           // Update
  completeStep(OnboardingStep.ONBOARDING); // Mark done
  goToStep(OnboardingStep.PSYCHOMETRIC);   // Update UI
  navigate('/psychometric');             // Navigate
};
```

### Pattern 2: Get Data Before Submit

```typescript
// Read from store before making API call
const handleFinalSubmit = async () => {
  const prefs = getPreferences();
  const assessment = getAssessmentResult();
  const refinements = getRefinements();

  const response = await fetch('/api/recommendations', {
    method: 'POST',
    body: JSON.stringify({ prefs, assessment, refinements }),
  });

  const recommendations = await response.json();
  setRecommendations(recommendations);
};
```

### Pattern 3: Conditional Navigation

```typescript
// Check progress before allowing next step
const canProceed = () => {
  const prefs = getPreferences();
  return prefs.ottServices?.length > 0;
};

if (!canProceed()) {
  alert('Please select at least one streaming service');
  return;
}
navigate('/psychometric');
```

### Pattern 4: Progress Tracking

```typescript
// Show progress bar
const progress = getProgress();  // 0-100%

return (
  <div>
    <ProgressBar value={progress} />
    <span>{Math.round(progress)}% Complete</span>
  </div>
);
```

---

## 7. Best Practices

### ✅ DO

```typescript
// ✅ Use store for shared state
const { onboarding, updatePreferences } = useRecommendationStore();

// ✅ Use local state for form data until ready to persist
const [formData, setFormData] = useState({ /* ... */ });

// ✅ Call actions to update store (triggers persistence)
updatePreferences(formData);

// ✅ Use getters to read state in event handlers
const prefs = getPreferences();

// ✅ Navigate after updating store
updatePreferences(data);
navigate('/next-route');
```

### ❌ DON'T

```typescript
// ❌ Don't mutate state directly
state.onboarding.preferences.genres.push('Drama');

// ❌ Don't store UI state in store
setRecommendations([]);  // Use local component state

// ❌ Don't make API calls in store actions
updatePreferences async () => { await fetch(...) }

// ❌ Don't persist everything (redux anti-pattern)
// Only persist onboarding progress, not all state
```

---

## 8. Debugging

### Check localStorage

```javascript
// In browser DevTools console
localStorage.getItem('cinema-match-store')

// Clear everything (start fresh)
localStorage.removeItem('cinema-match-store')
```

### Log Store State

```typescript
const store = useRecommendationStore();
console.log('Full state:', store);
console.log('Preferences:', store.getPreferences());
console.log('Assessment:', store.getAssessmentResult());
console.log('Progress:', store.getProgress());
```

### Enable Zustand DevTools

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

Then use Redux DevTools browser extension to inspect state changes.

---

## 9. File Reference

| File | Purpose | Type |
|------|---------|------|
| `frontend/src/router.tsx` | Route definitions | Config |
| `frontend/src/store/recommendationStore.ts` | Zustand store | State Mgmt |
| `frontend/src/types/index.ts` | TypeScript types | Types |
| `frontend/src/components/examples/OnboardingExample.tsx` | Example component | Component |
| `frontend/src/components/examples/PsychometricExample.tsx` | Example component | Component |
| `frontend/src/components/examples/RecommendationsExample.tsx` | Example component | Component |

---

## 10. Summary

### Setup Complete ✓

| Component | Status | Location |
|-----------|--------|----------|
| Routes | ✅ Implemented | `router.tsx` |
| Store | ✅ Implemented | `recommendationStore.ts` |
| Types | ✅ Implemented | `types/index.ts` |
| localStorage | ✅ Configured | `store: persist()` |
| Examples | ✅ Provided | `components/examples/` |

### Next Steps

1. **Implement page components** using the examples
2. **Connect API endpoints** in submit handlers
3. **Add error handling** for API failures
4. **Test persistence** by refreshing during onboarding
5. **Enable Zustand DevTools** for debugging

---

**Version**: 1.0  
**Updated**: March 2026
