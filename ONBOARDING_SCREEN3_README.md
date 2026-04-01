# Onboarding Screen 3: Preferences Refinement (Title Feedback)

The third screen in the CinemaMatch onboarding journey lets users provide lightweight feedback on content across 5 categories to further refine recommendations.

## Overview

**Screen 3 of 5: Preferences Refinement**

This screen presents horizontally scrollable cards of movies, series, and directors with:
- 🍿 5 Content categories (Popular Movies, Series, Directors, Award-winning, Regional)
- ♥️ Like/Dislike/Skip quick interaction buttons
- 📱 Mobile-friendly horizontal scrolling
- ⭐ Optional feedback (users can skip entirely)
- 📊 Real-time feedback statistics
- ✨ Smooth animations and visual feedback

## Features

### Optional Content Feedback

Unlike previous screens that require validation, Screen 3 is **completely optional**:
- User can interact with as many or as few items as desired
- Minimum 0 items required (user can skip everything)
- "Skip This Step" button available at bottom
- No penalty for skipping - all recommendations still available

### 5 Content Categories

Horizontally scrollable sections with 6 items each:

1. **Popular Movies** 🍿
   - Currently trending films
   - Contains mix of genres and languages
   - 6 sample titles with years, ratings, genres

2. **Popular Series** 📺
   - Top-performing shows across streaming services
   - Various genres: Drama, Thriller, Romance, Fantasy
   - 6 sample titles with metadata

3. **Famous Directors** 🎬
   - Master filmmakers and their signature styles
   - Focus on director name and brief description
   - Non-scrollable posterized style
   - 6 world-renowned directors

4. **Award-Winning Content** 🏆
   - Critically acclaimed titles
   - Recent award winners (Golden Globe, Emmy, BAFTA, Cannes)
   - Movies and series mixed
   - 6 prestigious titles

5. **Regional Favorites** 🌍
   - Best content from different regions
   - Bollywood, K-dramas, Spanish cinema, Anime, Telugu, Portuguese
   - Language diversity emphasized
   - 6 regional favorites

### Interaction Model

Each content card offers 3 quick actions:

1. **❤️ Like** - "Add to Watchlist"
   - Indicates strong interest
   - Shows bounce animation with "Added to Watchlist" confirmation
   - Counted in statistics

2. **👎 Dislike** - "Not Interested"
   - Tells system to avoid similar content
   - Shows "Noted" confirmation
   - Helps refine out inappropriate options

3. **⏭️ Skip** - "Show Me Something Else"
   - Don't rate this item
   - System will prioritize other items
   - No commitment either way

### Feedback Statistics

Optional collapsible panel shows:
- Count of likes, dislikes, skips
- Recent feedback items (last 5)
- Real-time update as user provides feedback

## Component Structure

### Files Involved

```
frontend/src/pages/PreferencesPage.tsx          # Main page (Screen 3)
frontend/src/components/content/ContentCard.tsx # Card display component
frontend/src/data/mockContent.ts                # Mock content data
frontend/src/types/index.ts                     # TypeScript interfaces
frontend/src/router.tsx                         # Route config
```

### Component Hierarchy

```
PreferencesPage (Main Screen)
├── Header (Title, Progress, Stats)
├── Info Banner (Optional explanation)
├── ContentSection (5 sections, one per category)
│   └── ContentCard (6 items per section)
│       ├── Poster Image
│       ├── Hover Overlay (Rating, Genres, Language)
│       ├── Action Buttons (Like/Dislike/Skip)
│       └── Feedback Indicators
└── Navigation (Skip / Continue buttons)
```

### Data Flow

```
User taps Like/Dislike/Skip
    ↓
ContentCard handles interaction
    ↓
Feedback recorded in state
    ↓
Visual feedback shown (emoji + confirmation)
    ↓
Card becomes interactive again after delay
    ↓
Statistics updated
    ↓
User continues or skips
    ↓
Navigate to next screen (/review)
```

## Usage

### Basic Integration

The screen is already integrated into the router at `/preferences`:

