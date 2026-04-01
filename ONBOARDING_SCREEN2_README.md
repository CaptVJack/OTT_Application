# Onboarding Screen 2: Psychometric Assessment

The second screen in the CinemaMatch onboarding journey collects psychometric data to understand user preferences and emotional states that influence content recommendations.

## Overview

**Screen 2 of 5: Psychometric Assessment**

This screen presents 5 psychometric questions with:
- ✨ Adaptive weekday/weekend messaging
- 🎯 Minimum 3 of 5 questions required (not all mandatory)
- 🎨 Large card-based answer options with icons
- ⚡ Smooth animated transitions between questions
- 📱 Responsive mobile-first design
- 🔄 Real-time validation feedback

## Features

### Adaptive Day-Based Messaging

The screen detects whether the user is visiting on a weekday or weekend and adjusts question wording:

```typescript
// Example: Energy Level Question

// Weekday: "How's your energy level after work?"
// Weekend: "What's your energy level today?"
```

Each question has contextually appropriate phrasing that makes sense for the time of visit.

### 5 Core Questions

1. **Energy Level** (Required)
   - How the user's current energy state affects content preference
   - Options: Exhausted → Tired → Neutral → Energetic → Hyper
   - Determines pace and intensity of recommended content

2. **Emotional Vibe** (Required)
   - What emotional experience user seeks
   - Options: Comfort → Laugh → Inspired → Thrilled → Profound
   - Maps to content tone and genres

3. **Narrative Complexity** (Required)
   - User's preference for story complexity
   - Options: Simple → Moderate → Complex → Very Complex
   - Influences plot depth and character development

4. **Watching With** (Optional)
   - Current viewing context
   - Options: Alone → Partner → Friends → Family → Kids
   - Filters based on content appropriateness

5. **Time Commitment** (Optional)
   - How much time user has available
   - Options: Quick (30min) → Medium (1-2hr) → Long (3+hr) → Binge (series)
   - Recommends appropriate format/runtime

### Validation Rules

- **Minimum Required:** 3 of 5 questions must be answered
- **Required Questions:** Energy, Emotional Vibe, Narrative Complexity
- **Optional Questions:** Watching With, Time Commitment
- **Error Feedback:** Displayed when Continue clicked with insufficient answers

## Component Structure

### Files Involved

```
frontend/src/pages/OnboardingScreen2.tsx          # Main page component
frontend/src/data/psychometricQuestions.ts        # Question configuration
frontend/src/components/psychometric/QuestionCard.tsx  # Question display component
frontend/src/utils/dayDetection.ts                # Day type detection
frontend/src/utils/psychometricValidation.ts      # Answer validation
frontend/src/types/index.ts                       # TypeScript interfaces
frontend/src/store/recommendationStore.ts         # State management (Zustand)
```

### Data Flow

```
User selects answer
    ↓
QuestionCard component updates selected answer
    ↓
Local state updated (answers object)
    ↓
Real-time validation triggers
    ↓
On Continue: validatePsychometricAnswers()
    ↓
If valid: updatePreferences() → Zustand store
    ↓
Navigate to next screen (/preferences)
```

## Usage

### Basic Integration

```tsx
import OnboardingScreen2 from '@/pages/OnboardingScreen2';

// In router configuration:
{
  path: 'onboarding/assessment',
  element: <OnboardingScreen2 />,
}
```

### Accessing Answers in Store

```tsx
import { useRecommendationStore } from '@/store/recommendationStore';

function MyComponent() {
  const preferences = useRecommendationStore(state => 
    state.onboarding.userProfile?.preferences
  );
  
  const answers = preferences?.psychometricAnswers;
  // answers = { 'energy-level': 'energetic', 'emotional-vibe': 'thrilled', ... }
}
```

## Type Definitions

### PsychometricAnswers

```typescript
type PsychometricAnswers = {
  [questionId: string]: string;  // answerId
}

// Example:
{
  'energy-level': 'energetic',
  'emotional-vibe': 'thrilled',
  'narrative-complexity': 'complex',
  'watching-with': 'friends',
  'time-commitment': 'long'
}
```

