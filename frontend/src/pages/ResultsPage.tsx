/**
 * Onboarding Screen 5: Results & Recommendations
 *
 * Displays personalized recommendations with:
 * - Filter capabilities (content type, platforms, mood)
 * - Recommendation cards with match scores and explanations
 * - Feedback actions (interested, not for me, watched already)
 * - Refresh based on mood button
 * - Loading, empty, and error states
 *
 * Features:
 * - Responsive grid layout
 * - Smooth animations and transitions
 * - API integration ready
 * - Local feedback tracking
 */

import { useState, useMemo, useEffect, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { useRecommendationStore } from '@/store/recommendationStore';
import { OnboardingStep, FeedbackType } from '@/types';
import { RecommendationCard } from '@/components/results/RecommendationCard';
import { FilterChips, FilterState } from '@/components/results/FilterChips';
import { useRecommendations, submitRecommendationFeedback, refreshRecommendationsByMood } from '@/hooks/useRecommendations';

interface FeedbackHistoryEntry {
  id: string;
  title_id: string;
  title_name?: string | null;
  recommendation_id?: string;
  feedback_type: string;
  notes?: string;
  timestamp: string;
}

interface PersonalizationWeights {
  matchWeight: number;
  languageWeight: number;
  genreWeight: number;
  discoveryWeight: number;
}

const mapBackendFeedback = (feedbackType: string): FeedbackType => {
  if (feedbackType === 'not_interested') return 'not-for-me';
  if (feedbackType === 'already_watched') return 'watched-already';
  return 'interested';
};

export default function ResultsPage() {
  const navigate = useNavigate();
  const { onboarding, completeStep } = useRecommendationStore();
  const userId = onboarding.userProfile?.id;
  const { recommendations, loading, error, refetch, fetchMore } = useRecommendations(userId);

  // Local state
  const [filters, setFilters] = useState<FilterState>({
    contentType: 'all',
    platformOnly: false,
    moodMatch: false,
  });
  const [isRefreshing, setIsRefreshing] = useState(false);
  const [isLoadingMore, setIsLoadingMore] = useState(false);
  const [feedbackMessage, setFeedbackMessage] = useState<string | null>(null);
  const [userFeedback, setUserFeedback] = useState<Map<string, FeedbackType>>(new Map());
  const [feedbackHistory, setFeedbackHistory] = useState<FeedbackHistoryEntry[]>([]);
  const [weights, setWeights] = useState<PersonalizationWeights>({
    matchWeight: 40,
    languageWeight: 25,
    genreWeight: 25,
    discoveryWeight: 10,
  });

  const prefs = onboarding.userProfile?.preferences;
  const selectedLanguages = (prefs?.languages || []).filter((item) => item.trim().length > 0);

  const loadFeedbackHistory = useCallback(async () => {
    if (!userId) {
      return;
    }

    try {
      const response = await fetch(`/api/feedback/${userId}/history?limit=12`);
      if (!response.ok) {
        return;
      }

      const payload = await response.json();
      const items = payload?.data?.feedback || [];
      setFeedbackHistory(items);
    } catch (historyError) {
      console.error('Error loading feedback history:', historyError);
    }
  }, [userId]);

  useEffect(() => {
    loadFeedbackHistory();
  }, [loadFeedbackHistory]);

  const feedbackByTitleId = useMemo(() => {
    const historyMap = new Map<string, FeedbackType>();
    feedbackHistory.forEach((entry) => {
      historyMap.set(entry.title_id, mapBackendFeedback(entry.feedback_type));
    });
    userFeedback.forEach((feedbackType, titleId) => {
      historyMap.set(titleId, feedbackType);
    });
    return historyMap;
  }, [feedbackHistory, userFeedback]);

  const feedbackStats = useMemo(() => {
    const values = Array.from(feedbackByTitleId.values());
    return {
      interested: values.filter((value) => value === 'interested').length,
      notForMe: values.filter((value) => value === 'not-for-me').length,
      watched: values.filter((value) => value === 'watched-already').length,
    };
  }, [feedbackByTitleId]);

  const recommendationTitleMap = useMemo(() => {
    const map = new Map<string, string>();
    recommendations.forEach((rec) => {
      if (rec.id && rec.movie?.title) {
        map.set(rec.id, rec.movie.title);
      }
    });
    return map;
  }, [recommendations]);

  const getHistoryDisplayTitle = useCallback(
    (entry: FeedbackHistoryEntry) => {
      if (entry.title_name && entry.title_name.trim()) {
        return entry.title_name.trim();
      }

      const titleId = entry.title_id;
      const mappedTitle = recommendationTitleMap.get(titleId);
      if (mappedTitle) {
        return mappedTitle;
      }

      // Never show raw IMDb IDs in the UI.
      const normalized = (titleId || '').trim();
      if (/^imdb\s*tt\d+$/i.test(normalized) || /^tt\d+$/i.test(normalized)) {
        return 'Title unavailable';
      }

      if (normalized.startsWith('mov-')) {
        return normalized.replace(/^mov-/, '').replace(/-/g, ' ');
      }

      return normalized ? 'Title unavailable' : 'Untitled recommendation';
    },
    [recommendationTitleMap]
  );

  // Filter and sort recommendations
  const filteredRecommendations = useMemo(() => {
    let filtered = [...recommendations];

    const preferredLanguages = (prefs?.languages || []).map((item) => item.toLowerCase());
    const preferredGenres = (prefs?.genres || []).map((item) => item.toLowerCase());

    const scoreRecommendation = (rec: typeof recommendations[number]) => {
      const movieLanguage = (rec.movie.language || '').toLowerCase();
      const languageFit = preferredLanguages.length > 0
        ? (preferredLanguages.includes(movieLanguage) ? 100 : 30)
        : 60;

      const normalizedGenres = rec.movie.genres.map((genre) => genre.toLowerCase());
      const overlap = normalizedGenres.filter((genre) => preferredGenres.includes(genre)).length;
      const genreFit = preferredGenres.length > 0
        ? Math.min(100, Math.round((overlap / Math.max(1, preferredGenres.length)) * 100))
        : 60;

      const discoveryScore = 100 - Math.min(100, genreFit);

      const weighted = (
        rec.matchScore * weights.matchWeight +
        languageFit * weights.languageWeight +
        genreFit * weights.genreWeight +
        discoveryScore * weights.discoveryWeight
      ) / 100;

      return Math.round(weighted);
    };

    if (preferredLanguages.length > 0) {
      filtered = filtered.filter((rec) =>
        preferredLanguages.includes((rec.movie.language || '').toLowerCase())
      );
    }

    // Content type filter
    if (filters.contentType !== 'all') {
      filtered = filtered.filter((rec) => {
        const hasGenre = (genre: string) => rec.movie.genres.includes(genre);
        if (filters.contentType === 'series') return hasGenre('Series');
        if (filters.contentType === 'documentary') return hasGenre('Documentary');
        if (filters.contentType === 'movie') return !hasGenre('Series') && !hasGenre('Documentary');
        return true;
      });
    }

    // Platform filter
    if (filters.platformOnly && prefs?.ottServices && prefs.ottServices.length > 0) {
      filtered = filtered.filter((rec) =>
        rec.movie.availableOn.some((service) =>
          prefs.ottServices.some(
            (platform: string) => platform.toLowerCase() === service.name.toLowerCase()
          )
        )
      );
    }

    // Mood match filter - sort by match score if enabled
    if (filters.moodMatch) {
      filtered = filtered.sort((a, b) => b.matchScore - a.matchScore);
    }

    filtered = filtered
      .map((rec) => ({ rec, score: scoreRecommendation(rec) }))
      .sort((a, b) => b.score - a.score)
      .map((item) => item.rec);

    return filtered;
  }, [recommendations, filters, prefs, weights]);

  const setWeight = (key: keyof PersonalizationWeights, value: number) => {
    setWeights((current) => {
      const next = { ...current, [key]: value };
      const total = next.matchWeight + next.languageWeight + next.genreWeight + next.discoveryWeight;

      if (total === 100) {
        return next;
      }

      const delta = 100 - total;
      const adjustable: Array<keyof PersonalizationWeights> = (
        ['matchWeight', 'languageWeight', 'genreWeight', 'discoveryWeight'] as Array<keyof PersonalizationWeights>
      ).filter((item) => item !== key);

      const perItemDelta = Math.trunc(delta / adjustable.length);
      const remainder = delta - perItemDelta * adjustable.length;

      adjustable.forEach((item, index) => {
        const bump = perItemDelta + (index === 0 ? remainder : 0);
        next[item] = Math.max(0, Math.min(100, next[item] + bump));
      });

      return next;
    });
  };

  // Mark step complete when recommendations are loaded
  useEffect(() => {
    if (recommendations.length > 0) {
      console.log('✓ Recommendations loaded:', recommendations.length);
      completeStep(OnboardingStep.RESULTS);
    }
  }, [recommendations, completeStep]);

  // Handle feedback
  const handleFeedback = async (recommendationId: string, feedbackType: FeedbackType, movieTitle: string) => {
    try {
      const rec = recommendations.find((r) => r.id === recommendationId);
      const titleId = rec?.movie.id || recommendationId;

      await submitRecommendationFeedback(userId, recommendationId, titleId, feedbackType, movieTitle);

      // Update local tracking
      setUserFeedback((prev: Map<string, FeedbackType>) => new Map(prev).set(titleId, feedbackType));
      await loadFeedbackHistory();

      // Show feedback message
      const messages: Record<FeedbackType, string> = {
        'interested': `✨ Added "${movieTitle}" to your watchlist!`,
        'not-for-me': `👎 We'll adjust recommendations based on this.`,
        'watched-already': `✓ Got it! You've already seen "${movieTitle}".`,
      };
      setFeedbackMessage(messages[feedbackType]);

      // Clear message after 3 seconds
      setTimeout(() => setFeedbackMessage(null), 3000);
    } catch (err) {
      console.error('Error submitting feedback:', err);
      setFeedbackMessage('⚠️ Failed to save feedback. Try again.');
    }
  };

  const handleLoadMore = async () => {
    setIsLoadingMore(true);
    try {
      await fetchMore();
      setFeedbackMessage('🎬 Loaded a fresh batch that avoids titles you have already reacted to.');
      setTimeout(() => setFeedbackMessage(null), 3000);
    } catch (loadMoreError) {
      console.error('Error loading more recommendations:', loadMoreError);
      setFeedbackMessage('⚠️ Could not load a fresh batch right now.');
    } finally {
      setIsLoadingMore(false);
    }
  };

  // Handle refresh based on mood
  const handleRefreshByMood = async () => {
    setIsRefreshing(true);
    try {
      await refreshRecommendationsByMood();
      // Update recommendations in store or state
      // For now, we'll trigger a refetch
      await refetch();
      setFeedbackMessage('✨ Refreshed recommendations based on your mood!');
      setTimeout(() => setFeedbackMessage(null), 3000);
    } catch (err) {
      console.error('Error refreshing recommendations:', err);
      setFeedbackMessage('⚠️ Failed to refresh recommendations.');
    } finally {
      setIsRefreshing(false);
    }
  };

  // Handle explore recommendation (future feature)
  const handleExplore = (movieId: string) => {
    console.log('Explore movie:', movieId);
    // Future: Navigate to movie detail page
  };

  const isEmpty = filteredRecommendations.length === 0;

  return (
    <div className="min-h-screen cinematic-page p-4 md:p-8">
      <div className="max-w-7xl mx-auto space-y-8">
        {/* Header */}
        <div className="space-y-4">
          <div className="flex items-center justify-between flex-wrap gap-4">
            <div>
              <h1 className="section-title">Your Recommendations</h1>
              <p className="section-subtitle mt-2">
                Based on your preferences and psychometric profile
              </p>
            </div>
            <div className="text-sm font-semibold text-brand-text-muted text-right">
              <p className="text-lg">⭐ Complete!</p>
              <p className="text-xs text-brand-text-muted/70 mt-1">Step 5 of 5</p>
            </div>
          </div>

          <div className="rounded-2xl border border-slate-700/50 bg-slate-900/55 p-4">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <p className="text-xs uppercase tracking-[0.16em] text-brand-text-muted">Profile Context</p>
                <p className="mt-1 text-sm font-semibold text-brand-text">
                  {(prefs?.languages || []).slice(0, 3).join(' • ') || 'Languages not set'} • {(prefs?.ottServices || []).length} OTT
                </p>
                <p className="mt-1 text-xs text-brand-text-muted">
                  {(prefs?.genres || []).slice(0, 4).join(', ') || 'Genres not set'}
                </p>
              </div>
              <div className="flex gap-2">
                <button
                  onClick={() => navigate('/onboarding')}
                  className="rounded-lg border border-slate-700/60 bg-slate-800/60 px-3 py-2 text-xs font-semibold text-brand-text transition-colors hover:bg-slate-700/70"
                >
                  Edit Preferences
                </button>
                <button
                  onClick={() => navigate('/psychometric')}
                  className="rounded-lg border border-brand-accent/45 bg-brand-accent/15 px-3 py-2 text-xs font-semibold text-brand-accent transition-colors hover:bg-brand-accent/25"
                >
                  Retake Mood Profile
                </button>
              </div>
            </div>
          </div>

          {/* Progress Bar - Full */}
          <div className="space-y-2">
            <div className="w-full bg-slate-700/30 rounded-full h-2">
              <div
                className="bg-gradient-to-r from-brand-accent to-brand-secondary h-2 rounded-full transition-all duration-300"
                style={{ width: '100%' }}
              />
            </div>
            <p className="text-xs text-brand-text-muted/70">Journey complete! Enjoy your personalized recommendations.</p>
          </div>
        </div>

        {/* Info Banner */}
        <div className="bg-brand-accent/10 border border-brand-accent/30 rounded-lg p-4 space-y-2">
          <p className="text-sm font-medium text-brand-text">
            🎬 {filteredRecommendations.length} recommendations tailored just for you
          </p>
          {selectedLanguages.length > 0 && (
            <p className="text-xs font-semibold uppercase tracking-[0.12em] text-brand-accent">
              Language filter active: {selectedLanguages.join(' • ')}
            </p>
          )}
          <p className="text-xs text-brand-text-muted">
            React to each recommendation to help us learn your taste better. Poster-first cards are sorted by strongest match by default.
          </p>
        </div>

        {/* Feedback Message */}
        {feedbackMessage && (
          <div className="fixed bottom-8 left-8 right-8 md:left-auto md:right-8 md:w-80 bg-slate-900 border border-brand-accent/50 rounded-lg p-4 shadow-lg animate-pulse">
            <p className="text-sm text-brand-text text-center">{feedbackMessage}</p>
          </div>
        )}

        {/* Filters Section */}
        <div className="bg-slate-800/20 border border-slate-700/30 rounded-lg p-6">
          <FilterChips filters={filters} onFilterChange={setFilters} isLoading={loading} />
        </div>

        <div className="rounded-2xl border border-slate-700/40 bg-slate-900/45 p-6 space-y-4">
          <div>
            <p className="text-sm font-semibold text-brand-text">Personalization Controls</p>
            <p className="mt-1 text-xs text-brand-text-muted">Adjust ranking emphasis. Total weight always stays at 100%.</p>
          </div>

          <div className="grid gap-4 md:grid-cols-2">
            <WeightSlider label="Overall Match" value={weights.matchWeight} onChange={(value) => setWeight('matchWeight', value)} />
            <WeightSlider label="Language Fit" value={weights.languageWeight} onChange={(value) => setWeight('languageWeight', value)} />
            <WeightSlider label="Genre Fit" value={weights.genreWeight} onChange={(value) => setWeight('genreWeight', value)} />
            <WeightSlider label="Discovery" value={weights.discoveryWeight} onChange={(value) => setWeight('discoveryWeight', value)} />
          </div>

          <p className="text-xs text-brand-text-muted">
            Active mix: {weights.matchWeight}% match • {weights.languageWeight}% language • {weights.genreWeight}% genre • {weights.discoveryWeight}% discovery
          </p>
        </div>

        {/* Previous Feedback */}
        {feedbackHistory.length > 0 && (
          <div className="rounded-[24px] border border-slate-700/40 bg-[linear-gradient(180deg,rgba(30,41,59,0.68),rgba(15,23,42,0.9))] p-6 space-y-5">
            <div className="flex items-center justify-between gap-4 flex-wrap">
              <div>
                <p className="text-sm font-semibold text-brand-text">Your Previous Recommendation Feedback</p>
                <p className="mt-1 text-xs text-brand-text-muted">
                  We use this history to suppress repeats and sharpen the next batch.
                </p>
              </div>
              <div className="grid grid-cols-3 gap-3 text-center">
                <div className="rounded-xl bg-slate-800/60 px-3 py-2">
                  <p className="text-lg font-bold text-brand-accent">{feedbackStats.interested}</p>
                  <p className="text-[11px] uppercase tracking-[0.16em] text-brand-text-muted">Interested</p>
                </div>
                <div className="rounded-xl bg-slate-800/60 px-3 py-2">
                  <p className="text-lg font-bold text-red-300">{feedbackStats.notForMe}</p>
                  <p className="text-[11px] uppercase tracking-[0.16em] text-brand-text-muted">Not For Me</p>
                </div>
                <div className="rounded-xl bg-slate-800/60 px-3 py-2">
                  <p className="text-lg font-bold text-emerald-300">{feedbackStats.watched}</p>
                  <p className="text-[11px] uppercase tracking-[0.16em] text-brand-text-muted">Watched</p>
                </div>
              </div>
            </div>

            <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
              {feedbackHistory.slice(0, 6).map((entry) => (
                <div key={entry.id} className="rounded-2xl border border-slate-700/50 bg-slate-900/40 p-4">
                  <p className="text-sm font-semibold text-brand-text">{getHistoryDisplayTitle(entry)}</p>
                  <p className="mt-2 text-xs uppercase tracking-[0.16em] text-brand-text-muted">
                    {entry.feedback_type.replace(/_/g, ' ')}
                  </p>
                  <p className="mt-2 text-xs text-brand-text-muted">{new Date(entry.timestamp).toLocaleString()}</p>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Loading State */}
        {loading && (
          <div className="flex flex-col items-center justify-center py-16 space-y-4">
            <div className="w-12 h-12 border-4 border-brand-accent/30 border-t-brand-accent rounded-full animate-spin" />
            <p className="text-brand-text-muted">Generating your personalized recommendations...</p>
            <p className="text-xs text-brand-text-muted/70">This may take a moment as we analyze your preferences</p>
          </div>
        )}

        {/* Error State */}
        {error && !loading && (
          <div className="bg-red-500/15 border border-red-500/50 rounded-lg p-6 space-y-4">
            <div className="space-y-2">
              <p className="text-sm font-semibold text-red-400">⚠️ Unable to Load Recommendations</p>
              <p className="text-xs text-red-400/80">{error}</p>
            </div>
            <button
              onClick={refetch}
              className="px-4 py-2 rounded text-sm font-semibold bg-red-500/20 text-red-400 border border-red-500/50 hover:bg-red-500/30 transition-colors"
            >
              Try Again
            </button>
          </div>
        )}

        {/* Empty State */}
        {isEmpty && !loading && (
          <div className="flex flex-col items-center justify-center py-16 space-y-4">
            <p className="text-4xl">🎬</p>
            <p className="text-brand-text font-semibold">No recommendations found</p>
            <p className="text-sm text-brand-text-muted text-center max-w-md">
              Try adjusting your filters or refresh based on your current mood for different
              results.
            </p>
            <button
              onClick={handleRefreshByMood}
              className="mt-4 px-6 py-2 rounded-lg bg-brand-accent/20 text-brand-accent border border-brand-accent/50 hover:bg-brand-accent/30 transition-colors font-semibold text-sm"
            >
              Refresh Recommendations
            </button>
          </div>
        )}

        {/* Recommendations Grid */}
        {!loading && !isEmpty && (
          <div className="space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
              {filteredRecommendations.map((recommendation) => (
                <RecommendationCard
                  key={recommendation.id}
                  recommendation={recommendation}
                  onFeedback={handleFeedback}
                  onExplore={handleExplore}
                  isLoading={isRefreshing || isLoadingMore}
                  currentFeedback={feedbackByTitleId.get(recommendation.movie.id)}
                />
              ))}
            </div>

            {/* Refresh Button Section */}
            <div className="flex justify-center pt-8 gap-4 flex-wrap">
              <button
                onClick={handleRefreshByMood}
                disabled={isRefreshing || loading}
                className={`px-8 py-3 rounded-lg font-semibold transition-all duration-200 flex items-center gap-2 ${
                  isRefreshing
                    ? 'bg-slate-600 cursor-not-allowed opacity-50'
                    : 'bg-gradient-to-r from-brand-secondary to-brand-accent hover:shadow-lg hover:shadow-brand-secondary/50'
                } text-white`}
              >
                {isRefreshing && (
                  <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                )}
                {isRefreshing ? 'Refreshing...' : '🔄 Refresh based on mood'}
              </button>
                <button
                  onClick={handleLoadMore}
                  disabled={isLoadingMore || loading}
                  className={`px-8 py-3 rounded-lg font-semibold transition-all duration-200 flex items-center gap-2 ${
                    isLoadingMore
                      ? 'bg-slate-600 cursor-not-allowed opacity-50'
                      : 'bg-slate-800 border border-brand-accent/40 hover:border-brand-accent/70 text-brand-text'
                  }`}
                >
                  {isLoadingMore ? 'Loading fresh batch...' : '✨ Show me more recommendations'}
                </button>
            </div>
          </div>
        )}

        {/* Stats Section */}
        {!loading && !isEmpty && (
          <div className="bg-slate-700/20 border border-slate-700/30 rounded-lg p-6 space-y-4">
            <div className="flex items-center gap-2 mb-4">
              <span className="text-2xl">📊</span>
              <p className="text-sm font-semibold text-brand-text">Your Recommendation Stats</p>
            </div>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <div className="text-center">
                <p className="text-2xl font-bold text-brand-accent">{filteredRecommendations.length}</p>
                <p className="text-xs text-brand-text-muted mt-1">Recommendations</p>
              </div>
              <div className="text-center">
                <p className="text-2xl font-bold text-blue-400">
                  {Math.round(
                    filteredRecommendations.reduce((sum, rec) => sum + rec.matchScore, 0) /
                      filteredRecommendations.length
                  )}%
                </p>
                <p className="text-xs text-brand-text-muted mt-1">Avg. Match</p>
              </div>
              <div className="text-center">
                <p className="text-2xl font-bold text-green-400">{feedbackByTitleId.size}</p>
                <p className="text-xs text-brand-text-muted mt-1">Feedback Given</p>
              </div>
              <div className="text-center">
                <p className="text-2xl font-bold text-purple-400">
                  {recommendations.length - filteredRecommendations.length}
                </p>
                <p className="text-xs text-brand-text-muted mt-1">Filtered Out</p>
              </div>
            </div>
          </div>
        )}

        {/* Action Buttons */}
        <div className="flex gap-4 flex-wrap justify-center pt-8 border-t border-slate-700/30">
          <button
            onClick={() => navigate('/onboarding')}
            className="px-6 py-3 rounded-lg bg-slate-700/30 text-brand-text border border-slate-700/50 hover:bg-slate-700/50 transition-colors font-semibold"
          >
            Start Over
          </button>

          <button
            onClick={() => {
              completeStep(OnboardingStep.RESULTS);
              // Could save results or navigate to favorites page
              setFeedbackMessage('✨ Results saved! You can access them anytime.');
            }}
            className="px-6 py-3 rounded-lg bg-brand-accent/20 text-brand-accent border border-brand-accent/50 hover:bg-brand-accent/30 transition-colors font-semibold"
          >
            Save Results
          </button>

          <button
            onClick={handleLoadMore}
            className="px-6 py-3 rounded-lg bg-gradient-to-r from-brand-accent to-brand-secondary hover:shadow-lg hover:shadow-brand-accent/50 text-white font-semibold transition-all"
          >
            Explore More
          </button>
        </div>

        {/* Footer Info */}
        <p className="text-xs text-center text-brand-text-muted/70 py-4">
          💡 Tip: Your feedback helps us personalize recommendations even better. Rate each movie
          to refine your preferences!
        </p>
      </div>
    </div>
  );
}

interface WeightSliderProps {
  label: string;
  value: number;
  onChange: (value: number) => void;
}

const WeightSlider: React.FC<WeightSliderProps> = ({ label, value, onChange }) => {
  return (
    <label className="space-y-2 rounded-xl border border-slate-700/50 bg-slate-900/55 p-3">
      <div className="flex items-center justify-between">
        <span className="text-xs font-semibold uppercase tracking-[0.12em] text-brand-text-muted">{label}</span>
        <span className="text-sm font-semibold text-brand-text">{value}%</span>
      </div>
      <input
        type="range"
        min={0}
        max={100}
        value={value}
        onChange={(event) => onChange(Number(event.target.value))}
        className="w-full accent-rose-500"
      />
    </label>
  );
};
