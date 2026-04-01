# Onboarding Screen 1 - OTT Preferences Collection

## Overview

The first onboarding screen collects essential user preferences for a movie recommendation system:
- **Country/Region** - Determines content availability
- **OTT Subscriptions** - Shows available content across services
- **Languages** - Filters content in preferred languages
- **Genres** - Personalizes recommendations
- **Content Types** - Movies, series, documentaries, anime, short-form

## File Structure

```
frontend/src/
├── pages/
│   └── OnboardingScreen1.tsx           # Main screen component
│   └── OnboardingScreen1.docs.ts      # Usage documentation
├── components/
│   └── forms/
│       └── SelectComponents.tsx        # Chip, MultiSelect, Select components
├── data/
│   └── onboardingOptions.ts           # Dummy data (countries, services, etc.)
├── utils/
│   └── onboardingValidation.ts        # Form validation logic
└── store/
    └── recommendationStore.ts         # Zustand store (updated)
```

## Components

### 1. `Chip`
Reusable button component for multi-select functionality.

**Props:**
```typescript
interface ChipProps {
  id: string;
  label: string;
  selected: boolean;
  onClick: (id: string) => void;
  icon?: string;
  variant?: 'default' | 'ott' | 'genre' | 'language';
  disabled?: boolean;
}
```

**Usage:**
```tsx
<Chip
  id="netflix"
  label="Netflix"
  selected={true}
  onClick={handleChipClick}
  icon="🎬"
  variant="ott"
/>
```

### 2. `MultiSelect`
Multi-select component with chips for selecting multiple options.

**Props:**
```typescript
interface MultiSelectProps {
  label: string;
  options: { id: string; name: string; logo?: string; icon?: string }[];
  selected: string[];
  onChange: (selected: string[]) => void;
  error?: string;
  variant?: 'default' | 'ott' | 'genre' | 'language';
  required?: boolean;
  maxSelections?: number;
}
```

**Usage:**
```tsx
<MultiSelect
  label="Streaming Services"
  options={OTT_SERVICES}
  selected={ottServices}
  onChange={setOttServices}
  variant="ott"
  required
/>
```

### 3. `Select`
Single-select dropdown component.

**Props:**
```typescript
interface SelectProps {
  label: string;
  options: { id: string; name: string }[];
  value: string;
  onChange: (value: string) => void;
  error?: string;
  required?: boolean;
  placeholder?: string;
}
```

**Usage:**
```tsx
<Select
  label="Country / Region"
  options={COUNTRIES}
  value={country}
  onChange={setCountry}
  required
/>
```

## Validation

The `validateOnboardingForm` function checks:

```typescript
// All fields required
✓ Country must be selected
✓ At least 1 OTT service selected
✓ At least 1 language selected
✓ At least 1 genre selected
✓ At least 1 content type selected
```

Returns validation errors:
```typescript
interface OnboardingFormErrors {
  country?: string;
  ottServices?: string;
  languages?: string;
  genres?: string;
  contentTypes?: string;
}
```

## Data Structure

### Form Data
```typescript
interface OnboardingFormData {
  country: string;
  ottServices: string[];
  languages: string[];
  genres: string[];
  contentTypes: string[];
}
```

### Stored in Zustand
```typescript
// Updated UserPreferences interface
interface UserPreferences {
  // Onboarding screen (NEW)
  country?: string;
  ottServices: string[];
  languages: string[];
  genres: string[];
  contentTypes: string[];
  
  // Assessment-derived (existing)
  genreAffinities: GenreAffinity[];
  genreWeights: Record<string, number>;
  // ...
}
```

## Store Integration

### Store Actions
```typescript
// Update preferences
const { updatePreferences } = useRecommendationStore();
updatePreferences({
  country: 'IN',
  ottServices: ['netflix', 'prime'],
  // ...
});

// Get preferences
const { getPreferences } = useRecommendationStore();
const prefs = getPreferences();
console.log(prefs.country); // 'IN'
```

## Dummy Data

### COUNTRIES
```typescript
[
  { id: 'IN', name: 'India' },
  { id: 'US', name: 'United States' },
  { id: 'GB', name: 'United Kingdom' },
  // ... more countries
]
```

### OTT_SERVICES
```typescript
[
  { id: 'netflix', name: 'Netflix', logo: '🎬', color: '#E50914' },
  { id: 'prime', name: 'Amazon Prime Video', logo: '▶️', color: '#00A8E1' },
  { id: 'disney', name: 'Disney+ Hotstar', logo: '⭐', color: '#113CCF' },
  // ... more services
]
```