```tsx
// In router.tsx
{
  path: 'preferences',
  element: <PreferencesPage />,
}
```

### Navigation Flow

```
OnboardingScreen2 (Assessment)
       ↓
   [Continue]
       ↓
PreferencesPage (Content Feedback) ← NEW
       ↓
   [Continue or Skip]
       ↓
ReviewPage (Confirm All Choices)
```

### Importing Components

```tsx
import PreferencesPage from '@/pages/PreferencesPage';
import { ContentCard } from '@/components/content/ContentCard';
import { CONTENT_SECTIONS } from '@/data/mockContent';
```

## Type Definitions

### ContentItem

```typescript
interface ContentItem {
  id: string;
  title: string;
  type: 'movie' | 'series' | 'director';
  year?: number;
  posterUrl: string;
  language?: string;
  genres?: string[];
  director?: string;
  rating?: number;
}
```

### ContentSection

```typescript
interface ContentSection {
  id: string;
  title: string;
  description: string;
  items: ContentItem[];
}
```

### ContentFeedback (Local)

```typescript
interface ContentFeedback {
  contentId: string;
  contentTitle: string;
  contentType: string;
  feedback: 'like' | 'dislike' | 'skip';
  timestamp: string;
}
```

### ContentCard Props

```typescript
interface ContentCardProps {
  item: ContentItem;
  onLike: (itemId: string) => void;
  onDislike: (itemId: string) => void;
  onSkip: (itemId: string) => void;
  isLoading?: boolean;
}
```

## Styling

### Dark Premium Theme

- **Background:** Navy dark (`bg-brand-darker`)
- **Accent:** Rose pink (`from-brand-accent`, `text-brand-accent`)
- **Secondary:** Purple (`to-brand-secondary`)
- **Text:** Soft white (`text-brand-text`)
- **Borders:** Subtle slate (`border-slate-700/50`)

### Card Dimensions

- **Movies/Series:** 208px wide (w-52) × aspect-ratio 3:4.5
- **Directors:** 160px wide (w-40) × aspect-ratio 1:1
- **Gap between cards:** 16px (gap-4)
- **Horizontal scroll:** Smooth snap scrolling

### Responsive Design

- Mobile: Full width with horizontal scroll
- Tablet: Max-width-7xl container with padding
- Desktop: Centered layout with overflow scroll
- Smooth transitions on hover/interaction

### Animations

- `animate-fade-in`: Hover overlay appears
- `animate-bounce`: Like/dislike confirmation
- `animate-slide-up`: Statistics panel
- Smooth scroll behavior with CSS snap points
- Scale effect (hover:scale-105) on cards

## Content Structure

### Mock Data File (`src/data/mockContent.ts`)

Provides:
- 6 popular movies with year, language, genres, director, rating
- 6 popular series with metadata
- 6 famous directors with descriptions
- 6 award-winning titles (mixed movies/series)
- 6 regional favorites (global representation)
- All sections grouped in `CONTENT_SECTIONS` array

### Sample Poster URLs

Uses placeholder service with custom styling:
```
https://via.placeholder.com/300x450/1a1a2e/e11d48?text={title}
```

Can be replaced with real movie poster URLs from TMDB or OMDB.

## Interaction Details

### ContentCard Component

**Responsibilities:**
- Display poster image with fallback
- Show hover overlay with metadata
- Render 3 action buttons (Like/Dislike/Skip)
- Handle feedback state (showing confirmation, disabling buttons)
- Manage button animations

**Key Features:**
- Adaptive sizing (directors vs content)
- Feedback visual indicators (emoji bounces)
- Confirmation messages ("Added to Watchlist", "Noted", "Skipped")
- Error handling for missing poster images

### PreferencesPage Component

**Responsibilities:**
- Manage overall feedback state
- Handle like/dislike/skip callbacks
- Render all 5 content sections
- Show/hide statistics panel
- Navigate between screens
- Track feedback count and types