### Question Structure

```typescript
interface PsychometricQuestion {
  id: string;
  weekdayQuestion: string;    // Weekday phrasing
  weekendQuestion: string;    // Weekend phrasing
  subtitle: string;           // Additional context
  required: boolean;          // If question is mandatory
  answers: QuestionAnswer[];  // Answer options
}

interface QuestionAnswer {
  id: string;
  label: string;     // "😴 Exhausted"
  description: string;  // "Need rest before watching"
  icon: string;      // Emoji or symbol
  score: number;     // 0-100 preference weight
}
```

## Styling

### Dark Premium Theme

The screen uses the established CinemaMatch design system:

- **Background:** Navy dark (`bg-brand-darker`)
- **Accent Color:** Rose pink (`from-brand-accent`)
- **Secondary:** Purple (`to-brand-secondary`)
- **Text:** Soft white (`text-brand-text`)
- **Borders:** Subtle slate (`border-slate-700/50`)

### Responsive Design

- Mobile: 1 column, full-width cards
- Tablet/Desktop: Optimized spacing with max-width container

### Animations

- `animate-slide-up`: Questions slide in from bottom
- `transition-all duration-300`: Smooth progress bar updates
- `animate-spin`: Loading spinner on answers

## Navigation Flow

```
OnboardingScreen1
    ↓
  Continue (with valid location, OTT, etc.)
    ↓
OnboardingScreen2  ← YOU ARE HERE
    ↓
  Continue (with 3+ answers)
    ↓
PreferencesPage (Screen 3)
```

### Navigation Triggers

- **Previous Button:** Can go back to previous question
- **Next Button:** Advance to next question (no validation)
- **Review Answers:** Shows summary of all answers
- **Continue Button:** 
  - Validates 3+ questions answered
  - Saves to Zustand store
  - Navigates to `/preferences`

## State Management (Zustand)

### Store Integration

```typescript
// Accessing store
const { updatePreferences, completeStep, goToStep } = useRecommendationStore();

// Updating answers
updatePreferences({
  psychometricAnswers: {
    'energy-level': 'energetic',
    'emotional-vibe': 'thrilled',
    // ... other answers
  }
});

// Marking step complete
completeStep(OnboardingStep.PSYCHOMETRIC);
goToStep(OnboardingStep.PREFERENCES);
```

### Persisted Data

Answers are stored in `onboarding.userProfile.preferences.psychometricAnswers`:

```typescript
{
  userProfile: {
    preferences: {
      country: "United States",
      ottServices: ["Netflix", "Prime"],
      languages: ["English"],
      genres: ["Science Fiction", "Drama"],
      contentTypes: ["Movies"],
      psychometricAnswers: {  // ← Answers stored here
        "energy-level": "energetic",
        "emotional-vibe": "thrilled",
        "narrative-complexity": "complex"
      }
    }
  }
}
```

## Validation

### Validation Functions

Located in `src/utils/psychometricValidation.ts`:

```typescript
// Validate all answers
const validationErrors = validatePsychometricAnswers(answers);

// Check if valid
const isValid = isAnswersValid(validationErrors);

// Get count of answered questions
const count = getAnsweredCount(answers);

// Check individual question
const isAnswered = answers['energy-level'] !== undefined;
```

### Error Scenarios

1. **Less than 3 questions answered**
   - Error: "Please answer at least 3 questions to proceed"
   - Shows how many answered vs. required
   - Continue button disabled

2. **Missing required question**
   - Shown in error message
   - User can answer any 3 to proceed (required ones help most)

## Customization

### Changing Questions

Edit `src/data/psychometricQuestions.ts`:

```typescript
// Add new question
{
  id: 'new-question-id',
  weekdayQuestion: "Weekday phrasing?",
  weekendQuestion: "Weekend phrasing?",
  required: true,  // or false for optional
  answers: [
    {
      id: 'option-1',
      label: '😊 Option 1',
      description: 'Description',
      icon: '😊',
      score: 20
    },
    // ... more options
  ]
}
```

