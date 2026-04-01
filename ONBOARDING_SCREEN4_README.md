# Onboarding Screen 4: Review & Confirm

**Location:** `frontend/src/pages/ReviewPage.tsx`

## Overview

Screen 4 is the final verification step before generating personalized recommendations. Users can review all collected data across 7 categories, edit any section, and trigger the recommendation generation API.

### Key Features

- 📋 **7-Section Summary**: Location, OTT, Languages, Genres, Content Type, Psychometric Assessment, and Content Feedback
- ✏️ **Edit Buttons**: Navigate back to source screens to modify answers
- 📊 **Data Summary**: Visual stats dashboard showing data profile
- ⚡ **Loading State**: Spinner and disabled state during API submission
- 🎯 **Progress Tracking**: Step 4 of 5 indicator with progress bar
- 🚨 **Error Handling**: Display and recovery for API failures
- 📱 **Responsive**: Mobile-first dark premium UI

## Component Structure

```
ReviewPage
├── Header Section
│   ├── Title & Description
│   ├── Step Counter (4 of 5)
│   └── Progress Bar (80%)
├── Info Banner
├── Error Message (conditional)
├── Summary Sections (7 cards)
│   ├── Location (SummarySection)
│   ├── Streaming Services (SummarySection)
│   ├── Languages (SummarySection)
│   ├── Genres (SummarySection)
│   ├── Content Type (SummarySection)
│   ├── Psychometric Answers (SummarySection + custom render)
│   └── Content Feedback (SummarySection + custom grid)
├── Profile Summary Card (stats)
└── Action Buttons
    ├── Back Button
    └── Generate Recommendations Button
```

## Data Flow

### Input Data Source
Data is read from Zustand store (`useRecommendationStore`):

```typescript
const { onboarding, completeStep, goToStep } = useRecommendationStore();
const prefs = onboarding.userProfile?.preferences;
```

**Data structure accessed:**
- `prefs.country` - String, user's location
- `prefs.ottServices` - String[], streaming subscriptions
- `prefs.languages` - String[], preferred languages
- `prefs.genres` - String[], favorite genres
- `prefs.contentTypes` - String[], content type preferences
- `prefs.psychometricAnswers` - Record<string, string>, assessment answers
- (Content feedback - currently placeholder, ready for integration)

### Processing Steps

1. **Format Psychometric Answers**
   ```typescript
   const getPsychometricSummary = () => {
     // Maps psychometricAnswers to human-readable format
     // Uses PSYCHOMETRIC_QUESTIONS to get question labels
     // Returns { count: number, details: string[] }
   }
   ```

2. **Format Content Feedback**
   ```typescript
   const getContentFeedbackSummary = () => {
     // Extracts likes, dislikes, skips from preferences
     // Returns { likes: number, dislikes: number, skips: number }
   }
   ```

3. **Handle Edits**
   - User clicks Edit on any section
   - Handler calls `goToStep()` to update current step
   - Navigation via `navigate()` to source screen
   - User modifies data
   - Returns to Review screen with updated data

4. **Submit Profile**
   - User clicks "Generate My Recommendations"
   - Construct `profileData` object with all preferences
   - POST to `/api/users/profile`
   - On success:
     - Mark REVIEW step as complete: `completeStep(OnboardingStep.REVIEW)`
     - Move to RESULTS step: `goToStep(OnboardingStep.RESULTS)`
     - Navigate to `/results`
   - On error:
     - Display error message
     - Allow retry

## Type Definitions

### SummarySection Props

```typescript
interface SummarySectionProps {
  title: string;              // Section title
  description?: string;       // Optional subtitle
  values: string[] | null | undefined;  // Data values to display
  onEdit: () => void;         // Edit button callback
  isComplete?: boolean;       // Completion indicator (default: true)
  isEmpty?: boolean;          // Show empty state
  customRender?: React.ReactNode;  // Custom rendering (for complex layouts)
  icon?: string;              // Emoji icon (default: 📋)
}
```