**Key Methods:**
- `handleLike(itemId)` - Add like feedback
- `handleDislike(itemId)` - Add dislike feedback
- `handleSkip(itemId)` - Add skip feedback
- `handleSkipScreen()` - Skip entire section
- `handleContinue()` - Proceed to next screen
- `proceedToNextScreen()` - Navigate to /review

### ContentSection Component

**Responsibilities:**
- Display category header
- Render horizontally scrollable container
- Organize cards with snap scrolling
- Show scroll indicators on hover
- Prioritize items without feedback

**Smart Sorting:**
Items with feedback are moved to end of scroll
New items appear at front for easier access

## Navigation

### Skip Behavior

Users can skip at two levels:

1. **Skip Individual Item** - Don't provide feedback
   - Card remains but moves to end
   - User continues to next items
   - Feedback not recorded

2. **Skip Entire Screen** - Don't provide any feedback
   - [Skip This Step] button at bottom
   - No feedback data recorded
   - Proceeds directly to next screen (/review)

### Continue Behavior

- **With Feedback:** Saves feedback count display
- **Without Feedback:** Still proceeds (optional)
- Both proceed to `/review` screen
- Mark step as completed in Zustand

## State Management

### Local State (Component Level)

```typescript
const [feedback, setFeedback] = useState<ContentFeedback[]>([]);
const [showStats, setShowStats] = useState(false);
```

### Zustand Integration (Global State)

Currently, feedback is stored locally. To persist to Zustand:

```typescript
// In handleContinue() or handleLike():
updatePreferences({
  contentFeedback: feedback
});

// Access later:
const preferences = useRecommendationStore(s => 
  s.onboarding.userProfile?.preferences
);
const feedback = preferences?.contentFeedback;
```

### Statistics Calculated

```typescript
const likes = feedback.filter(f => f.feedback === 'like').length;
const dislikes = feedback.filter(f => f.feedback === 'dislike').length;
const skips = feedback.filter(f => f.feedback === 'skip').length;
```

## Customization

### Adding New Content

Edit `src/data/mockContent.ts`:

```typescript
export const POPULAR_MOVIES: ContentItem[] = [
  {
    id: 'movie-1',
    title: 'New Movie Title',
    type: 'movie',
    year: 2025,
    posterUrl: 'https://api.example.com/poster.jpg',
    language: 'English',
    genres: ['Action', 'Thriller'],
    director: 'Director Name',
    rating: 8.5,
    description: 'Short description'
  },
  // ... more items
];
```

### Changing Card Styling

Edit `src/components/content/ContentCard.tsx`:

```tsx
// Card size
const cardWidthClass = isDirector ? 'w-40' : 'w-52';  // Change widths

// Button colors
className="... text-brand-accent ..."  // Change accent color

// Hover effect
className="... hover:scale-105 ..."     // Change scale
```

### Adding Real Movie API

Replace mock data with real API call:

```typescript
const [items, setItems] = useState<ContentItem[]>([]);

useEffect(() => {
  const fetchMovies = async () => {
    const response = await fetch('/api/movies/popular');
    const data = await response.json();
    setItems(data.items);
  };
  fetchMovies();
}, []);
```

### Modifying Feedback Actions

Add more actions beyond Like/Dislike/Skip:

```typescript
// Add remove action to remove item
const handleRemove = (itemId: string) => {
  setItems(prev => prev.filter(i => i.id !== itemId));
};

// Add watchlist functionality
const handleAddToWatchlist = (itemId: string) => {
  // Custom logic
};
```

## Performance Considerations

- ✅ Efficient list rendering (6 items × 5 sections = 30 cards)
- ✅ Lazy loading ready (horizontal scroll avoids initial load)
- ✅ Memoization not needed (small component tree)
- ✅ No API calls (mock data only)
- ✅ LocalStorage ready (Zustand persist middleware)
- ✅ GPU-accelerated animations (transform/opacity)

## Testing

### Manual Testing Checklist

