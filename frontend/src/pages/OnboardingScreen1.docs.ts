/**
 * Onboarding Screen 1 - Usage Guide
 * 
 * This file demonstrates how the preferences collection screen works
 * and how to integrate it into your application.
 */

/*
=== COMPONENT HIERARCHY ===

OnboardingScreen1 (Main Screen)
  └── Progress indicator (Step 1 of 5)
  ├── Select (Country dropdown)
  ├── MultiSelect (OTT Services with chips)
  ├── MultiSelect (Preferred Languages)
  ├── MultiSelect (Favorite Genres)
  ├── MultiSelect (Content Types)
  └── Navigation buttons


=== DATA FLOW ===

1. User fills out form fields
2. Form validation triggers on field changes
3. Valid form data is saved to Zustand store via updatePreferences()
4. Continue button navigates to /psychometric
5. PsychometricPage can access saved preferences via getPreferences()


=== FORM VALIDATION ===

All fields are required:
- Country: Must select exactly one
- OTT Services: Minimum 1 required
- Languages: Minimum 1 required
- Genres: Minimum 1 required
- Content Types: Minimum 1 required

Validation happens in real-time after first interaction with a field.


=== COMPONENT PROPS ===

<Select />
  - label: string (required)
  - options: { id, name }[] (required)
  - value: string (required)
  - onChange: (value) => void (required)
  - error?: string (optional)
  - required?: boolean (optional)
  - placeholder?: string (optional)

<MultiSelect />
  - label: string (required)
  - options: { id, name, logo?, icon? }[] (required)
  - selected: string[] (required)
  - onChange: (selected) => void (required)
  - error?: string (optional)
  - variant?: 'default' | 'ott' | 'genre' | 'language' (optional)
  - required?: boolean (optional)
  - maxSelections?: number (optional)

<Chip />
  - id: string (required)
  - label: string (required)
  - selected: boolean (required)
  - onClick: (id) => void (required)
  - icon?: string (optional)
  - variant?: 'default' | 'ott' | 'genre' | 'language' (optional)
  - disabled?: boolean (optional)


=== ZUSTAND STORE INTEGRATION ===

In component:
  const { updatePreferences, getPreferences } = useRecommendationStore();

Update preferences:
  updatePreferences({
    country: 'IN',
    ottServices: ['netflix', 'prime'],
    languages: ['en', 'hi'],
    genres: ['action', 'drama'],
    contentTypes: ['movies', 'series']
  });

Get preferences:
  const prefs = getPreferences();
  console.log(prefs.country);


=== DUMMY DATA ===

Available in @/data/onboardingOptions.ts:
- COUNTRIES: [{ id, name }, ...]
- OTT_SERVICES: [{ id, name, logo, color }, ...]
- LANGUAGES: [{ id, name }, ...]
- GENRES: [{ id, name }, ...]
- CONTENT_TYPES: [{ id, name }, ...]


=== CUSTOMIZATION ===

To add more options, edit files:
1. src/data/onboardingOptions.ts - Add options
2. src/utils/onboardingValidation.ts - Update validation if needed
3. src/pages/OnboardingScreen1.tsx - Update UI if needed
4. src/types/index.ts - Update UserPreferences interface


=== STYLING ===

All styles use Tailwind CSS and custom theme:
- Chip variants apply different colors and hover states
- MultiSelect shows selected count for larger lists
- Form sections use card styling with info tooltips
- Progress bar shows visual feedback (20% for step 1 of 5)


=== ACCESSIBILITY ===

- All form fields have labels
- Error messages are contextual
- Chip buttons use aria-pressed for selection state
- Color is not the only indicator of selection (✓ checkmark added)
- Touch-friendly button sizes (py-3 minimum for mobile)


=== BROWSER COMPATIBILITY ===

- Modern browsers (Chrome, Firefox, Safari)
- Mobile responsive (takes full viewport width on mobile)
- Works with keyboard navigation
- Touch-optimized for mobile devices

*/

// Export all types for external use
export type { OnboardingFormData, OnboardingFormErrors } from '@/utils/onboardingValidation';
export * from '@/data/onboardingOptions';
export { validateOnboardingForm, isFormValid } from '@/utils/onboardingValidation';
