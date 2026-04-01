/**
 * useRecommendations Hook
 *
 * Fetches personalized recommendations from the API based on user profile.
 * Falls back to mock data during development.
 */

import { useState, useEffect, useCallback } from 'react';
import { Recommendation } from '@/types';
import { MOCK_RECOMMENDATIONS } from '@/data/mockRecommendations';

export interface UseRecommendationsResult {
  recommendations: Recommendation[];
  loading: boolean;
  error: string | null;
  refetch: () => Promise<void>;
  fetchMore: () => Promise<void>;
}

interface RecommendationFetchOptions {
  limit?: number;
  excludePreviouslyShown?: boolean;
}

const getDisplayLanguage = (language: unknown): string => {
  if (typeof language !== 'string') {
    return 'Language metadata incomplete';
  }

  const normalized = language.trim();
  if (!normalized || normalized.toLowerCase() === 'unknown') {
    return 'Language metadata incomplete';
  }

  return normalized;
};

/**
 * Fetch recommendations from the backend API
 * @param userId - User ID (optional, can be generated)
 * @returns Recommendations or mock data
 */
export const useRecommendations = (userId?: string): UseRecommendationsResult => {
  const [recommendations, setRecommendations] = useState<Recommendation[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchRecommendations = useCallback(async (options: RecommendationFetchOptions = {}) => {
    setLoading(true);
    setError(null);

    try {
      // Call the actual API endpoint using POST (backend requires user_id in body)
      console.log('🔄 Fetching recommendations for userId:', userId || 'anonymous');

      const response = await fetch('/api/recommendations', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          user_id: userId || 'anonymous',
          limit: options.limit ?? 8,
          exclude_previously_shown: options.excludePreviouslyShown ?? true,
        }),
      });

      if (!response.ok) {
        // If API fails, fall back to mock data
        console.warn('⚠️ API request failed with status', response.status, '- using MOCK_RECOMMENDATIONS as fallback');
        console.log('📦 Falling back to', MOCK_RECOMMENDATIONS.length, 'mock recommendations');
        setError(`Recommendation request failed with status ${response.status}`);
        setRecommendations(MOCK_RECOMMENDATIONS);
        setLoading(false);
        return;
      }

      const data = await response.json();
      console.log('📥 API Response:', data);
      
      // Extract recommendations array from response
      const apiRecs = data.recommendations || data.data || [];
      console.log('📊 Extracted', apiRecs.length, 'records from API');
      
      // Transform API response to match frontend Recommendation interface
      const transformedRecs = apiRecs.map((rec: any, index: number) => {
        console.log(`  [${index + 1}] Transforming: ${rec.title}`);
        return {
          id: rec.id,
          rank: rec.rank || index + 1,
          // Backend uses snake_case (match_score); also handle camelCase for safety
          matchScore: rec.match_score ?? rec.matchScore ?? 75,
          explanations: [
            {
              type: 'mood-match' as const,
              text: rec.explanation || rec.matchReason || 'Great recommendation for you',
              confidence: 0.85,
            },
          ],
          movie: {
            id: rec.title_id || rec.movieId || rec.id,
            title: rec.title || 'Unknown Title',
            description: rec.description || '',
            year: rec.year || 0,
            runtime: rec.runtime || 0,
            posterUrl: rec.poster_url || rec.imageUrl || '',
            backdropUrl: rec.backdrop_url || rec.imageUrl || '',
            genres: rec.genres || rec.genreList || [],
            rating: rec.rating || 0,
            contentRating: (rec.content_rating || 'PG-13') as import('@/types').ContentRating,
            directors: rec.directors || [],
            cast: rec.cast || [],
            language: getDisplayLanguage(rec.language),
            availableOn: (rec.platforms || rec.streamingPlatforms || []).map((p: any) => ({
              name: typeof p === 'string' ? p : p.name,
              logo: '🎬',
              url: '#',
              region: 'US',
            })),
            imdbId: rec.imdb_id || rec.imdbId || '',
            metadata: rec.components || {},
          },
        };
      });
      
      console.log('✅ Successfully transformed', transformedRecs.length, 'recommendations');
      setRecommendations(transformedRecs.length > 0 ? transformedRecs : MOCK_RECOMMENDATIONS);
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Failed to fetch recommendations';
      console.error('❌ Error fetching recommendations:', message);
      setError(message);

      // Fallback to mock data on error
      console.log('📦 Using MOCK_RECOMMENDATIONS as error fallback');
      setRecommendations(MOCK_RECOMMENDATIONS);
    } finally {
      setLoading(false);
    }
  }, [userId]);

  useEffect(() => {
    fetchRecommendations();
  }, [fetchRecommendations]);

  return {
    recommendations,
    loading,
    error,
    refetch: () => fetchRecommendations(),
    fetchMore: () => fetchRecommendations({ excludePreviouslyShown: true, limit: 8 }),
  };
};

/**
 * Submit feedback for a recommendation
 * @param recommendationId - ID of the recommendation
 * @param feedbackType - Type of feedback (interested, not-for-me, watched-already)
 * @returns Promise that resolves when feedback is submitted
 */
export const submitRecommendationFeedback = async (
  userId: string | undefined,
  recommendationId: string,
  titleId: string,
  feedbackType: 'interested' | 'not-for-me' | 'watched-already',
  movieTitle: string
): Promise<void> => {
  try {
    if (userId) {
      const response = await fetch('/api/feedback', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          user_id: userId,
          title_id: titleId,
          feedback_type: feedbackType,
          recommendation_id: recommendationId,
        }),
      });

      if (!response.ok) {
        throw new Error('Failed to submit feedback');
      }
    }

    // For development, log feedback locally
    console.log(`Feedback received for "${movieTitle}": ${feedbackType}`);

    // Could store in localStorage for persistence
    const feedbackLog = JSON.parse(localStorage.getItem('recommendation_feedback') || '[]');
    feedbackLog.push({
      userId,
      recommendationId,
      titleId,
      feedbackType,
      movieTitle,
      timestamp: new Date().toISOString(),
    });
    localStorage.setItem('recommendation_feedback', JSON.stringify(feedbackLog));
  } catch (err) {
    console.error('Error submitting feedback:', err);
    throw err;
  }
};

/**
 * Refresh recommendations based on mood
 * Uses the psychometric assessment data to re-rank recommendations
 */
export const refreshRecommendationsByMood = async (_userId?: string): Promise<Recommendation[]> => {
  try {
    // In production, call API endpoint
    // const response = await fetch(`/api/recommendations/${userId || 'current'}/refresh-mood`, {
    //   method: 'POST',
    // });
    // if (!response.ok) throw new Error('Failed to refresh recommendations');
    // return response.json();

    console.log('Refreshing recommendations based on mood');

    // Simulate re-ranking by shuffling
    await new Promise((resolve) => setTimeout(resolve, 1500));

    const shuffled = [...MOCK_RECOMMENDATIONS].sort(() => Math.random() - 0.5);
    return shuffled.map((rec, idx) => ({
      ...rec,
      rank: idx + 1,
    }));
  } catch (err) {
    console.error('Error refreshing recommendations:', err);
    throw err;
  }
};
