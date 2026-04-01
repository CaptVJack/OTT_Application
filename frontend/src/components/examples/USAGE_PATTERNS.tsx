/**
 * Quick Reference: Router & Store Usage Patterns
 * 
 * Copy-paste ready patterns for common tasks
 */

// ============================================================================
// 1. BASIC SETUP IN A COMPONENT
// ============================================================================

import React from 'react';
import { useNavigate } from 'react-router-dom';
import { useRecommendationStore } from '@/store/recommendationStore';
import { OnboardingStep } from '@/types';

const MyComponent: React.FC = () => {
  const navigate = useNavigate();
  const store = useRecommendationStore();

  // Access specific store methods
  const {
    onboarding,
    updatePreferences,
    completeStep,
    goToStep,
    loading,
    error,
  } = useRecommendationStore();

  return <div>{/* Component content */}</div>;
};

// ============================================================================
// 2. UPDATE PREFERENCES (Screen 1: Onboarding)
// ============================================================================

const updateUserPrefs = () => {
  const { updatePreferences, completeStep, goToStep } = useRecommendationStore();

  const preferences = {
    ottServices: ['Netflix', 'Prime Video'],
    genres: ['Drama', 'Sci-Fi'],
    languages: ['English'],
  };

  // Update store (auto-persists to localStorage)
  updatePreferences(preferences);

  // Mark step complete
  completeStep(OnboardingStep.ONBOARDING);

  // Update current step
  goToStep(OnboardingStep.PSYCHOMETRIC);
};

// ============================================================================
// 3. STORE ASSESSMENT RESULT (Screen 2: Psychometric)
// ============================================================================

const storeAssessment = () => {
  const { setAssessmentResult, completeStep } = useRecommendationStore();

  const result = {
    userId: 'user123',
    responses: [
      { questionId: 'energy', value: 7, timestamp: new Date().toISOString() },
      { questionId: 'mood', value: 8, timestamp: new Date().toISOString() },
    ],
    discoveredGenreAffinities: [
      { genre: 'Drama', score: 85 },
      { genre: 'Comedy', score: 70 },
    ],
    personalityTraits: ['optimistic', 'introvert'],
  };

  setAssessmentResult(result);
  completeStep(OnboardingStep.PSYCHOMETRIC);
};

// ============================================================================
// 4. GET CURRENT STATE
// ============================================================================

const readCurrentState = () => {
  const {
    onboarding,
    getPreferences,
    getAssessmentResult,
    getRefinements,
    getRecommendations,
    getProgress,
  } = useRecommendationStore();

  // Current step
  console.log(onboarding.currentStep);  // 'onboarding' | 'psychometric' | etc.

  // Get preferences
  const prefs = getPreferences();
  console.log(prefs.ottServices);  // ['Netflix', ...]

  // Get assessment
  const assessment = getAssessmentResult();
  console.log(assessment.personalityTraits);

  // Get refinements
  const refinements = getRefinements();
  console.log(refinements.length);

  // Get recommendations
  const recommendations = getRecommendations();
  console.log(recommendations[0].movie.title);

  // Get progress
  const progress = getProgress();  // 0-100
  console.log(progress);
};

// ============================================================================
// 5. ADD/REMOVE TITLE FEEDBACK (Screen 3: Refine)
// ============================================================================

const titleFeedback = () => {
  const { addRefinement, removeRefinement, hasRefinement } = useRecommendationStore();

  // User likes a title
  addRefinement({
    id: 'movie-123',
    title: 'The Shawshank Redemption',
    liked: true,
    reason: 'Great acting and story',
    timestamp: new Date().toISOString(),
  });

  // User dislikes a title
  addRefinement({
    id: 'movie-456',
    title: 'Horror Film',
    liked: false,
    timestamp: new Date().toISOString(),
  });

  // Check if title has feedback
  if (hasRefinement('movie-123')) {
    console.log('Already rated this title');
  }

  // Remove feedback
  removeRefinement('movie-123');
};

// ============================================================================
// 6. DISPLAY RECOMMENDATIONS (Screen 5: Results)
// ============================================================================

