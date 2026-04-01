# React Router & Zustand Architecture - Visual Guide

## 1. Application Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                      React Application                       │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────┐                                            │
│  │   App.tsx    │  (Root Layout Component)                   │
│  └──────┬───────┘                                            │
│         │                                                     │
│  ┌──────▼────────────────────────────────────────────\────┐  │
│  │            React Router v6                         │    │  │
│  │  ┌─────────────────────────────────────────────┐   │    │  │
│  │  │  Route: /                                    │   │    │  │
│  │  │  └─ Element: <App>                          │   │    │  │
│  │  │     └─ Children:                            │   │    │  │
│  │  │        ├─ /onboarding     → Screen 1       │   │    │  │
│  │  │        ├─ /psychometric   → Screen 2       │   │    │  │
│  │  │        ├─ /refine         → Screen 3       │   │    │  │
│  │  │        ├─ /review         → Screen 4       │   │    │  │
│  │  │        └─ /recommendations → Screen 5      │   │    │  │
│  │  └─────────────────────────────────────────────┘   │    │  │
│  └──────────────────────────────────────────────────────┘   │  │
│         │                                                     │
│         │ useNavigate(), useLocation()                       │
│         │                                                     │
│  ┌──────▼────────────────────────────────────────────────┐  │
│  │          Zustand Global Store                         │  │
│  │  (useRecommendationStore hook)                        │  │
│  │                                                        │  │
│  │  State: {                                             │  │
│  │    onboarding: OnboardingState                        │  │
│  │    recommendations: Recommendation[]                  │  │
│  │    loading: boolean                                   │  │
│  │    error: string | null                              │  │
│  │  }                                                     │  │
│  │                                                        │  │
│  │  Methods: 30+ (navigation, preferences, assessment.. │  │
│  │                                                        │  │
│  │  Middleware: persist() with localStorage              │  │
│  └──────────────────────────────────────────────────────┘  │
│         │                                                     │
│         │ Auto-save to localStorage                         │
│         │ (only 'onboarding' section)                       │
│         │                                                     │
│  ┌──────▼────────────────────────────────────────────────┐  │
│  │        Browser localStorage                          │  │
│  │  Key: 'cinema-match-store'                            │  │
│  │  Value: {                                             │  │
│  │    onboarding: {                                      │  │
│  │      currentStep, completedSteps, userProfile, ...   │  │
│  │    }                                                   │  │
│  │  }                                                     │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

---

## 2. Data Flow: User Journey Path

```
User Opens App
│
├─ Check localStorage for 'cinema-match-store'
│  └─ If found: Rehydrate store with saved onboarding data
│  └─ If not: Initialize with empty state
│
▼
[/onboarding] Screen 1: Select Preferences
│  ├─ User selects:
│  │  ├─ OTT Services (Netflix, Prime, etc.)
│  │  ├─ Genres (Drama, Sci-Fi, etc.)
│  │  └─ Languages (English, Spanish, etc.)
│  │
│  ├─ On Submit:
│  │  ├─ Call: store.updatePreferences(formData)
│  │  │   └─ Auto-saves to localStorage
│  │  ├─ Call: store.completeStep(ONBOARDING)
│  │  │   └─ Marks step [✓] completed
│  │  └─ Navigate to: /psychometric
│  │
│  └─ localStorage now contains onboarding → preferences

▼
[/psychometric] Screen 2: Assessment
│  ├─ User answers psychometric questions:
│  │  ├─ Energy level (slider 1-10)
│  │  ├─ Mood (slider 1-10)
│  │  ├─ Time available (choice)
│  │  ├─ Social context (radio)
│  │  └─ Attention span (slider 1-10)
│  │
│  ├─ On Submit:
│  │  ├─ Compute: personality traits, genre affinities, mood tags
│  │  ├─ Call: store.setAssessmentResult(result)
│  │  │   └─ Auto-saves assessment to localStorage
│  │  ├─ Call: store.completeStep(PSYCHOMETRIC)
│  │  └─ Navigate to: /refine
│  │
│  └─ localStorage now contains: preferences + assessment

▼
[/refine] Screen 3: Title Feedback (Optional)
│  ├─ User can:
│  │  ├─ Like/dislike sample titles
│  │  │   └─ store.addRefinement() for each
│  │  │      └─ Auto-saves refinements to localStorage
│  │  └─ Skip this step
│  │
│  ├─ On Continue:
│  │  ├─ Call: store.completeStep(REFINE)
│  │  └─ Navigate to: /review
│  │
│  └─ localStorage contains: preferences + assessment + refinements

▼
[/review] Screen 4: Review
│  ├─ Display summary:
│  │  ├─ Selected preferences
│  │  ├─ Assessment results
│  │  ├─ Selected refinements
│  │  └─ Generated recommendations count
│  │
│  ├─ User can:
│  │  ├─ Review (read-only)
│  │  └─ Proceed or Back to edit
│  │
│  ├─ On Generate Recommendations:
│  │  ├─ Call: store.setLoading(true)
│  │  ├─ Fetch API: POST /api/recommendations
│  │  │  ├─ Body includes:
│  │  │  │  ├─ getPreferences()
│  │  │  │  ├─ getAssessmentResult()
│  │  │  │  └─ getRefinements()
│  │  │  │
│  │  │  └─ Response: Recommendation[]
│  │  │
│  │  ├─ Call: store.setRecommendations(data)
│  │  │  └─ Stored but NOT persisted to localStorage
│  │  │     (Recommendations are fetched fresh, not restored)
│  │  │
│  │  ├─ Call: store.completeStep(REVIEW)
│  │  ├─ Call: store.setLoading(false)
│  │  └─ Navigate to: /recommendations
│  │
│  ├─ If API Error:
│  │  ├─ Call: store.setError(errorMessage)
│  │  └─ Display error UI
│  │
│  └─ localStorage unchanged (API call doesn't modify store)

▼
[/recommendations] Screen 5: Results
│  ├─ Display recommendations:
│  │  ├─ Grid of ranked movies
│  │  ├─ Per movie:
│  │  │  ├─ Poster + Rank badge
│  │  │  ├─ Title, Year
│  │  │  ├─ Match Score %
│  │  │  ├─ Metadata (genres, rating, runtime)
│  │  │  ├─ Why recommended (top 2 explanations)
│  │  │  └─ Streaming service buttons
│  │  │
│  │  └─ Action buttons:
│  │     ├─ Refine (go back to /refine)
│  │     └─ Start Over (store.reset(), go to /onboarding)
│  │
│  └─ getRecommendations() retrieves from store
│     (But NOT from localStorage - must be in memory)

▼
Page Refresh at ANY Point
│  ├─ Browser reloads
│  ├─ React re-mounts
│  ├─ Zustand rehydrates from localStorage:
│  │  ├─ Preferences ✓ restored
│  │  ├─ Assessment ✓ restored
│  │  ├─ Refinements ✓ restored
│  │  └─ Recommendations ✗ lost (must refetch)
│  │
│  └─ User sees completed sections preserved
│     (Can continue journey without re-entering data)

```

---

## 3. Zustand Store State Structure

```typescript
RecommendationStore {
  
  // ═══════════════════════════════════════════
  // ONBOARDING STATE (Persisted to localStorage)
  // ═══════════════════════════════════════════
  onboarding: {
    
    currentStep: OnboardingStep
    // Current UI step (which screen is shown)
    // Values: WELCOME, ONBOARDING, PSYCHOMETRIC, REFINE, REVIEW, RESULTS
    
    completedSteps: OnboardingStep[]
    // Array of finished steps (for progress tracking)
    // Example: [WELCOME, ONBOARDING]
    
    userProfile: {
      userId?: string
      email?: string
      preferences: {
        ottServices: ['Netflix', 'Prime Video']
        genres: ['Drama', 'Sci-Fi']
        languages: ['English']
        contentTypes: ['Movies']
        contentRating: ['PG', 'PG-13', 'R']
        // ... more fields
      }
    }
    
    assessmentResult: {
      userId: string
      responses: [
        { questionId: 'energy', value: 7, timestamp: '...' }
        { questionId: 'mood', value: 8, timestamp: '...' }
        // ... more responses
      ]
      discoveredGenreAffinities: [
        { genre: 'Drama', score: 85 }
        { genre: 'Comedy', score: 70 }
      ]
      personalityTraits: ['contemplative', 'focused']
      recommendedMoodTags: ['cathartic', 'moving']
    }
    
    selectedRefinements: [
      {
        id: 'tt0111161'
        title: 'The Shawshank Redemption'
        liked: true
        reason: 'Great acting'
        timestamp: '2026-03-24T...'
      },
      // ... more refinements
    ]
  }
  
  // ═══════════════════════════════════════════
  // RECOMMENDATIONS (NOT Persisted)
  // ═══════════════════════════════════════════
  recommendations: [
    {
      id: 'rec-1'
      movie: {
        id: 'tt006'
        title: 'Inception'
        year: 2010
        genres: ['Sci-Fi', 'Thriller']
        rating: 8.8
        runtime: 148
        language: 'English'
        availableOn: [
          { service: 'Netflix', url: '...' }
          { service: 'Prime Video', url: '...' }
        ]
        posterUrl: '...'
        moodTags: ['mind-bending', 'thrilling']
      }
      matchScore: 92
      explanations: [
        {
          type: 'genre-match'
          text: 'Matches your Sci-Fi preference'
          confidence: 0.95
        }
        {
          type: 'mood-match'
          text: 'Matches your contemplative mood'
          confidence: 0.87
        }
      ]
      rank: 1
    },
    // ... more recommendations
  ]
  
  // ═══════════════════════════════════════════
  // UI STATE (NOT Persisted)
  // ═══════════════════════════════════════════
  loading: boolean
  // true: Fetching recommendations from API
  // false: Ready to display
  
  error: string | null
  // null: No error
  // "API failed": Display error message to user
}
```

---

## 4. Router Structure Hierarchy

```
<BrowserRouter> (from RouterProvider)
│
└─ <Route path="/" element={<App/>}>
   │
   ├─ Outlet renders child routes
   │
   ├─ <Route index element={<Navigate to="/onboarding">}/>
   │  └─ Redirects / to /onboarding
   │
   ├─ <Route path="onboarding" element={<OnboardingScreen1/>}/>
   │  └─ /onboarding → Preferences collection
   │
   ├─ <Route path="psychometric" element={<OnboardingScreen2/>}/>
   │  └─ /psychometric → Assessment questions
   │
   ├─ <Route path="refine" element={<PreferencesPage/>}/>
   │  └─ /refine → Title feedback
   │
   ├─ <Route path="review" element={<ReviewPage/>}/>
   │  └─ /review → Summary & proceed to API
   │
   └─ <Route path="recommendations" element={<ResultsPage/>}/>
      └─ /recommendations → Display results
```

---

## 5. Component to Store Communication Flow

```
Component (e.g., OnboardingForm)
│
├─ Import: import { useRecommendationStore } from '@/store/...'
│
├─ Hook: const store = useRecommendationStore()
│ └─ Provides: All state + all 30+ methods
│
├─ Read State:
│ ├─ const prefs = store.getPreferences()
│ │  └─ Access: prefs.genres, prefs.ottServices
│ │
│ └─ const progress = store.getProgress()
│    └─ Display: progress bar 0-100%
│
├─ On User Action (e.g., form submit):
│ │
│ ├─ Validate form
│ │
│ ├─ Call: store.updatePreferences(formData)
│ │  ├─ Zustand: set(state => ({ ... }))
│ │  └─ Middleware: Auto-save to localStorage
│ │
│ ├─ Call: store.completeStep(OnboardingStep.ONBOARDING)
│ │  ├─ Zustand: set(state => ({ ... }))
│ │  └─ Adds step to completedSteps array
│ │
│ ├─ Call: store.goToStep(OnboardingStep.PSYCHOMETRIC)
│ │  ├─ Zustand: set(state => ({ ... }))
│ │  └─ updates currentStep (optional, for UI)
│ │
│ └─ Navigate: navigate('/psychometric')
│    └─ React Router: Change URL to /psychometric
│       └─ Mount <OnboardingScreen2/> component
│
└─ Re-render: Component re-renders when store updates
   └─ Because: Zustand uses React hooks (state becomes component dep)
```

---

## 6. localStorage Persistence Flow

```
Initial App Load
│
├─ Zustand: create(...) with persist() middleware
│
├─ persist middleware checks localStorage
│ ├─ if localStorage['cinema-match-store'] exists:
│ │  ├─ Parse JSON: data = JSON.parse(...)
│ │  ├─ Extract onboarding: const { onboarding } = data
│ │  └─ Rehydrate store state with onboarding data
│ │     └─ User sees: "You were on step psychometric"
│ │
│ └─ else:
│    └─ Initialize with empty state
│       └─ User sees: "Fresh start at /onboarding"
│
└─ App renders with restored state


During User Interaction (e.g., updatePreferences)
│
├─ Component calls: store.updatePreferences({...})
│
├─ Zustand: Updates internal state
│
├─ persist middleware automatically:
│ ├─ Extract partialize(onboarding): Only onboarding section
│ ├─ Convert to JSON: JSON.stringify(...)
│ ├─ Save to localStorage:
│ │  ├─ Key: 'cinema-match-store'
│ │  └─ Value: { onboarding: {...} }
│ │
│ └─ Update happens in background (no awaits needed)
│
└─ Component re-renders with new state
   └─ User sees: Form updated


Page Refresh / Tab Close → Tab Reopen
│
├─ Browser closes page
│ └─ localStorage data persists (browser feature)
│
├─ User reopens tab or app
│
├─ Zustand rehydrates (same as Initial Load)
│ ├─ localStorage['cinema-match-store'] found
│ ├─ Extract and restore onboarding state
│ └─ User sees: Exact same state as before refresh
│
└─ Component renders with onboarding state
   └─ Example: preferences already selected, can skip to next step


What about recommendations?
│
├─ recommendations[] is NOT in partialize
│ ├─ Not saved to localStorage
│ └─ Each page refresh: recommendations reset []
│
├─ User must refetch from API on next generation
│ └─ Makes sense: API might return different recommendations
│
└─ Design choice: Keep API responses fresh, not stale


What about loading, error?
│
├─ loading: boolean is NOT in partialize
│ ├─ Not saved
│ └─ Each page refresh: resets to false
│
├─ error: string | null is NOT in partialize
│ ├─ Not saved
│ └─ Each page refresh: resets to null
│
└─ Most UI doesn't persist (intentional)
   └─ Leads to cleaner UX
```

---

## 7. API Integration Flow

```
User clicks "Generate Recommendations"
│
├─ Component: store.setLoading(true)
│  └─ Shows spinner
│
├─ Component: Get data from store
│ ├─ const prefs = store.getPreferences()
│ ├─ const assessment = store.getAssessmentResult()
│ └─ const refinements = store.getRefinements()
│
├─ Component: Fetch from API
│ ├─ POST /api/recommendations
│ ├─ Body: {
│ │   preferences: prefs,
│ │   assessment: assessment,
│ │   refinements: refinements
│ │ }
│ │
│ └─ Response: Recommendation[]
│    └─ Example: [
│        {
│          id: 'rec-1',
│          movie: { title: 'Inception', ... },
│          matchScore: 92,
│          explanations: [...]
│        },
│        ...
│      ]
│
├─ Component: Store recommendations
│ ├─ store.setRecommendations(apiResponse)
│ │  └─ Zustand: set(state => ({ recommendations: [...] }))
│ │     └─ NOT persisted (not in partialize)
│ │
│ ├─ store.completeStep(REVIEW)
│ │  └─ Adds REVIEW to completedSteps
│ │     └─ IS persisted
│ │
│ ├─ store.setLoading(false)
│ │  └─ Hide spinner
│ │
│ └─ store.setError(null)
│    └─ Clear any previous errors
│
├─ Component: Handle errors
│ ├─ if (error from fetch):
│ │  ├─ store.setError('Failed to fetch recommendations')
│ │  ├─ store.setLoading(false)
│ │  └─ Show error UI
│ │
│ └─ Don't call setRecommendations (no data to store)
│
└─ Component: Navigate
   ├─ store.goToStep(OnboardingStep.RESULTS)
   └─ navigate('/recommendations')
      └─ Renders <ResultsPage/>
         └─ Calls: store.getRecommendations()
            └─ Maps through and displays results
```

---

## 8. Progressive Completion Flow

```
User Journey with Step Tracking

Step 0: Initial
┌──────────────────────────┐
│ currentStep: WELCOME     │
│ completedSteps: []       │
│ Progress: 0%             │
└──────────────────────────┘

Step 1: Completed Onboarding
┌──────────────────────────┐
│ currentStep: PSYCHOMETRIC│ ← goToStep()
│ completedSteps:          │
│   [ONBOARDING]           │ ← completeStep()
│ Progress: 17%            │
└──────────────────────────┘

Step 2: Completed Assessment
┌──────────────────────────┐
│ currentStep: REFINE      │ ← goToStep()
│ completedSteps:          │
│   [ONBOARDING,           │
│    PSYCHOMETRIC]         │ ← completeStep()
│ Progress: 33%            │
└──────────────────────────┘

Step 3: Optional Refinements
┌──────────────────────────┐
│ currentStep: REVIEW      │ ← goToStep()
│ completedSteps:          │
│   [ONBOARDING,           │
│    PSYCHOMETRIC,         │
│    REFINE]               │ ← completeStep()
│ Progress: 50%            │
└──────────────────────────┘

Step 4: API Call & Results
┌──────────────────────────┐
│ currentStep: RESULTS     │ ← goToStep()
│ completedSteps:          │
│   [ONBOARDING,           │
│    PSYCHOMETRIC,         │
│    REFINE,               │
│    REVIEW]               │ ← completeStep()
│ Progress: 83%            │
│                          │
│ recommendations: [...]   │ ← setRecommendations()
│ loading: false           │ ← setLoading(false)
│ error: null              │ ← setError(null)
└──────────────────────────┘

Step 5: Complete
┌──────────────────────────┐
│ Progress: 100%           │
│ All completedSteps set   │
│ Recommendations displayed│
└──────────────────────────┘

User clicks "Start Over"
│
└─ reset() clears everything
   └─ Back to Step 0
```

---

## 9. Key Decision Points

| Decision | Rationale | Implementation |
|----------|-----------|-----------------|
| **Persist only onboarding** | API results should be fresh | `partialize: (state) => ({ onboarding: state.onboarding })` |
| **localStorage key: 'cinema-match-store'** | Unique to app, prevents conflicts | Fixed string in persist config |
| **30+ methods instead of Redux** | Less boilerplate, easier to use | Zustand actions directly manipulate state |
| **No authentication/real user IDs** | MVP scope (noted in docs) | userId is optional in models |
| **Separated refinements from preferences** | Feedback is optional, preferences aren't | Two separate arrays in state |
| **matchScore 0-100** | Human-readable, percentage-based | Consistent number format |
| **getters return Partial<T>** | Preferences/assessment can be incomplete | Allows optional fields |
| **OnboardingStep enum for routes** | Type-safe step references | Single source of truth |

---

## 10. Example Complete User Journey Timeline

```
Time  │ Action                        │ Route          │ Store State               │ localStorage
──────┼──────────────────────────────┼────────────────┼──────────────────────────┼─────────────────
 0:00 │ User opens app               │ /              │ initial (empty)           │ empty
      │ Zustand rehydrates           │                │ (nothing to restore)      │ —
      │ App redirects                │ /onboarding    │ —                         │ —
      │                              │                │                          │
 0:15 │ User selects Netflix, Drama  │ /onboarding    │ preferences: {Otto...}    │ auto-saved
      │ User clicks "Continue"       │ /onboarding    │ completedSteps: [ON...]   │ updated
      │ Navigate to next step        │ /psychometric  │ currentStep: PSYCH...     │ —
      │                              │                │                          │
 1:20 │ User answers 5 questions     │ /psychometric  │ assessment: {responses..} │ auto-saved
      │ User clicks "Continue"       │ /psychometric  │ completedSteps: [ON, PS] │ updated
      │ Navigate to next step        │ /refine        │ currentStep: REFINE       │ —
      │                              │                │                          │
 2:10 │ User rates 3 movies          │ /refine        │ selectedRefinements: [...] │ auto-saved
      │ User clicks "Continue"       │ /refine        │ completedSteps: [ON, PS, RF] │ updated
      │ Navigate to next step        │ /review        │ currentStep: REVIEW       │ —
      │                              │                │                          │
 2:45 │ User reviews summary         │ /review        │ —                         │ —
      │ User clicks "Generate Recs"  │ /review        │ loading: true             │ —
      │ API fetches...               │ /review        │ loading: true             │ —
      │ API returns data             │ /review        │ recommendations: [...]    │ NOT saved
      │ Navigate to results          │ /recommendations │ completedSteps: [...REV] │ auto-saved
      │                              │                │ currentStep: RESULTS      │ updated
      │ Results displayed            │ /recommendations │ loading: false            │ —
      │                              │                │ error: null               │ —
      │                              │                │                          │
 3:15 │ User closes tab              │ —              │ —                         │ persists in browser
      │                              │                │                          │
 3:30 │ User reopens tab             │ /              │ rehydrate from localStorage │ reads
      │ App restores state           │ /recommendations │ All preferences restored  │ ✓
      │ User sees preserved journey  │ /recommendations │ (recommendations lost)    │ ✓ (except)
      │                              │                │                          │
 3:45 │ User clicks "Refine"         │ /refine        │ currentStep: REFINE       │ —
      │ Can edit and regenerate      │ /refine        │ —                         │ —
      │                              │                │                          │
 4:00 │ User clicks "Start Over"     │ /onboarding    │ reset() clears all        │ localStorage cleared
      │ Back to beginning            │ /onboarding    │ Fresh state               │ (by partialize)
```

---

**Version**: 1.0  
**Updated**: March 2026  
**Status**: Complete - Reference Architecture