### LANGUAGES
```typescript
[
  { id: 'en', name: 'English' },
  { id: 'hi', name: 'Hindi' },
  { id: 'ta', name: 'Tamil' },
  // ... more languages (15 total)
]
```

### GENRES
```typescript
[
  { id: 'action', name: '🎬 Action' },
  { id: 'comedy', name: '😂 Comedy' },
  // ... 15 genres with emojis
]
```

### CONTENT_TYPES
```typescript
[
  { id: 'movies', name: '🎬 Movies' },
  { id: 'series', name: '📺 Series' },
  { id: 'documentaries', name: '📽️ Documentaries' },
  { id: 'anime', name: '🎌 Anime' },
  { id: 'shortform', name: '⏱️ Short-form Content' },
]
```

## UI/UX Features

### Progress Indicator
- Shows "Step 1 of 5"
- Visual progress bar (20% for first screen)
- Updates on each navigation

### Form Validation
- Real-time validation after first interaction
- Error messages displayed inline
- Continue button disabled until all fields valid
- Summary card shows selected items when form is valid

### Responsive Design
- Mobile-first approach
- Flex-wrap chips for smaller screens
- Full-width inputs
- Touch-friendly button sizes

### Visual Feedback
- Chip selection shows checkmark (✓)
- Selected chips have accent color
- Hover states on interactive elements
- Smooth transitions and animations

## Styling

All components use Tailwind CSS with custom theme colors:

```css
/* From tailwind.config.js */
brand-darker: #0f172a
brand-dark: #1e293b
brand-accent: #e11d48
brand-secondary: #8b5cf6
brand-text: #f1f5f9
brand-text-muted: #cbd5e1
```

## Routes

```
/welcome               - WelcomePage (intro)
/onboarding/preferences - OnboardingScreen1 (this screen)
/psychometric          - PsychometricPage (assessment)
/preferences           - PreferencesPage (title refinement)
/review                - ReviewPage (confirmation)
/results               - ResultsPage (recommendations)
```

## Integration Example

```tsx
import OnboardingScreen1 from '@/pages/OnboardingScreen1';
import { useRecommendationStore } from '@/store/recommendationStore';

function MyComponent() {
  const { getPreferences } = useRecommendationStore();
  const prefs = getPreferences();

  // Access saved preferences
  console.log(prefs.ottServices); // ['netflix', 'prime']
  console.log(prefs.languages);   // ['en', 'hi']
}
```

## Extending the Onboarding

### Add More Options
1. Edit `src/data/onboardingOptions.ts`
2. Update validation if needed in `src/utils/onboardingValidation.ts`
3. Update `UserPreferences` interface in `src/types/index.ts`

### Add More Fields
1. Add field to `OnboardingFormData` interface
2. Add to form component in `OnboardingScreen1.tsx`
3. Update store to handle new field
4. Add validation rules

### Change Styling
All component styles are Tailwind-based. Modify:
- `tailwind.config.js` - Theme colors
- `styles/globals.css` - Custom component classes
- `SelectComponents.tsx` - Component variant styles

## Performance Considerations

- Components are lightweight functional components
- Zustand store uses selective updates (only preferences updated)
- Validation only runs after first interaction
- Chips use React keys for efficient list rendering
- No unnecessary re-renders due to proper memoization

## Accessibility

✓ Proper form labels for all inputs
✓ Error messages are contextual and clear
✓ Color not sole indicator of selection (checkmarks used)
✓ Keyboard navigable
✓ Touch-friendly button sizes
✓ ARIA attributes on interactive elements

## Browser Support

- Modern browsers (Chrome, Firefox, Safari, Edge)
- Mobile browsers (iOS Safari, Chrome Mobile)
- Responsive design (320px and up)
- Works without JavaScript (graceful degradation for selects)

## Testing

To test the component:

```tsx
// Test in your application
import OnboardingScreen1 from '@/pages/OnboardingScreen1';

// The component handles:
1. Form validation on Continue click
2. Progressive validation as user fills fields
3. Data persistence in Zustand store
4. Navigation to next screen on valid submission
5. Prefilled data if returning to this screen
```

## Future Enhancements

- [ ] Add genre subcategories (e.g., Action → Superhero, Adventure)
- [ ] Add region-specific content recommendations
- [ ] Implement search for countries/languages
- [ ] Add image thumbnails for OTT services
- [ ] Add analytics tracking for preferred options
- [ ] Implement A/B testing variants
- [ ] Add skip/optional fields option
- [ ] Implement dynamic form fields based on region

---

**Version:** 1.0.0  
**Created:** March 18, 2026  
**Status:** Ready for Integration
