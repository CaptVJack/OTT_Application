/**
 * RecommendationCard Component
 *
 * Displays a single movie recommendation with:
 * - Poster and title
 * - Match percentage
 * - Genres and metadata
 * - Platform badges
 * - Explanation bullets
 * - Feedback action buttons
 */

import React from 'react';
import { Recommendation, FeedbackType } from '@/types';

const POSTER_PLACEHOLDER = '/poster-placeholder.svg';

interface RecommendationCardProps {
  recommendation: Recommendation;
  onFeedback: (recommendationId: string, feedbackType: FeedbackType, movieTitle: string) => void;
  onExplore?: (movieId: string) => void;
  isLoading?: boolean;
  currentFeedback?: FeedbackType;
}

export const RecommendationCard: React.FC<RecommendationCardProps> = ({
  recommendation,
  onFeedback,
  onExplore,
  isLoading = false,
  currentFeedback,
}) => {
  const { movie, matchScore, explanations } = recommendation;
  const posterSrc = movie.posterUrl?.trim() ? movie.posterUrl : POSTER_PLACEHOLDER;
  const displayLanguage = movie.language?.trim() && movie.language.toLowerCase() !== 'unknown'
    ? movie.language
    : 'Language metadata incomplete';

  // Get match color based on score
  const getMatchColor = (score: number) => {
    if (score >= 90) return 'from-green-500 to-emerald-500';
    if (score >= 80) return 'from-blue-500 to-cyan-500';
    if (score >= 70) return 'from-yellow-500 to-amber-500';
    return 'from-orange-500 to-red-500';
  };

  // Get top explanation
  const topExplanation = explanations.length > 0 ? explanations[0] : null;

  return (
    <div className="group flex h-full flex-col overflow-hidden rounded-2xl border border-slate-700/50 bg-[linear-gradient(180deg,rgba(30,41,59,0.7),rgba(15,23,42,0.95))] transition-all duration-300 hover:-translate-y-1 hover:border-brand-accent/55 hover:shadow-xl hover:shadow-brand-accent/15">
      {/* Poster Container */}
      <div className="relative h-72 overflow-hidden bg-slate-700/50">
        <img
          src={posterSrc}
          alt={movie.title}
          className="h-full w-full object-cover object-center transition-transform duration-300 group-hover:scale-105"
          loading="lazy"
          decoding="async"
          onError={(e) => {
            const target = e.currentTarget;
            target.onerror = null;
            target.src = POSTER_PLACEHOLDER;
          }}
        />

        <div className="pointer-events-none absolute inset-0 bg-gradient-to-t from-slate-950/85 via-slate-900/10 to-transparent" />

        {/* Match Badge */}
        <div
          className={`absolute right-3 top-3 flex h-16 w-16 items-center justify-center rounded-full bg-gradient-to-br ${getMatchColor(matchScore)} shadow-lg transition-transform duration-300 group-hover:scale-110`}
        >
          <div className="text-center">
            <p className="text-white font-bold text-lg">{matchScore}%</p>
            <p className="text-white text-xs font-semibold">Match</p>
          </div>
        </div>

        {/* Platform Badges */}
        <div className="absolute bottom-3 left-3 right-3 flex flex-wrap gap-2">
          {movie.availableOn.slice(0, 2).map((platform, idx) => (
            <span
              key={idx}
              className="rounded-full border border-brand-accent/50 bg-brand-accent/20 px-2.5 py-1 text-xs font-semibold text-brand-text"
              title={platform.name}
            >
              {platform.name}
            </span>
          ))}
          {movie.availableOn.length > 2 && (
            <span className="px-2 py-1 rounded text-xs font-semibold bg-slate-600/50 text-slate-300">
              +{movie.availableOn.length - 2}
            </span>
          )}
        </div>
      </div>

      {/* Content */}
      <div className="flex flex-1 flex-col space-y-3 p-4">
        {/* Title & Year */}
        <div>
          <h3 className="line-clamp-2 text-lg font-bold text-brand-text transition-colors duration-200 group-hover:text-brand-accent">
            {movie.title}
          </h3>
          <p className="mt-1 text-xs text-brand-text-muted">
            {movie.year} • {movie.contentRating} • {movie.runtime}m
          </p>
        </div>

        {/* Genres */}
        <div className="flex flex-wrap gap-1">
          {movie.genres.slice(0, 2).map((genre, idx) => (
            <span key={idx} className="px-2 py-0.5 rounded-full text-xs bg-slate-700/50 text-slate-300">
              {genre}
            </span>
          ))}
          {movie.genres.length > 2 && (
            <span className="px-2 py-0.5 rounded-full text-xs text-slate-400">
              +{movie.genres.length - 2}
            </span>
          )}
        </div>

        {/* Language */}
        <p className="text-xs text-brand-text-muted">Language: {displayLanguage}</p>

        {/* Top Explanation */}
        {topExplanation && (
          <div className="rounded border-l-2 border-brand-accent/50 bg-slate-700/20 p-2.5">
            <p className="text-xs text-brand-text-muted line-clamp-2">{topExplanation.text}</p>
            {explanations.length > 1 && (
              <p className="text-xs text-brand-accent/70 mt-1">
                +{explanations.length - 1} more reason{explanations.length > 2 ? 's' : ''}
              </p>
            )}
          </div>
        )}

        {/* Spacer */}
        <div className="flex-1" />

        {onExplore && (
          <button
            onClick={() => onExplore(movie.id)}
            className="w-full rounded-lg border border-slate-600/60 bg-slate-800/45 px-3 py-2 text-xs font-semibold text-brand-text transition-colors hover:bg-slate-700/55"
          >
            View Details
          </button>
        )}

        {/* Feedback Actions */}
        <div className="grid grid-cols-1 gap-2 border-t border-slate-700/50 pt-3">
          <button
            onClick={() => onFeedback(recommendation.id, 'interested', movie.title)}
            disabled={isLoading}
            className={`rounded py-2 px-2 text-xs font-semibold border transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed ${
              currentFeedback === 'interested'
                ? 'bg-brand-accent/25 text-brand-accent border-brand-accent/80'
                : 'bg-brand-accent/10 text-brand-accent border-brand-accent/50 hover:bg-brand-accent/20 hover:border-brand-accent/70'
            }`}
            title="I'm interested in this"
          >
            ❤️ Interested
          </button>
          <div className="grid grid-cols-2 gap-2">
            <button
              onClick={() => onFeedback(recommendation.id, 'not-for-me', movie.title)}
              disabled={isLoading}
              className={`rounded py-2 px-2 text-xs font-semibold border transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed ${
                currentFeedback === 'not-for-me'
                  ? 'bg-red-500/20 text-red-200 border-red-400/70'
                  : 'bg-slate-700/30 text-slate-300 border-slate-700/50 hover:bg-slate-700/50 hover:border-slate-600'
              }`}
              title="Not for me"
            >
              👎 Not for me
            </button>
            <button
              onClick={() => onFeedback(recommendation.id, 'watched-already', movie.title)}
              disabled={isLoading}
              className={`rounded py-2 px-2 text-xs font-semibold border transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed ${
                currentFeedback === 'watched-already'
                  ? 'bg-emerald-500/20 text-emerald-100 border-emerald-400/70'
                  : 'bg-slate-700/30 text-slate-300 border-slate-700/50 hover:bg-slate-700/50 hover:border-slate-600'
              }`}
              title="Already watched"
            >
              ✓ Watched
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
