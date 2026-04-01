/**
 * Zustand Store for Global State Management
 * 
 * Manages the complete movie recommendation journey:
 * - Onboarding flow (step tracking & completion)
 * - User profile & preferences (genres, OTT services, languages)
 * - Psychometric assessment results
 * - Title refinements (feedback on specific titles)
 * - Recommendation results
 * 
 * Features:
 * - localStorage persistence for onboarding progress (survives page refresh)
 * - Type-safe TypeScript interfaces
 * - Centralized state mutations
 * - Easy integration with React components via hooks
 * 
 * Usage:
 *   const { onboarding, updatePreferences, setRecommendations } = useRecommendationStore();
 */

import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import {
  OnboardingState,
  OnboardingStep,
  UserProfile,
  UserPreferences,
  AssessmentResult,
  TitleRefinement,
  Recommendation,
} from '@/types';

/**
 * RecommendationStore Interface
 * Defines all state and action types
 */
interface RecommendationStore {
  // ========== STATE ==========
  
  /** Current onboarding state (step, progress, user data) */
  onboarding: OnboardingState;
  
  /** Final recommendations to display to user */
  recommendations: Recommendation[];
  
  /** Loading state for async operations */
  loading: boolean;
  
  /** Error messages from failed operations */
  error: string | null;

  // ========== ONBOARDING NAVIGATION ==========
  
  /**
   * Move to a specific step in the onboarding flow
   * @param step Target OnboardingStep
   */
  goToStep: (step: OnboardingStep) => void;

  /**
   * Mark a step as completed
   * Automatically adds to completedSteps array
   * @param step Completed OnboardingStep
   */
  completeStep: (step: OnboardingStep) => void;

  // ========== USER PROFILE & PREFERENCES ==========

  /**
   * Update user profile information
   * @param profile Partial user profile (merged with existing)
   */
  updateUserProfile: (profile: Partial<UserProfile>) => void;

  /**
   * Update user preferences (genres, platforms, etc)
   * @param preferences Partial preferences (merged with existing)
   */
  updatePreferences: (preferences: Partial<UserPreferences>) => void;

  /**
   * Get current user preferences
   * @returns User preferences object
   */
  getPreferences: () => Partial<UserPreferences>;

  // ========== PSYCHOMETRIC ASSESSMENT ==========

  /**
   * Store assessment result from psychometric test
   * @param result AssessmentResult with responses and derived traits
   */
  setAssessmentResult: (result: AssessmentResult) => void;

  /**
   * Get current assessment result
   * @returns Current AssessmentResult
   */
  getAssessmentResult: () => Partial<AssessmentResult>;

  // ========== TITLE REFINEMENTS (FEEDBACK) ==========

  /**
   * Add a title refinement (user likes/dislikes a title)
   * @param refinement TitleRefinement object
   */
  addRefinement: (refinement: TitleRefinement) => void;

  /**
   * Remove a refinement by ID
   * @param refinementId ID of refinement to remove
   */
  removeRefinement: (refinementId: string) => void;

  /**
   * Get all current refinements
   * @returns Array of TitleRefinement objects
   */
  getRefinements: () => TitleRefinement[];

  /**
   * Clear all refinements
   */
  clearRefinements: () => void;

  /**
   * Check if a title has been refined
   * @param titleId Title ID to check
   * @returns true if title has a refinement
   */
  hasRefinement: (titleId: string) => boolean;

  // ========== RECOMMENDATIONS ==========

  /**
   * Set the final recommendations
   * @param recommendations Array of recommendations
   */
  setRecommendations: (recommendations: Recommendation[]) => void;

  /**
   * Get current recommendations
   * @returns Array of recommendations
   */
  getRecommendations: () => Recommendation[];

  /**
   * Clear all recommendations
   */
  clearRecommendations: () => void;

  // ========== UI STATE ==========

  /**
   * Set loading state
   * @param loading Boolean loading state
   */
  setLoading: (loading: boolean) => void;

  /**
   * Set error message
   * @param error Error message or null
   */
  setError: (error: string | null) => void;

  // ========== UTILITY ==========

  /**
   * Reset entire store to initial state
   * Clears localStorage persistence
   */
  reset: () => void;

  /**
   * Get completion percentage for onboarding
   * @returns 0-100 percentage of steps completed
   */
  getProgress: () => number;
}

/**
 * Initial state for onboarding journey
 */
const initialOnboardingState: OnboardingState = {
  currentStep: OnboardingStep.WELCOME,
  completedSteps: [],
  userProfile: {},
  assessmentResult: {},
  selectedRefinements: [],
};