### Profile Data Structure (API Submission)

```typescript
interface ProfileData {
  preferences: {
    country?: string;
    ottServices: string[];
    languages: string[];
    genres: string[];
    contentTypes: string[];
    psychometricAnswers: Record<string, string>;
  };
  createdAt: string;  // ISO timestamp
}
```

## Styling Guide

### Color Scheme
- **Background**: `bg-brand-darker` (dark navy #0f172a)
- **Cards**: `bg-slate-800/30` with `border-slate-700/50`
- **Accents**: `brand-accent` (rose #e11d48), `brand-secondary` (purple #8b5cf6)
- **Text**: `text-brand-text` (white #f1f5f9), `text-brand-text-muted` (slate)

### Component Classes

**Cards/Sections:**
```css
.card = bg-slate-800/30 border border-slate-700/50 rounded-lg p-6
        hover:border-brand-accent/30 transition-colors
```

**Buttons:**
```css
.btn-primary = bg-gradient-to-r from-brand-accent to-brand-secondary
               hover:shadow-lg hover:shadow-brand-accent/50
.btn-ghost = border border-slate-700/50 text-brand-text hover:bg-slate-700/30
```

**Progress Bar:**
```css
.progress = bg-gradient-to-r from-brand-accent to-brand-secondary
            h-2 rounded-full transition-all duration-300
            width = (4/5) * 100% = 80%
```

## Usage Example

### Integrating New Data Section

To add a new summary section (e.g., "Recent Updates"):

```typescript
<SummarySection
  title="Recent Updates"
  description="Your latest preferences"
  values={
    recentUpdates && recentUpdates.length > 0 
      ? recentUpdates 
      : null
  }
  onEdit={() => {
    goToStep(OnboardingStep.WELCOME);
    navigate('/onboarding/preferences');
  }}
  icon="🆕"
  isEmpty={!recentUpdates || recentUpdates.length === 0}
/>
```

### Custom Rendering Example

The Psychometric section uses `customRender` for a more complex layout:

```typescript
customRender={
  psychoSummary.count > 0 ? (
    <div className="space-y-2">
      {psychoSummary.details.map((detail, idx) => (
        <div key={idx} className="flex items-start gap-3 bg-slate-700/20 rounded p-3">
          <span className="text-brand-accent font-medium text-sm">✓</span>
          <p className="text-sm text-brand-text capitalize">{detail}</p>
        </div>
      ))}
      <p className="text-xs text-brand-text-muted pt-2">
        {psychoSummary.count} of 5 questions answered
      </p>
    </div>
  ) : undefined
}
```

## API Integration

### Endpoint
**POST** `/api/users/profile`

**Expected Response:**
```json
{
  "id": "user-uuid",
  "profileId": "profile-uuid",
  "createdAt": "2024-01-15T12:00:00Z",
  "recommendations": [
    { "movieId": "123", "title": "...", "score": 0.95 }
  ]
}
```

**Error Handling:**
```typescript
if (!response.ok) {
  throw new Error(`Profile creation failed: ${response.statusText}`);
}
```

## State Management

### Zustand Store Integration

```typescript
const {
  onboarding,      // Entire onboarding state
  completeStep,    // Mark step as done
  goToStep,        // Navigate to step
} = useRecommendationStore();
```

**Store Methods Used:**
- `completeStep(OnboardingStep.REVIEW)` - Mark review complete
- `goToStep(OnboardingStep.RESULTS)` - Move to results view
- `goToStep(OnboardingStep.WELCOME)` - Go to preferences (edit)
- `goToStep(OnboardingStep.PSYCHOMETRIC)` - Go to assessment (edit)
- `goToStep(OnboardingStep.PREFERENCES)` - Go to title feedback (edit)

### Local State

```typescript
const [submitError, setSubmitError] = useState<string | null>(null);
const [isSubmitting, setIsSubmitting] = useState(false);
```

## Loading States

### During Submission
1. **Button State**: `disabled={isSubmitting}`
2. **Button Content**:
   ```tsx
   {isSubmitting && (
     <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
   )}
   {isSubmitting ? 'Generating...' : '✨ Generate My Recommendations'}
   ```
3. **Visual Feedback**: Spinner animation + opacity change

## Testing Checklist

### Functionality
- [ ] All 7 sections display correctly with store data
- [ ] Edit buttons navigate to correct screens
- [ ] Psychometric formatting uses question labels
- [ ] Content feedback stats calculate correctly
- [ ] Progress bar shows 80% (4/5)
- [ ] Step counter shows "Step 4 of 5"

### Form Submission
- [ ] Loading state activates on submit click
- [ ] Button disabled during submission
- [ ] API receives correct profileData structure
- [ ] Success navigates to `/results`
- [ ] Errors display in error banner
- [ ] Retry button allows resubmission

### Responsive Design
- [ ] Mobile: Single column layout, readable text
- [ ] Tablet: Proper spacing and padding
- [ ] Desktop: Max-width container centered
- [ ] Touch targets > 44px for buttons

### Error Scenarios
- [ ] Network error displays user message
- [ ] Invalid data shows validation error
- [ ] Missing required fields handled gracefully
- [ ] Back button works during error state

### Data Integrity
- [ ] Empty sections show "No data" state
- [ ] Multi-select arrays display all items
- [ ] Special characters in data render safely
- [ ] Psychometric answers format correctly

## Performance Considerations

### Optimization
- No heavy computations in render
- Psychometric formatting done once per mount (via `getPsychometricSummary()`)
- Event handlers memoized if component re-renders frequently
- API call uses fetch (consider adding retry logic)

### Bundle Impact
- **SummarySection** component: ~80 lines
- **ReviewPage** component: ~360 lines
- Total: ~440 lines of focused, reusable code

## Common Issues & Solutions

### Issue: Psychometric answers showing incorrect labels
**Solution**: Verify `PSYCHOMETRIC_QUESTIONS` in `data/psychometricQuestions.ts` contains all question IDs with proper answer mappings.

### Issue: Edit navigation not working
**Solution**: Check that `goToStep()` is called before `navigate()`, and target screen exists in router.

### Issue: API submission hangs
**Solution**: Add timeout handling to fetch call, implement retry logic with exponential backoff.

### Issue: Data not persisting after edit
**Solution**: Ensure Zustand store updates are being called in source screens before returning to review.

## Future Enhancements

### Planned Features
- [ ] Auto-save to localStorage for offline support
- [ ] Undo/Redo for recent changes
- [ ] Data validation summary before submission
- [ ] Recommendation preview (if API supports it)
- [ ] Share/export profile data as JSON

### Integration Points
- [ ] Real recommendation algorithm response
- [ ] User authentication (store user ID with profile)
- [ ] Analytics tracking (page views, submission events)
- [ ] A/B testing variants of button copy/styling
- [ ] Multi-step edit transitions with animations

## Related Files

### Component Dependencies
- `src/components/summary/SummarySection.tsx` - Reusable summary card
- `src/data/psychometricQuestions.ts` - Question definitions & labels
- `src/types/index.ts` - Type definitions for UserPreferences

### Store Integration
- `src/store/recommendationStore.ts` - Zustand state management

### Routes
- `src/router.tsx` - `/review` route mapping

### Supporting Pages
- `src/pages/OnboardingScreen1.tsx` - Edit source for location/OTT/languages/genres/types
- `src/pages/OnboardingScreen2.tsx` - Edit source for psychometric
- `src/pages/PreferencesPage.tsx` - Edit source for content feedback
- `src/pages/ResultsPage.tsx` - Next destination after submission

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2024-01-15 | Initial implementation with 7 sections, edit routing, API integration |

---

**Component Status**: ✅ Complete  
**Last Updated**: 2024-01-15  
**Maintainer**: CinemaMatch Dev Team