### Changing Validation Rules

Edit `src/utils/psychometricValidation.ts`:

```typescript
export const MINIMUM_QUESTIONS_REQUIRED = 3;  // Change requirement

// Modify validation logic in validatePsychometricAnswers()
```

### Styling Overrides

Modify Tailwind classes in `OnboardingScreen2.tsx` and `QuestionCard.tsx`:

```tsx
// Example: Change progress bar color
<div className="bg-gradient-to-r from-blue-500 to-purple-600 ..." />

// Example: Change answer card styling
className={`p-4 rounded-lg border-2 ${selected ? 'border-blue-500' : 'border-gray-700'}`}
```

## Performance Considerations

- ✅ Uses React hooks efficiently (no unnecessary re-renders)
- ✅ LocalStorage ready (can add via Zustand persist middleware)
- ✅ Answer validation cached (only validates on change)
- ✅ No API calls on this screen (data stays local until continue)
- ✅ Smooth animations with GPU acceleration (transform/opacity)

## Testing

### Manual Testing Checklist

- [ ] Load screen, day type adapts correctly (check console logs)
- [ ] Click each answer option - updates selected state
- [ ] Click Previous/Next buttons - navigate between questions
- [ ] Click Continue with <3 answers - shows error
- [ ] Click Continue with ≥3 answers - shows no error
- [ ] Navigates to `/preferences` after Continue
- [ ] Zustand store has answers saved
- [ ] Mobile layout responsive (test at 375px width)
- [ ] Animations smooth (check DevTools performance)

### Example Test Data

```typescript
// Valid answers (≥3 questions)
{
  'energy-level': 'energetic',
  'emotional-vibe': 'thrilled',
  'narrative-complexity': 'complex'
  // Only 3, optional questions not required
}

// Invalid answers (<3 questions)
{
  'energy-level': 'exhausted'
  // Only 1, needs 2 more
}
```

## Common Issues & Solutions

### Issue: Screen not updating when question selected

**Solution:** Check that `onAnswerSelect` callback is properly wired:
```tsx
<QuestionCard
  ...
  onAnswerSelect={handleAnswerSelect}  // Must be passed
  ...
/>
```

### Issue: Navigation not working after Continue

**Solution:** Verify Zustand store methods are called:
```tsx
updatePreferences({ psychometricAnswers: answers });  // Save first
completeStep(OnboardingStep.PSYCHOMETRIC);           // Mark complete
goToStep(OnboardingStep.PREFERENCES);                // Set next
navigate('/preferences');                            // Route change
```

### Issue: Day detection not working

**Solution:** Check `dayDetection.ts` is imported:
```tsx
import { getCurrentDayType, getDayInfo } from '@/utils/dayDetection';

const dayType = getCurrentDayType();  // Should return 'weekday' or 'weekend'
```

## Next Steps

After completing Screen 2, the user proceeds to:

**Screen 3: Title Preferences** (`/preferences`)
- Refine genre and rating preferences
- Select content ratings to avoid
- Save final preferences

## API Integration (Future)

When backend is ready, add API call to save assessment:

```typescript
// After answer validation
const response = await assessmentApi.submitAssessment({
  userId: userProfile.id,
  answers: answers,
  dayType: dayType,
  timestamp: new Date().toISOString()
});

if (response.success) {
  navigate('/preferences');
}
```

## References

- **Full Project Docs:** [../../README.md](../../README.md)
- **Component Props:** See QuestionCardProps in QuestionCard.tsx
- **Type Definitions:** [src/types/index.ts](../src/types/index.ts)
- **Store Docs:** [src/store/recommendationStore.ts](../src/store/recommendationStore.ts)
- **Design System:** [src/styles/globals.css](../src/styles/globals.css)

---

**Version:** 1.0.0  
**Last Updated:** March 2026  
**Status:** Complete & Ready for Integration
