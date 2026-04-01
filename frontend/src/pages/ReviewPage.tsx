/**
 * Onboarding Screen 4: Review & Confirm
 *
 * Final review screen before generating recommendations.
 * Shows all collected user data across 7 sections:
 * - Country
 * - OTT subscriptions
 * - Languages
 * - Genres
 * - Content type
 * - Psychometric answers
 * - Title preference feedback
 *
 * User can edit any section or proceed to generate recommendations.
 *
 * Features:
 * - Grouped summary cards
 * - Edit buttons route to source screens
 * - Loading state during API call
 * - Progress indicator (Step 4 of 5)
 * - API call to create user profile
 */

import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useRecommendationStore } from '@/store/recommendationStore';
import { OnboardingStep } from '@/types';
import { SummarySection } from '@/components/summary/SummarySection';
import { PSYCHOMETRIC_QUESTIONS } from '@/data/psychometricQuestions';

export default function ReviewPage() {
  const navigate = useNavigate();
  const {
    onboarding,
    completeStep,
    goToStep,
    updateUserProfile,
  } = useRecommendationStore();

  const [submitError, setSubmitError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const prefs = onboarding.userProfile?.preferences;
  const psychometricAnswers = prefs?.psychometricAnswers || {};
  const titleFeedback = prefs?.titleFeedback || [];

  // Format psychometric answers for display
  const getPsychometricSummary = () => {
    const answered = Object.keys(psychometricAnswers).length;
    const answeredDetails = PSYCHOMETRIC_QUESTIONS.filter((q) =>
      psychometricAnswers.hasOwnProperty(q.id)
    ).map((q) => {
      const answerId = psychometricAnswers[q.id];
      const answer = q.answers.find((a) => a.id === answerId);
      return `${q.id.replace(/-/g, ' ')}: ${answer?.label || 'Unknown'}`;
    });
    return { count: answered, details: answeredDetails };
  };

  // Format content feedback
  const getContentFeedbackSummary = () => {
    const likes = titleFeedback.filter((f) => f.feedback === 'like').length;
    const dislikes = titleFeedback.filter((f) => f.feedback === 'dislike').length;
    const skips = titleFeedback.filter((f) => f.feedback === 'skip').length;

    return {
      likes,
      dislikes,
      skips,
    };
  };

  const psychoSummary = getPsychometricSummary();
  const feedbackSummary = getContentFeedbackSummary();

  // Handle edit navigation
  const handleEditLocation = () => {
    goToStep(OnboardingStep.ONBOARDING);
    navigate('/onboarding');
  };

  const handleEditAssessment = () => {
    goToStep(OnboardingStep.PSYCHOMETRIC);
    navigate('/psychometric');
  };

  const handleEditPreferences = () => {
    goToStep(OnboardingStep.REFINE);
    navigate('/refine');
  };

  // Submit profile and generate recommendations
  const handleGenerateRecommendations = async () => {
    setIsSubmitting(true);
    setSubmitError(null);

    try {
      // Construct profile data
      const profileData = {
        userId: onboarding.userProfile?.id,
        email: onboarding.userProfile?.email,
        preferences: {
          country: prefs?.country,
          ottServices: prefs?.ottServices || [],
          languages: prefs?.languages || [],
          genres: prefs?.genres || [],
          contentTypes: prefs?.contentTypes || [],
          psychometricAnswers: psychometricAnswers,
          titleFeedback: titleFeedback,
        },
        // Include other profile data as needed
        createdAt: new Date().toISOString(),
      };

      console.log('Submitting profile:', profileData);

      // Make API call to create profile
      const response = await fetch('/api/users/profile', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(profileData),
      });

      if (!response.ok) {
        throw new Error(`Profile creation failed: ${response.statusText}`);
      }

      const result = await response.json();
      console.log('Profile created:', result);

      // Persist the backend-assigned userId so the results page can fetch recommendations
      const returnedId = result.userId || result.data?.id;
      if (returnedId) {
        updateUserProfile({ id: returnedId });
      }

      // Mark review complete and proceed
      completeStep(OnboardingStep.REVIEW);
      goToStep(OnboardingStep.RESULTS);

      // Navigate to results screen
      navigate('/recommendations');
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Failed to generate recommendations';
      setSubmitError(message);
      console.error('Error:', message);
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen cinematic-page p-4 md:p-8">
      <div className="max-w-5xl mx-auto space-y-8">
        {/* Header */}
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="section-title">Review Your Choices</h1>
              <p className="text-sm text-brand-text-muted mt-2">
                Please verify everything before we generate your recommendations
              </p>
            </div>
            <div className="text-sm font-semibold text-brand-text-muted text-right">
              Step 4 of 5
              <br />
              <span className="text-xs text-brand-text-muted/70">Review & Confirm</span>
            </div>
          </div>

          {/* Progress Bar */}
          <div className="space-y-2">
            <div className="w-full bg-slate-700/30 rounded-full h-2">
              <div
                className="bg-gradient-to-r from-brand-accent to-brand-secondary h-2 rounded-full transition-all duration-300"
                style={{ width: `${(4 / 5) * 100}%` }}
              />
            </div>
            <p className="text-xs text-brand-text-muted/70">Almost there! One more step after this.</p>
          </div>
        </div>

        {/* Info Banner */}
        <div className="bg-brand-secondary/10 border border-brand-secondary/30 rounded-lg p-4 space-y-2">
          <p className="text-sm font-medium text-brand-text">✨ Ready to generate your personalized recommendations?</p>
          <p className="text-xs text-brand-text-muted">
            Review your information below. Click Edit on any section to change answers, or click the button below to
            generate your recommendations.
          </p>
        </div>

        {/* Error Messages */}
        {submitError && (
          <div className="bg-red-500/15 border border-red-500/50 rounded-lg p-4 space-y-2">
            <p className="text-sm font-semibold text-red-400">⚠️ Error Creating Profile</p>
            <p className="text-xs text-red-400/80">{submitError}</p>
          </div>
        )}

        {/* Summary Sections */}
        <div className="space-y-6">
          {/* Section 1: Location */}
          <SummarySection
            title="Your Location"
            description="Where you're watching from"
            values={prefs?.country ? [prefs.country] : null}
            onEdit={handleEditLocation}
            icon="🌍"
            isEmpty={!prefs?.country}
          />

          {/* Section 2: OTT Services */}
          <SummarySection
            title="Streaming Services"
            description="Where you watch content"
            values={prefs?.ottServices && prefs.ottServices.length > 0 ? prefs.ottServices : null}
            onEdit={handleEditLocation}
            icon="📺"
            isEmpty={!prefs?.ottServices || prefs.ottServices.length === 0}
          />

          {/* Section 3: Languages */}
          <SummarySection
            title="Preferred Languages"
            description="Languages you enjoy watching"
            values={prefs?.languages && prefs.languages.length > 0 ? prefs.languages : null}
            onEdit={handleEditLocation}
            icon="🌐"
            isEmpty={!prefs?.languages || prefs.languages.length === 0}
          />

          {/* Section 4: Genres */}
          <SummarySection
            title="Favorite Genres"
            description="Content types you love"
            values={prefs?.genres && prefs.genres.length > 0 ? prefs.genres : null}
            onEdit={handleEditLocation}
            icon="🎬"
            isEmpty={!prefs?.genres || prefs.genres.length === 0}
          />

          {/* Section 5: Content Type */}
          <SummarySection
            title="Content Type"
            description="Movies, series, documentaries, etc."
            values={prefs?.contentTypes && prefs.contentTypes.length > 0 ? prefs.contentTypes : null}
            onEdit={handleEditLocation}
            icon="🎥"
            isEmpty={!prefs?.contentTypes || prefs.contentTypes.length === 0}
          />

          {/* Section 6: Psychometric Assessment */}
          <SummarySection
            title="Your Vibe"
            description="Psychometric assessment results"
            values={
              psychoSummary.count > 0
                ? psychoSummary.details
                : []
            }
            onEdit={handleEditAssessment}
            icon="✨"
            isEmpty={psychoSummary.count === 0}
            customRender={
              psychoSummary.count > 0 ? (
                <div className="space-y-2">
                  {psychoSummary.details.map((detail, idx) => (
                    <div key={idx} className="flex items-start gap-3 bg-slate-700/20 rounded p-3">
                      <span className="text-brand-accent font-medium text-sm">✓</span>
                      <div className="flex-1">
                        <p className="text-sm text-brand-text capitalize">{detail}</p>
                      </div>
                    </div>
                  ))}
                  <p className="text-xs text-brand-text-muted pt-2">
                    {psychoSummary.count} of 5 questions answered
                  </p>
                </div>
              ) : undefined
            }
          />

          {/* Section 7: Content Feedback */}
          <SummarySection
            title="Content Feedback"
            description="Your feedback on titles and directors"
            values={null}
            onEdit={handleEditPreferences}
            icon="👍"
            customRender={
              <div className="grid grid-cols-3 gap-3">
                <div className="bg-brand-accent/10 rounded p-3 text-center">
                  <p className="text-2xl font-bold text-brand-accent">❤️</p>
                  <p className="text-xs text-brand-text-muted mt-1">Likes</p>
                  <p className="text-sm font-semibold text-brand-text">{feedbackSummary.likes}</p>
                </div>
                <div className="bg-red-500/10 rounded p-3 text-center">
                  <p className="text-2xl font-bold text-red-400">👎</p>
                  <p className="text-xs text-brand-text-muted mt-1">Dislikes</p>
                  <p className="text-sm font-semibold text-brand-text">{feedbackSummary.dislikes}</p>
                </div>
                <div className="bg-slate-700/20 rounded p-3 text-center">
                  <p className="text-2xl font-bold text-slate-400">⏭️</p>
                  <p className="text-xs text-brand-text-muted mt-1">Skipped</p>
                  <p className="text-sm font-semibold text-brand-text">{feedbackSummary.skips}</p>
                </div>
              </div>
            }
            isEmpty={!feedbackSummary.likes && !feedbackSummary.dislikes && !feedbackSummary.skips}
          />
        </div>

        {/* Data Summary */}
        <div className="bg-slate-700/20 border border-slate-700/30 rounded-lg p-4 space-y-3">
          <div className="flex items-center gap-2">
            <span className="text-lg">📊</span>
            <p className="text-sm font-semibold text-brand-text">Your Profile Summary</p>
          </div>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div className="text-center">
              <p className="text-2xl font-bold text-brand-accent">1</p>
              <p className="text-xs text-brand-text-muted">Location</p>
            </div>
            <div className="text-center">
              <p className="text-2xl font-bold text-brand-accent">{prefs?.ottServices?.length || 0}</p>
              <p className="text-xs text-brand-text-muted">Services</p>
            </div>
            <div className="text-center">
              <p className="text-2xl font-bold text-brand-accent">{prefs?.languages?.length || 0}</p>
              <p className="text-xs text-brand-text-muted">Languages</p>
            </div>
            <div className="text-center">
              <p className="text-2xl font-bold text-brand-accent">{psychoSummary.count}</p>
              <p className="text-xs text-brand-text-muted">Questions</p>
            </div>
          </div>
        </div>

        {/* Action Buttons */}
        <div className="flex gap-4 flex-wrap sticky bottom-8">
          <button
            onClick={() => navigate(-1)}
            disabled={isSubmitting}
            className="flex-1 min-w-[120px] btn-ghost disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Back
          </button>

          <button
            onClick={handleGenerateRecommendations}
            disabled={isSubmitting}
            className={`flex-1 min-w-[140px] font-semibold text-white py-3 rounded-lg transition-all duration-200 flex items-center justify-center gap-2 ${
              isSubmitting
                ? 'bg-slate-600 cursor-not-allowed opacity-50'
                : 'bg-gradient-to-r from-brand-accent to-brand-secondary hover:shadow-lg hover:shadow-brand-accent/50'
            }`}
          >
            {isSubmitting && (
              <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
            )}
            {isSubmitting ? 'Generating...' : '✨ Generate My Recommendations'}
          </button>
        </div>

        {/* Help Text */}
        <p className="text-xs text-center text-brand-text-muted/70">
          💡 Feel free to edit any section above before proceeding. Your data helps us create personalized recommendations.
        </p>
      </div>
    </div>
  );
}
