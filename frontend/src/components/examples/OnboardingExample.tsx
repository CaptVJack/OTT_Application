/**
 * Example: Onboarding Screen Component
 * 
 * Demonstrates:
 * - Using useRecommendationStore hook
 * - Updating user preferences
 * - Navigating between routes
 * - TypeScript type safety
 * - localStorage persistence
 * 
 * This component collects user preferences for:
 * - OTT services (Netflix, Prime, etc.)
 * - Favorite genres
 * - Preferred languages
 * - Content types (Movies, TV Shows, Documentaries)
 */

import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useRecommendationStore } from '@/store/recommendationStore';
import { OnboardingStep, UserPreferences } from '@/types';

const OnboardingExample: React.FC = () => {
  const navigate = useNavigate();
  
  // ========== STORE ACCESS ==========
  // Access global state and actions
  const {
    onboarding,
    updatePreferences,
    completeStep,
    goToStep,
  } = useRecommendationStore();

  // ========== LOCAL STATE ==========
  // Form state for this screen
  const [ottServices, setOttServices] = useState<string[]>(
    onboarding.userProfile?.preferences?.ottServices || []
  );
  const [genres, setGenres] = useState<string[]>(
    onboarding.userProfile?.preferences?.genres || []
  );
  const [languages, setLanguages] = useState<string[]>(
    onboarding.userProfile?.preferences?.languages || []
  );

  // ========== AVAILABLE OPTIONS ==========
  const OTT_OPTIONS = [
    'Netflix',
    'Prime Video',
    'Disney+',
    'HBO Max',
    'Hulu',
    'Apple TV+',
  ];

  const GENRE_OPTIONS = [
    'Drama',
    'Action',
    'Comedy',
    'Sci-Fi',
    'Horror',
    'Thriller',
    'Romance',
    'Animation',
  ];

  const LANGUAGE_OPTIONS = [
    'English',
    'Spanish',
    'French',
    'German',
    'Japanese',
  ];

  // ========== EVENT HANDLERS ==========

  /**
   * Toggle selection in a list
   */
  const toggleSelection = (
    item: string,
    state: string[],
    setState: (value: string[]) => void
  ) => {
    setState(
      state.includes(item)
        ? state.filter((s) => s !== item)
        : [...state, item]
    );
  };

  /**
   * Handle form submission
   * - Persist to store (which saves to localStorage)
   * - Mark step as completed
   * - Navigate to next step
   */
  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();

    // Validate
    if (ottServices.length === 0 || genres.length === 0) {
      alert('Please select at least one OTT service and one genre');
      return;
    }

    // Update store with preferences
    // This also persists to localStorage automatically
    const preferences: Partial<UserPreferences> = {
      ottServices,
      genres,
      languages,
      genreAffinities: genres.map((g) => ({ genre: g, score: 50 })),
      languagePreferences: languages,
    };

    updatePreferences(preferences);

    // Mark this step as completed
    completeStep(OnboardingStep.ONBOARDING);

    // Move to next step
    goToStep(OnboardingStep.PSYCHOMETRIC);

    // Navigate to next route
    navigate('/psychometric');
  };

  /**
   * Navigate back to previous step
   */
  const handlePrevious = () => {
    navigate('/');
  };

  // ========== RENDER ==========

  return (
    <div className="onboarding-container max-w-2xl mx-auto p-8">
      <h1 className="text-3xl font-bold mb-2">Let's Get Started</h1>
      <p className="text-gray-600 mb-8">
        Tell us about your preferences so we can find the perfect recommendations
      </p>

      <form onSubmit={handleSubmit} className="space-y-8">
        {/* ========== OTT SERVICES SECTION ========== */}
        <section>
          <h2 className="text-xl font-semibold mb-4">
            Which streaming services do you have? *
          </h2>
          <div className="grid grid-cols-2 gap-4">
            {OTT_OPTIONS.map((service) => (
              <label key={service} className="flex items-center">
                <input
                  type="checkbox"
                  checked={ottServices.includes(service)}
                  onChange={() =>
                    toggleSelection(service, ottServices, setOttServices)
                  }
                  className="w-4 h-4 mr-3"
                />
                <span>{service}</span>
              </label>
            ))}
          </div>
        </section>

        {/* ========== GENRES SECTION ========== */}
        <section>
          <h2 className="text-xl font-semibold mb-4">
            What are your favorite genres? *
          </h2>
          <div className="grid grid-cols-2 gap-4">
            {GENRE_OPTIONS.map((genre) => (
              <label key={genre} className="flex items-center">
                <input
                  type="checkbox"
                  checked={genres.includes(genre)}
                  onChange={() => toggleSelection(genre, genres, setGenres)}
                  className="w-4 h-4 mr-3"
                />
                <span>{genre}</span>
              </label>
            ))}
          </div>
        </section>

        {/* ========== LANGUAGES SECTION ========== */}
        <section>
          <h2 className="text-xl font-semibold mb-4">
            Preferred languages
          </h2>
          <div className="grid grid-cols-2 gap-4">
            {LANGUAGE_OPTIONS.map((language) => (
              <label key={language} className="flex items-center">
                <input
                  type="checkbox"
                  checked={languages.includes(language)}
                  onChange={() =>
                    toggleSelection(language, languages, setLanguages)
                  }
                  className="w-4 h-4 mr-3"
                />
                <span>{language}</span>
              </label>
            ))}
          </div>
        </section>

        {/* ========== BUTTONS ========== */}
        <div className="flex gap-4 pt-8">
          <button
            type="button"
            onClick={handlePrevious}
            className="px-6 py-3 border border-gray-300 rounded-lg hover:bg-gray-50"
          >
            Back
          </button>
          <button
            type="submit"
            className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
          >
            Next: Personality Assessment
          </button>
        </div>
      </form>

      {/* ========== PROGRESS INDICATOR ========== */}
      <div className="mt-12 text-center text-sm text-gray-500">
        Step 1 of 5 - Onboarding (will be saved automatically)
      </div>
    </div>
  );
};

export default OnboardingExample;