/**
 * Create the Zustand store with localStorage persistence
 * 
 * Persistence config:
 * - Storage: localStorage
 * - Key prefix: 'cinema-match-'
 * - Only persists onboarding data (so refresh doesn't lose progress)
 */
export const useRecommendationStore = create<RecommendationStore>()(
  persist(
    (set, get) => ({
      // ========== INITIAL STATE ==========
      onboarding: initialOnboardingState,
      recommendations: [],
      loading: false,
      error: null,

      // ========== ONBOARDING NAVIGATION ==========
      goToStep: (step) =>
        set((state) => ({
          onboarding: {
            ...state.onboarding,
            currentStep: step,
          },
        })),

      completeStep: (step) =>
        set((state) => ({
          onboarding: {
            ...state.onboarding,
            completedSteps: [
              ...new Set([...state.onboarding.completedSteps, step]),
            ],
          },
        })),

      // ========== USER PROFILE & PREFERENCES ==========
      updateUserProfile: (profile) =>
        set((state) => ({
          onboarding: {
            ...state.onboarding,
            userProfile: {
              ...state.onboarding.userProfile,
              ...profile,
            },
          },
        })),

      updatePreferences: (preferences) =>
        set((state) => ({
          // Keep required preference collections defined for strict typings.
          onboarding: {
            ...state.onboarding,
            userProfile: {
              ...state.onboarding.userProfile,
              preferences: {
                ottServices: state.onboarding.userProfile?.preferences?.ottServices ?? [],
                languages: state.onboarding.userProfile?.preferences?.languages ?? [],
                genres: state.onboarding.userProfile?.preferences?.genres ?? [],
                contentTypes: state.onboarding.userProfile?.preferences?.contentTypes ?? [],
                genreAffinities: state.onboarding.userProfile?.preferences?.genreAffinities ?? [],
                genreWeights: state.onboarding.userProfile?.preferences?.genreWeights ?? {},
                streamsPreference: state.onboarding.userProfile?.preferences?.streamsPreference ?? [],
                contentRating: state.onboarding.userProfile?.preferences?.contentRating ?? [],
                languagePreferences: state.onboarding.userProfile?.preferences?.languagePreferences ?? [],
                ...state.onboarding.userProfile?.preferences,
                ...preferences,
              } as UserPreferences,
            },
          },
        })),

      getPreferences: () =>
        get().onboarding.userProfile?.preferences || {},

      // ========== PSYCHOMETRIC ASSESSMENT ==========
      setAssessmentResult: (result) =>
        set((state) => ({
          onboarding: {
            ...state.onboarding,
            assessmentResult: result,
          },
        })),

      getAssessmentResult: () => get().onboarding.assessmentResult,

      // ========== TITLE REFINEMENTS ==========
      addRefinement: (refinement) =>
        set((state) => ({
          onboarding: {
            ...state.onboarding,
            selectedRefinements: [
              ...state.onboarding.selectedRefinements,
              refinement,
            ],
          },
        })),

      removeRefinement: (refinementId) =>
        set((state) => ({
          onboarding: {
            ...state.onboarding,
            selectedRefinements: state.onboarding.selectedRefinements.filter(
              (r) => r.id !== refinementId
            ),
          },
        })),

      getRefinements: () => get().onboarding.selectedRefinements,

      clearRefinements: () =>
        set((state) => ({
          onboarding: {
            ...state.onboarding,
            selectedRefinements: [],
          },
        })),

      hasRefinement: (titleId) => {
        const refinements = get().onboarding.selectedRefinements;
        return refinements.some((r) => r.id === titleId);
      },

      // ========== RECOMMENDATIONS ==========
      setRecommendations: (recommendations) => set({ recommendations }),

      getRecommendations: () => get().recommendations,

      clearRecommendations: () => set({ recommendations: [] }),

      // ========== UI STATE ==========
      setLoading: (loading) => set({ loading }),

      setError: (error) => set({ error }),

      // ========== UTILITY ==========
      reset: () =>
        set({
          onboarding: initialOnboardingState,
          recommendations: [],
          loading: false,
          error: null,
        }),

      getProgress: () => {
        const total = Object.values(OnboardingStep).length;
        const completed = get().onboarding.completedSteps.length;
        return Math.round((completed / total) * 100);
      },
    }),
    {
      name: 'cinema-match-store', // localStorage key prefix
      partialize: (state) => ({
        onboarding: state.onboarding, // Only persist onboarding data
      }),
    }
  )
);
