# Onboarding Screen 5: Personalized Recommendations & Results

**Location:** `frontend/src/pages/ResultsPage.tsx`

## Overview

Screen 5 is the final destination of the onboarding journey. Users see their personalized movie and TV show recommendations with detailed explanations, filtering capabilities, and feedback mechanisms to refine future recommendations.

### Key Features

- 🎬 **Responsive Recommendation Grid**: 1-4 columns depending on viewport
- 🏷️ **Filter System**: Content type (Movies/Series/Documentaries), platform matching, mood-based sorting
- ⭐ **Match Scores**: Visual 0-100% match percentage with color-coded badges
- 💡 **Explanations**: Why each title was recommended (genre match, similar themes, cast/crew, etc.)
- 👍 **Feedback Actions**: Interested, Not for me, Watched already
- 🔄 **Refresh Button**: Generate new recommendations based on current mood
- 📊 **Statistics**: Live stats on recommendations count, average match, feedback given
- ⚠️ **State Management**: Loading, error, and empty states with clear messaging

## Component Structure

```
ResultsPage
├── Header
│   ├── Title & Description
│   ├── Step Counter (5 of 5)
│   └── Progress Bar (100%)
├── Info Banner
├── Feedback Toast (notification)
├── FilterChips Component
│   ├── Content Type Filter (All/Movies/Series/Docs)
│   └── Additional Filters (Platforms only, Mood match)
├── State-based Content
│   ├── Loading State (spinner + message)
│   ├── Error State (error message + retry button)
│   ├── Empty State (no results + refresh button)
│   └── Results Grid
│       ├── RecommendationCard components (up to 10+)
│       └── Refresh Button (bel ow grid)
├── Statistics Card (when results loaded)
│   ├── Recommendation count
│   ├── Average match score
│   ├── Feedback count
│   └── Filtered out count
├── Action Buttons
│   ├── Start Over
│   ├── Save Results
│   └── Explore More
└── Footer Info
```

## Component Dependencies

### RecommendationCard Component (`src/components/results/RecommendationCard.tsx`)

**Props:**
```typescript
interface RecommendationCardProps {
  recommendation: Recommendation;
  onFeedback: (recommendationId: string, feedbackType: FeedbackType, movieTitle: string) => void;
  onExplore?: (movieId: string) => void;
  isLoading?: boolean;
}
```

**Features:**
- Poster image with error fallback
- Match percentage badge (dynamic color: green 90+, blue 80+, yellow 70+, orange <70)
- Platform service badges (up to 2 visible, "+X more" for additional)
- Title, year, content rating, runtime
- Genre tags (up to 2 visible)
- Language indicator
- Top explanation text
- Feedback buttons: Interested (heart), Not for me, Watched already
- Hover animations and scale effects

### FilterChips Component (`src/components/results/FilterChips.tsx`)

**Props:**
```typescript
interface FilterChipsProps {
  filters: FilterState;
  onFilterChange: (filters: FilterState) => void;
  isLoading?: boolean;
}

interface FilterState {
  contentType: 'all' | 'movie' | 'series' | 'documentary';
  platformOnly: boolean;
  moodMatch: boolean;
}
```