const displayRecommendations = () => {
  const {
    recommendations,
    loading,
    error,
    setRecommendations,
    clearRecommendations,
  } = useRecommendationStore();

  // Option 1: Set recommendations after fetching
  const handleFetchRecommendations = async () => {
    try {
      const response = await fetch('/api/recommendations', {
        method: 'POST',
        body: JSON.stringify({ /* data */ }),
      });
      const data = await response.json();
      setRecommendations(data);  // Update store
    } catch (err) {
      console.error(err);
    }
  };

  // Option 2: Display from store
  return (
    <div>
      {loading && <div>Loading...</div>}
      {error && <div>Error: {error}</div>}
      {recommendations.map((rec) => (
        <div key={rec.id}>
          <h3>{rec.movie.title}</h3>
          <p>Match: {rec.matchScore}%</p>
        </div>
      ))}
      <button onClick={() => clearRecommendations()}>Clear</button>
    </div>
  );
};

// ============================================================================
// 7. NAVIGATION PATTERNS
// ============================================================================

const navigationPatterns = () => {
  const navigate = useNavigate();
  const { completeStep, goToStep } = useRecommendationStore();

  // Pattern: Update → Mark Complete → Navigate
  const goToNextStep = () => {
    // 1. Update store
    updatePreferences(/* data */);

    // 2. Mark current step complete
    completeStep(OnboardingStep.ONBOARDING);

    // 3. Update UI state
    goToStep(OnboardingStep.PSYCHOMETRIC);

    // 4. Navigate to route
    navigate('/psychometric');
  };

  // Pattern: Conditional Navigation
  const proceedIfValid = () => {
    const prefs = getPreferences();
    if (!prefs.ottServices?.length) {
      alert('Please select a streaming service');
      return;
    }
    navigate('/psychometric');
  };

  // Pattern: Go Back
  const goBack = () => {
    navigate(-1);  // Go to previous page
  };

  // Pattern: Start Over
  const startOver = () => {
    reset();  // Clear store
    navigate('/onboarding');
  };
};

// ============================================================================
// 8. ERROR HANDLING
// ============================================================================