- [ ] Load screen, all 5 sections visible
- [ ] Horizontal scroll works on all sections
- [ ] Click Like button - shows ❤️ animation
- [ ] Click Dislike button - shows 👎 animation
- [ ] Click Skip button - shows ⏭️ animation
- [ ] Feedback count increases in top-right
- [ ] Open statistics panel - shows correct counts
- [ ] "Skip This Step" button works
- [ ] "Continue" button works
- [ ] Navigation to /review works
- [ ] Mobile layout responsive (test at 375px)
- [ ] Poster images load correctly
- [ ] Hover overlay shows on desktop
- [ ] Cards reprioritize after feedback

### Example Test Scenarios

**Scenario 1: Like a Movie**
1. Scroll to Popular Movies
2. Click ❤️ Like on first card
3. See animation
4. Confirm count increases

**Scenario 2: Skip Entire Screen**
1. Don't interact with any cards
2. Click "Skip This Step"
3. Navigate to /review

**Scenario 3: Mixed Feedback**
1. Like 2 items
2. Dislike 1 item
3. Skip 3 items
4. Open statistics
5. Verify counts
6. Click Continue
7. Proceed to /review

## Common Issues & Solutions

### Issue: Cards not scrolling horizontally

**Solution:** Ensure overflow-x-auto is applied to container
```tsx
className="flex gap-4 overflow-x-auto pb-4 scroll-smooth"
```

### Issue: Poster images not loading

**Solution:** Check placeholder URL format and fallback
```tsx
onError={(e) => {
  (e.target as HTMLImageElement).src = 
    `https://via.placeholder.com/300x450/1a1a2e/e11d48?text=${encodeURIComponent(item.title)}`;
}}
```

### Issue: Feedback not triggering

**Solution:** Verify handlers are properly wired
```tsx
<ContentCard
  item={item}
  onLike={handleLike}        // ✓ Must be passed
  onDislike={handleDislike}  // ✓ Must be passed
  onSkip={handleSkip}        // ✓ Must be passed
/>
```

### Issue: Animation choppy on mobile

**Solution:** Use hardware acceleration
```tsx
className="... transition-transform duration-300 ...use transform instead of left/top"
```

## API Integration (Future)

When backend ready, fetch real content:

```typescript
useEffect(() => {
  const fetchContent = async () => {
    const response = await fetch('/api/content/popular');
    const data = await response.json();
    setSections(data.sections);
  };
  fetchContent();
}, []);
```

Save feedback to backend:

```typescript
const handleContinue = async () => {
  if (feedback.length > 0) {
    await fetch('/api/preferences/feedback', {
      method: 'POST',
      body: JSON.stringify(feedback)
    });
  }
  proceedToNextScreen();
};
```

## Migration to Real Data

### Step 1: Remove Mock Data
Delete or comment out `mockContent.ts` imports

### Step 2: Add API Fetching
```typescript
useEffect(() => {
  const fetchSections = async () => {
    const res = await fetch('/api/content/sections');
    const data = await res.json();
    setSections(data);
  };
  fetchSections();
}, []);
```

### Step 3: Replace CONTENT_SECTIONS
```typescript
{sections.map((section) => (
  <ContentSection key={section.id} section={section} ... />
))}
```

### Step 4: Update Mock Exports
Keep mock data as fallback or testing fixture

## Next Steps

After completing Screen 3, the user proceeds to:

**Screen 4: Review** (`/review`)
- Summary of all onboarding choices
- Edit capability for earlier screens
- Final confirmation before recommendations

## References

- **Full Project Docs:** [../../README.md](../../README.md)
- **Screen 1 Docs:** [ONBOARDING_SCREEN1_README.md](ONBOARDING_SCREEN1_README.md)
- **Screen 2 Docs:** [ONBOARDING_SCREEN2_README.md](ONBOARDING_SCREEN2_README.md)
- **Component API:** See ContentCard.tsx and PreferencesPage.tsx
- **Design System:** [src/styles/globals.css](../src/styles/globals.css)
- **Type Definitions:** [src/types/index.ts](../src/types/index.ts)

---

**Version:** 1.0.0  
**Last Updated:** March 2026  
**Status:** Complete & Ready for Integration