**Features:**
- Content type toggle buttons
- Platform filter (shows only available on user's services)
- Mood match (sorts by highest match scores)
- Active/inactive visual states
- Disabled during loading

## Data Flow

### Input: User Profile from Zustand Store

```typescript
const { onboarding, completeStep } = useRecommendationStore();
const prefs = onboarding.userProfile?.preferences;
// prefs.ottServices: string[] - user's streaming subscriptions
// prefs.contentTypes: string[] - preferred content types
```

### Processing: Recommendation Fetching & Filtering

1. **Fetch Recommendations** (via `useRecommendations` hook):
   - Calls API `/api/recommendations` (mock in development)
   - Simulates 1.2s delay for UX
   - Falls back to mock data on error
   - Stores in local state: `recommendations`

2. **Apply Filters** (useMemo dependency tracking):
   ```
   filteredRecommendations = recommendations
     .filter(contentType)
     .filter(platformOnly)
     .sort(moodMatch)
   ```

3. **Render Recommendations**:
   - Grid layout: 1-4 columns based on screen size
   - Each card is a `RecommendationCard` component
   - Load state disables feedback buttons

### Output/Feedback

**User Feedback Submission**:
```typescript
onFeedback(recommendationId, feedbackType, movieTitle)
  ↓
submitRecommendationFeedback()
  ↓
POST /api/recommendations/feedback (mock: localStorage)
  ↓
Show toast message
├─ "✨ Added to watchlist" (interested)
├─ "👎 We'll adjust..." (not-for-me)
└─ "✓ Got it! Already seen" (watched-already)
```

**Refresh Recommendations**:
```typescript
handleRefreshByMood()
  ↓
refreshRecommendationsByMood()
  ↓
POST /api/recommendations/{userId}/refresh-mood
  ↓
Re-rank all recommendations by mood match
  ↓
Update UI with new order
```

## Styling & Theme

### Colors (Dark Premium Entertainment)
- **Background**: `bg-brand-darker` (#0f172a dark navy)
- **Cards**: `bg-slate-800/30` with `border-slate-700/50`
- **Accents**: Rose (#e11d48), Purple (#8b5cf6)
- **Text**: White (#f1f5f9), muted grey

### Match Score Badge Colors
```
90-100%: from-green-500 to-emerald-500   ✨ Excellent
80-89%:  from-blue-500 to-cyan-500       ⭐ Great
70-79%:  from-yellow-500 to-amber-500   👍 Good
<70%:    from-orange-500 to-red-500     📌 Okay
```

### Responsive Grid
```
Mobile (xs):   grid-cols-1  (1 column)
Tablet (md):   grid-cols-2  (2 columns)
Desktop (lg):  grid-cols-3  (3 columns)
Wide (xl):     grid-cols-4  (4 columns)
```

## Type Definitions

### Core Types

```typescript
// Recommendation object
interface Recommendation {
  id: string;
  movie: Movie;
  matchScore: number;  // 0-100
  explanations: RecommendationExplanation[];
  rank: number;
}

// Why recommended
interface RecommendationExplanation {
  type: 'genre-match' | 'similar-themes' | 'cast-crew' | 'rating-match' | 'trend-match';
  text: string;
  confidence: number;  // 0-1
}

// User feedback
type FeedbackType = 'interested' | 'not-for-me' | 'watched-already';

interface RecommendationFeedback {
  recommendationId: string;
  movieId: string;
  feedbackType: FeedbackType;
  timestamp: string;
  notes?: string;
}

// Filter state
interface FilterState {
  contentType: 'all' | 'movie' | 'series' | 'documentary';
  platformOnly: boolean;
  moodMatch: boolean;
}
```

## API Integration

### Endpoints Used

**1. Fetch Recommendations** (GET)
```
GET /api/recommendations
GET /api/recommendations/{userId}

Response:
{
  "success": true,
  "data": {
    "recommendations": Recommendation[],
    "generatedAt": "2024-01-15T12:00:00Z"
  }
}
```

**2. Submit Feedback** (POST)
```
POST /api/recommendations/feedback

Body:
{
  "recommendationId": "rec-1",
  "feedbackType": "interested",
  "timestamp": "2024-01-15T12:05:00Z"
}
```

**3. Refresh by Mood** (POST)
```
POST /api/recommendations/{userId}/refresh-mood

Response:
{
  "recommendations": Recommendation[]  // re-ranked
}
```

### Development/Mock Data

Located in `src/data/mockRecommendations.ts`:
- 10 pre-generated recommendations
- Realistic match scores (78-96%)
- Multiple explanation types
- Diverse genres and platforms
- Mock movie data with posters, ratings, cast

## Hook: useRecommendations

**Location:** `src/hooks/useRecommendations.ts`

```typescript
const {
  recommendations,     // Recommendation[]
  loading,            // boolean (fetching)
  error,              // string | null
  refetch,            // () => Promise<void>
} = useRecommendations(userId?: string);
```

**Features**:
- Auto-fetches on mount
- 1.2s simulated delay (UX polish)
- Error fallback to mock data
- Refetch function for manual refresh
- Type-safe error handling

## State Management

### Local Component State
```typescript
// Filters
const [filters, setFilters] = useState<FilterState>({
  contentType: 'all',
  platformOnly: false,
  moodMatch: false,
});

// UI State
const [isRefreshing, setIsRefreshing] = useState(false);
const [feedbackMessage, setFeedbackMessage] = useState<string | null>(null);
const [userFeedback, setUserFeedback] = useState<Map<string, FeedbackType>>(new Map());
```

### Zustand Integration
```typescript
const { onboarding, completeStep } = useRecommendationStore();

// Access user preferences
const prefs = onboarding.userProfile?.preferences;

// Complete journey
completeStep(OnboardingStep.RESULTS);
```

## User Interactions

### Filtering
1. Click filter chip (Movies, Series, etc.)
2. Grid updates via useMemo
3. Counts adjust dynamically
4. Stats card updates

### Feedback
1. User clicks action button on card
2. Feedback submitted (API call or mock)
3. Toast notification appears
4. User feedback map updated for stats

### Refresh
1. Click "🔄 Refresh based on mood"
2. Loading state activates (spinner on button)
3. API call happens (1.5s delay in mock)
4. Recommendations re-ranked
5. Toast confirms refresh
6. Grid updates with new order

### Navigation
- **Start Over**: Navigate to `/welcome`
- **Save Results**: Mark RESULTS as complete, show confirmation
- **Explore More**: Navigate to `/results` (future use)
- **Back**: Via browser back button

## Loading States

### Initial Load
- Spinner animation + "Generating your personalized recommendations..."
- Subtitle: "This may take a moment as we analyze your preferences"
- Progress still shows 100% but content is loading

### Refresh Load
- Button gets spinner + "Refreshing..." text
- Button disabled, opacity 50%
- Cards still visible, feedback buttons disabled

### Error State
- Error banner with message
- "Try Again" button triggers refetch
- Cards hidden
- Can still navigate away

### Empty State
- Large movie emoji icon
- "No recommendations found" message
- "Try adjusting your filters..." suggestion
- Refresh button to try mood-based results

## Statistics Display

Shows real-time stats when results loaded:
```
📊 Your Recommendation Stats

Recommendations: 10     (from filteredRecommendations.length)
Avg. Match:     87%    (sum of scores / count)
Feedback Given: 0      (from userFeedback.size)
Filtered Out:   0      (total - filtered count)
```

## Toast Notifications

**Duration**: 3 seconds, auto-dismiss

**Messages by Feedback Type**:
- Interested: "✨ Added "{movieTitle}" to your watchlist!"
- Not for me: "👎 We'll adjust recommendations based on this."
- Watched already: "✓ Got it! You've already seen "{movieTitle}"."

**Other Messages**:
- Refresh success: "✨ Refreshed recommendations based on your mood!"
- Error: "⚠️ Failed to save feedback. Try again."
- Results saved: "✨ Results saved! You can access them anytime."

## Testing Checklist

### Rendering
- [ ] 10 recommendation cards display in grid
- [ ] Filter chips visible and interactive
- [ ] Statistics card shows correct counts
- [ ] Progress bar at 100%
- [ ] Step counter shows "5 of 5"

### Filtering
- [ ] Content type filter works (All/Movies/Series/Docs)
- [ ] Platform filter hides unavailable titles
- [ ] Mood match sorts by highest score
- [ ] Multiple filters combine correctly
- [ ] Card count updates dynamically

### Feedback
- [ ] Interested button adds to watchlist
- [ ] Not for me marks as disliked
- [ ] Watched already marks as seen
- [ ] Toast notification appears
- [ ] Stats update without page refresh
- [ ] Feedback persists in localStorage

### Refresh
- [ ] Refresh button triggers re-ranking
- [ ] Loading state appears correctly
- [ ] Recommendations reorder by match
- [ ] Success toast shows
- [ ] All interactions work during refresh

### States
- [ ] Loading state respected on initial load
- [ ] Error state shows with retry button
- [ ] Empty state shows when no results
- [ ] All transitions smooth

### Responsive Design
- [ ] Mobile: 1-column grid, readable text
- [ ] Tablet: 2-column grid, proper spacing
- [ ] Desktop: 3-4 column grid, centered max-width
- [ ] Touch targets > 44px

### Accessibility
- [ ] Button labels clear and descriptive
- [ ] Icon-only buttons have title attributes
- [ ] Color contrast sufficient
- [ ] Keyboard navigation works
- [ ] Loading states announced

## Performance Considerations

### Optimization Strategies
- **useMemo**: Filtering logic only recalculates when deps change
- **useCallback**: Event handlers stable across renders (future optimization)
- **Grid Layout**: CSS grid handles responsive layout efficiently
- **Image Loading**: Placeholder and error states prevent layout shift

### Bundle Impact
- **RecommendationCard**: ~190 lines
- **FilterChips**: ~80 lines
- **ResultsPage**: ~320 lines (total ~600 for screen)
- **useRecommendations hook**: ~80 lines
- **Mock data**: ~380 lines

## Common Issues & Solutions

### Issue: Recommendations not loading
**Solution**: Check `useRecommendations` hook fetch logic, verify API endpoint exists or mock data loads

### Issue: Feedback not saving
**Solution**: Check browser console for API errors, verify localStorage available if using mock

### Issue: Filters not working
**Solution**: Verify `FilterState` props passed correctly, check useMemo deps array

### Issue: Platform filter shows all
**Solution**: Ensure user's `ottServices` array is populated from Screen 1, match case-insensitive

### Issue: Match badge colors wrong
**Solution**: Verify `getMatchColor()` function score thresholds (90/80/70)

## Future Enhancements

### Planned Features
- [ ] Share recommendations via link
- [ ] Save as favorites/watchlist
- [ ] Advanced filtering (rating, year, language)
- [ ] Recommendation explanations expandable
- [ ] Movie detail modal
- [ ] Sort options (by rating, year, popularity)
- [ ] Pagination for large result sets
- [ ] Streaming link integration

### Integration Points
- [ ] Connect to real movie database (TMDB, OMDB)
- [ ] Real recommendation algorithm (ML model)
- [ ] User authentication (save results to account)
- [ ] Analytics tracking (feedback events)
- [ ] Social features (share with friends)
- [ ] User history (previously rated movies)

## Related Files

### Component Dependencies
- `src/components/results/RecommendationCard.tsx` - Individual recommendation display
- `src/components/results/FilterChips.tsx` - Filter UI component

### Data & Mocks
- `src/data/mockRecommendations.ts` - Mock recommendations and helper functions
- `src/types/index.ts` - TypeScript interfaces (Recommendation, FeedbackType, etc.)

### API & Hooks
- `src/hooks/useRecommendations.ts` - Fetch and manage recommendations
- `src/services/api.ts` - API service layer (future: add real endpoints)

### Store
- `src/store/recommendationStore.ts` - Zustand state (onboarding step tracking)

### Routes
- `src/router.tsx` - `/results` route mapping

### Supporting Pages
- `src/pages/ResultsPage.tsx` - This file

## Example: Adding New Filter

```typescript
// 1. Update FilterState type
interface FilterState {
  contentType: 'all' | 'movie' | 'series' | 'documentary';
  platformOnly: boolean;
  moodMatch: boolean;
  ratingAbove?: number;  // NEW
}

// 2. Add chip to FilterChips component
<ChipButton
  active={filters.ratingAbove === 8}
  icon="⭐"
  label="8+ Rating"
  onClick={() => handleRatingFilter(8)}
/>

// 3. Add filter logic in ResultsPage useMemo
if (filters.ratingAbove) {
  filtered = filtered.filter((rec) => rec.movie.rating >= filters.ratingAbove!);
}
```

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2024-01-15 | Initial complete Screen 5 implementation with filters, feedback, refresh |

---

**Component Status**: ✅ Complete  
**Last Updated**: 2024-01-15  
**Maintainer**: CinemaMatch Dev Team