const errorHandling = () => {
  const { setError, setLoading, error } = useRecommendationStore();

  const handleApiCall = async () => {
    setLoading(true);
    setError(null);

    try {
      const response = await fetch('/api/recommendations');
      if (!response.ok) throw new Error('API error');
      const data = await response.json();
      // Success
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unknown error');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      {error && <div className="error">{error}</div>}
      <button onClick={handleApiCall}>Fetch</button>
    </div>
  );
};

// ============================================================================
// 9. FORM SUBMISSION PATTERN
// ============================================================================

interface FormData {
  ottServices: string[];
  genres: string[];
  languages: string[];
}

const handleFormSubmit = (formData: FormData) => {
  const {
    updatePreferences,
    completeStep,
    goToStep,
  } = useRecommendationStore();
  const navigate = useNavigate();

  // Validate
  if (!formData.ottServices.length) {
    alert('Select at least one service');
    return;
  }

  // Update store
  updatePreferences(formData);

  // Mark step
  completeStep(OnboardingStep.ONBOARDING);
  goToStep(OnboardingStep.PSYCHOMETRIC);

  // Navigate
  navigate('/psychometric');
};

// ============================================================================
// 10. DISPLAY COMPONENT WITH STORE DATA
// ============================================================================

const DisplayComponent = () => {
  const { recommendations, loading, error } = useRecommendationStore();

  if (loading) return <div>Loading recommendations...</div>;
  if (error) return <div>Error: {error}</div>;
  if (!recommendations.length) return <div>No recommendations yet</div>;

  return (
    <div>
      <h1>{recommendations.length} Recommendations</h1>
      {recommendations.map((rec) => (
        <div key={rec.id} className="recommendation-card">
          <h2>{rec.movie.title}</h2>
          <p>Match Score: {rec.matchScore}%</p>
          <p>Rank: #{rec.rank}</p>
          <div>
            {rec.movie.genres.join(', ')}
          </div>
          <div>
            <h3>Why recommended:</h3>
            <ul>
              {rec.explanations.map((exp, idx) => (
                <li key={idx}>{exp.text}</li>
              ))}
            </ul>
          </div>
          <div>
            {rec.movie.availableOn.map((service) => (
              <button key={service.name} onClick={() => window.open(service.url)}>
                Watch on {service.name}
              </button>
            ))}
          </div>
        </div>
      ))}
    </div>
  );
};

// ============================================================================
// 11. PROGRESS TRACKING
// ============================================================================

const ProgressDisplay = () => {
  const { getProgress, onboarding } = useRecommendationStore();
  const progress = getProgress();

  return (
    <div>
      <div className="progress-bar">
        <div style={{ width: `${progress}%` }}></div>
      </div>
      <p>{progress}% Complete</p>
      <p>Current Step: {onboarding.currentStep}</p>
      <p>Completed: {onboarding.completedSteps.length} steps</p>
    </div>
  );
};

// ============================================================================
// 12. RESET/CLEAR PATTERNS
// ============================================================================

const resetPatterns = () => {
  const {
    reset,
    clearRefinements,
    clearRecommendations,
  } = useRecommendationStore();

  // Clear everything (start fresh)
  const handleStartOver = () => {
    reset();  // Clears all state
    navigate('/onboarding');
  };

  // Clear only refinements
  const handleClearFeedback = () => {
    clearRefinements();
  };

  // Clear only recommendations
  const handleNewSearch = () => {
    clearRecommendations();
  };
};

// ============================================================================
// 13. CUSTOM HOOK FOR STEP NAVIGATION
// ============================================================================

import { useCallback } from 'react';

/**
 * Custom hook for navigating through onboarding steps
 */
const useOnboardingNavigation = () => {
  const navigate = useNavigate();
  const { completeStep, goToStep } = useRecommendationStore();

  const moveToStep = useCallback(
    (targetStep: OnboardingStep) => {
      completeStep(targetStep);
      goToStep(targetStep);

      // Map step to route
      const stepToRoute: Record<OnboardingStep, string> = {
        [OnboardingStep.WELCOME]: '/',
        [OnboardingStep.ONBOARDING]: '/onboarding',
        [OnboardingStep.PSYCHOMETRIC]: '/psychometric',
        [OnboardingStep.REFINE]: '/refine',
        [OnboardingStep.REVIEW]: '/review',
        [OnboardingStep.RESULTS]: '/recommendations',
      };

      navigate(stepToRoute[targetStep]);
    },
    [navigate, completeStep, goToStep]
  );

  return { moveToStep };
};

// Usage
const ExampleWithHook = () => {
  const { moveToStep } = useOnboardingNavigation();

  return (
    <button onClick={() => moveToStep(OnboardingStep.PSYCHOMETRIC)}>
      Go to Assessment
    </button>
  );
};

// ============================================================================
// 14. COMPLETE FLOW EXAMPLE
// ============================================================================

/**
 * Full journey through onboarding
 */
const completeJourneyExample = async () => {
  const store = useRecommendationStore();
  const navigate = useNavigate();

  // Step 1: Collect preferences
  navigate('/onboarding');
  store.updatePreferences({
    ottServices: ['Netflix'],
    genres: ['Drama'],
    languages: ['English'],
  });

  // Step 2: Assess personality
  navigate('/psychometric');
  store.setAssessmentResult({
    userId: 'user123',
    responses: [/* ... */],
    discoveredGenreAffinities: [{ genre: 'Drama', score: 85 }],
    personalityTraits: ['contemplative'],
  });

  // Step 3: Refine with title feedback
  navigate('/refine');
  store.addRefinement({
    id: 'movie-1',
    title: 'Example Movie',
    liked: true,
    timestamp: new Date().toISOString(),
  });

  // Step 4: Review
  navigate('/review');

  // Step 5: Get recommendations
  const prefs = store.getPreferences();
  const assessment = store.getAssessmentResult();
  const refinements = store.getRefinements();

  const response = await fetch('/api/recommendations', {
    method: 'POST',
    body: JSON.stringify({ prefs, assessment, refinements }),
  });

  const recommendations = await response.json();
  store.setRecommendations(recommendations);

  // Step 6: Display results
  navigate('/recommendations');
};

// ============================================================================
// Export for use in components
// ============================================================================

export {
  updateUserPrefs,
  storeAssessment,
  readCurrentState,
  titleFeedback,
  displayRecommendations,
  navigationPatterns,
  errorHandling,
  handleFormSubmit,
  DisplayComponent,
  ProgressDisplay,
  resetPatterns,
  useOnboardingNavigation,
  completeJourneyExample,
};
