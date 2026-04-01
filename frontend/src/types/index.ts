/**
 * Shared TypeScript Types
 * 
 * Core data structures for the movie recommendation system
 * Used across frontend components and API interfaces
 */

// ============================================================================
// USER & PROFILE TYPES
// ============================================================================

export interface UserProfile {
  id: string;
  email?: string;
  displayName?: string;
  authToken?: string;
  createdAt: string;
  lastUpdated: string;
  preferences: UserPreferences;
}

export interface UserPreferences {
  // Onboarding screen 1: Basic preferences
  country?: string;
  ottServices: string[];
  languages: string[];
  genres: string[];
  contentTypes: string[];

  // Onboarding screen 2: Psychometric assessment responses
  psychometricAnswers?: Record<string, string | number>;

  // Onboarding screen 3: Optional title/content refinement feedback
  titleFeedback?: Array<{
    contentId: string;
    contentTitle: string;
    contentType: string;
    feedback: 'like' | 'dislike' | 'skip';
    timestamp: string;
  }>;

  // Derived from assessment: Genre affinities and weights
  genreAffinities: GenreAffinity[];
  genreWeights: Record<string, number>;
  streamsPreference: string[];
  contentRating: ContentRating[];
  languagePreferences: string[];
}

export interface GenreAffinity {
  genre: string;
  score: number; // 0-100 scale
}

/**
 * Content rating standards (MPAA and TV ratings)
 * Used to filter recommendations based on age/appropriateness
 */
export type ContentRating =
  | 'G'      // General Audiences (MPAA)
  | 'PG'     // Parental Guidance (MPAA)
  | 'PG-13'  // Parents Strongly Cautioned (MPAA)
  | 'R'      // Restricted (MPAA)
  | 'NC-17'  // Adults Only (MPAA)
  | 'TV-Y'   // Young Children (TV)
  | 'TV-Y7'  // Children (TV)
  | 'TV-Y7-FV' // Children - Fantasy Violence (TV)
  | 'TV-14'  // 14+ (TV)
  | 'TV-MA'  // Mature Audiences (TV)
  | 'UNRATED'; // Not rated

// ============================================================================
// PSYCHOMETRIC ASSESSMENT TYPES
// ============================================================================

export interface PsychometricQuestion {
  id: string;
  question: string;
  type: 'likert' | 'multiple-choice' | 'slider' | 'matrix';
  options?: string[];
  minLabel?: string;
  maxLabel?: string;
  minValue?: number;
  maxValue?: number;
  category?: string; // e.g., 'mood', 'energy', 'social'
}

export interface PsychometricResponse {
  questionId: string;
  value: number | string;
  timestamp: string;
}

export interface AssessmentResult {
  userId: string;
  responses: PsychometricResponse[];
  discoveredGenreAffinities: GenreAffinity[];
  personalityTraits: string[]; // e.g., ['introvert', 'contemplative', 'adventurous']
  recommendedMoodTags?: string[];
}

// ============================================================================
// MOVIE/TITLE TYPES
// ============================================================================

/**
 * Complete movie metadata
 * Matches the database schema and API response format
 */
export interface Movie {
  id: string;
  title: string;
  description: string;
  year: number;
  runtime: number; // in minutes
  posterUrl: string;
  backdropUrl: string;
  genres: string[];
  rating: number; // 0.0-10.0 scale (IMDb format)
  contentRating: ContentRating;
  directors: string[];
  cast: string[];
  language: string;
  availableOn: StreamingService[];
  imdbId?: string;
  tmdbId?: string;
  moodTags?: string[]; // e.g., 'uplifting', 'dark', 'suspenseful'
  metadata: Record<string, any>;
}

export interface StreamingService {
  name: string; // e.g., 'Netflix', 'Prime Video'
  logo: string; // Logo URL
  url: string; // Deep link to title
  region: string; // e.g., 'US', 'UK'
}

// ============================================================================
// RECOMMENDATION TYPES
// ============================================================================

/**
 * Single recommendation from the algorithm
 * Includes the movie and reason it was recommended
 */
export interface Recommendation {
  id: string;
  movie: Movie;
  matchScore: number; // 0-100 scale
  explanations: RecommendationExplanation[];
  rank: number; // Position in top N
}

export interface RecommendationExplanation {
  type: 'genre-match' | 'similar-themes' | 'cast-crew' | 'rating-match' | 'trend-match' | 'mood-match';
  text: string;
  confidence: number; // 0.0-1.0 scale
}

/**
 * Complete recommendation set with history
 */
export interface RecommendationSet {
  id: string;
  userId: string;
  generatedAt: string;
  recommendations: Recommendation[];
  refinementHistory: TitleRefinement[];
}

// ============================================================================
// TITLE PREFERENCE REFINEMENT TYPES
// ============================================================================

/**
 * User feedback for title refinement
 * Used in the "refine" step where users like/dislike specific titles
 */
export interface TitleRefinement {
  id: string; // Usually the movie ID or title ID
  title: string; // Title name for display
  liked: boolean; // true = positive, false = negative feedback
  reason?: string;
  timestamp: string;
}

/**
 * Feedback after recommendations are shown
 */
export type FeedbackType = 'interested' | 'not-for-me' | 'watched-already';

export interface RecommendationFeedback {
  recommendationId: string;
  movieId: string;
  feedbackType: FeedbackType;
  timestamp: string;
  notes?: string;
}

// ============================================================================
// FORM & VALIDATION TYPES
// ============================================================================

export interface FormValidationError {
  field: string;
  message: string;
}

export interface FormValidationResult {
  isValid: boolean;
  errors: FormValidationError[];
}

// ============================================================================
// ONBOARDING FLOW TYPES
// ============================================================================

/**
 * Steps in the recommendation journey
 * Maps to routes: /onboarding → /psychometric → /refine → /review → /recommendations
 */
export enum OnboardingStep {
  WELCOME = 'welcome',
  ONBOARDING = 'onboarding',        // Collect preferences (genres, services, languages)
  PSYCHOMETRIC = 'psychometric',    // Assess mood/personality
  REFINE = 'refine',                // Get feedback on specific titles
  REVIEW = 'review',                // Review selections before generating
  RESULTS = 'results',              // Display final recommendations
}

/**
 * Complete onboarding state
 * Managed by Zustand store
 */
export interface OnboardingState {
  currentStep: OnboardingStep;
  completedSteps: OnboardingStep[];
  userProfile: Partial<UserProfile>;
  assessmentResult: Partial<AssessmentResult>;
  selectedRefinements: TitleRefinement[];
}

// ============================================================================
// API REQUEST/RESPONSE TYPES
// ============================================================================

export interface ApiResponse<T> {
  success: boolean;
  data?: T;
  error?: string;
  timestamp: string;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  pageSize: number;
  hasMore: boolean;
}
