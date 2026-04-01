/**
 * ContentCard Component
 *
 * Reusable card displaying movies, series, or directors
 * Each card shows:
 * - Poster image
 * - Title and metadata (year, language, genres)
 * - Like/Dislike/Skip action buttons
 *
 * Props:
 * - item: ContentItem to display
 * - onLike: Callback when user likes
 * - onDislike: Callback when user dislikes
 * - onSkip: Callback when user skips
 * - isLoading: Show loading state
 */

import React, { useState } from 'react';
import { ContentItem } from '@/data/mockContent';

interface ContentCardProps {
  item: ContentItem;
  onLike: (itemId: string) => void;
  onDislike: (itemId: string) => void;
  onSkip: (itemId: string) => void;
  isLoading?: boolean;
}

export const ContentCard: React.FC<ContentCardProps> = ({
  item,
  onLike,
  onDislike,
  onSkip,
  isLoading = false,
}) => {
  const displayLanguage = item.language?.trim() && item.language.toLowerCase() !== 'unknown'
    ? item.language
    : 'Language metadata incomplete';

  const [feedbackGiven, setFeedbackGiven] = useState<string | null>(null);
  const [showDetails, setShowDetails] = useState(false);

  const handleLike = () => {
    setFeedbackGiven('like');
    onLike(item.id);
    // Show brief feedback then move to next
    setTimeout(() => setFeedbackGiven(null), 800);
  };

  const handleDislike = () => {
    setFeedbackGiven('dislike');
    onDislike(item.id);
    setTimeout(() => setFeedbackGiven(null), 800);
  };

  const handleSkip = () => {
    setFeedbackGiven('skip');
    onSkip(item.id);
    setTimeout(() => setFeedbackGiven(null), 800);
  };

  // Determine card width based on type
  const isDirector = item.type === 'director';
  const cardWidthClass = isDirector ? 'w-40' : 'w-52';

  return (
    <div
      className={`${cardWidthClass} flex-shrink-0 group cursor-pointer transition-transform duration-300 hover:scale-105`}
      onMouseEnter={() => setShowDetails(true)}
      onMouseLeave={() => setShowDetails(false)}
    >
      {/* Poster Container */}
      <div className="relative rounded-lg overflow-hidden bg-slate-800 border border-slate-700/50 group-hover:border-brand-accent/50 transition-colors">
        {/* Poster Image */}
        <img
          src={item.posterUrl}
          alt={item.title}
          className="w-full h-auto aspect-[3/4.5] object-cover bg-gradient-to-br from-slate-700 to-slate-900"
          onError={(e) => {
            (e.target as HTMLImageElement).src = `https://via.placeholder.com/300x450/1a1a2e/e11d48?text=${encodeURIComponent(item.title)}`;
          }}
        />

        {/* Hover Overlay */}
        {showDetails && !isDirector && (
          <div className="absolute inset-0 bg-gradient-to-t from-black via-transparent to-transparent p-4 flex flex-col justify-end space-y-3 animate-fade-in">
            {/* Rating and Year */}
            <div className="space-y-2">
              {item.year && (
                <p className="text-xs text-brand-text-muted">📅 {item.year}</p>
              )}
              {item.rating && (
                <div className="flex items-center gap-1">
                  <span className="text-xs text-brand-accent">⭐ {item.rating.toFixed(1)}</span>
                </div>
              )}
            </div>

            {/* Genres */}
            {item.genres && item.genres.length > 0 && (
              <div className="flex flex-wrap gap-1">
                {item.genres.slice(0, 2).map((genre) => (
                  <span
                    key={genre}
                    className="text-xs px-2 py-1 rounded-full bg-brand-accent/20 text-brand-accent border border-brand-accent/30"
                  >
                    {genre}
                  </span>
                ))}
              </div>
            )}

            {/* Language */}
            {item.language && displayLanguage && (
              <p className="text-xs text-brand-text-muted">🌐 {displayLanguage}</p>
            )}
          </div>
        )}

        {/* Feedback Indicator */}
        {feedbackGiven && (
          <div className="absolute inset-0 bg-black/60 flex items-center justify-center rounded-lg">
            {feedbackGiven === 'like' && (
              <div className="text-center space-y-2 animate-bounce">
                <div className="text-4xl">❤️</div>
                <p className="text-xs text-brand-accent font-semibold">Added to Watchlist</p>
              </div>
            )}
            {feedbackGiven === 'dislike' && (
              <div className="text-center space-y-2 animate-bounce">
                <div className="text-4xl">👎</div>
                <p className="text-xs text-red-400 font-semibold">Noted</p>
              </div>
            )}
            {feedbackGiven === 'skip' && (
              <div className="text-center space-y-2">
                <div className="text-4xl">⏭️</div>
                <p className="text-xs text-slate-400 font-semibold">Skipped</p>
              </div>
            )}
          </div>
        )}
      </div>

      {/* Title and Metadata */}
      <div className="mt-3 space-y-2">
        <h3 className="text-sm font-semibold text-brand-text line-clamp-2 group-hover:text-brand-accent transition-colors">
          {item.title}
        </h3>

        {/* Director name for directors section */}
        {item.director && !isDirector && (
          <p className="text-xs text-brand-text-muted">Dir: {item.director}</p>
        )}

        {/* Description for directors */}
        {isDirector && item.description && (
          <p className="text-xs text-brand-text-muted line-clamp-2">
            {item.description}
          </p>
        )}
      </div>

      {/* Action Buttons */}
      <div className={`mt-4 flex gap-2 transition-all duration-300 ${
        feedbackGiven ? 'opacity-0 pointer-events-none h-0' : 'opacity-100 h-auto'
      }`}>
        {/* Like Button */}
        <button
          onClick={handleLike}
          disabled={isLoading}
          className="flex-1 py-2 px-2 rounded-lg bg-brand-accent/10 hover:bg-brand-accent/20 text-brand-accent border border-brand-accent/30 hover:border-brand-accent/50 text-sm font-medium transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed"
          title="Like this"
        >
          ❤️ Like
        </button>

        {/* Dislike Button */}
        <button
          onClick={handleDislike}
          disabled={isLoading}
          className="flex-1 py-2 px-2 rounded-lg bg-red-500/10 hover:bg-red-500/20 text-red-400 border border-red-500/30 hover:border-red-500/50 text-sm font-medium transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed"
          title="Not interested"
        >
          👎 No
        </button>

        {/* Skip Button */}
        <button
          onClick={handleSkip}
          disabled={isLoading}
          className="flex-1 py-2 px-2 rounded-lg bg-slate-700/20 hover:bg-slate-700/40 text-slate-400 border border-slate-700/50 hover:border-slate-600 text-sm font-medium transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed"
          title="Skip this one"
        >
          ⏭️ Skip
        </button>
      </div>

      {/* Feedback message */}
      {feedbackGiven && (
        <div className="mt-4 text-center text-xs text-brand-text-muted animate-pulse">
          {feedbackGiven === 'like' && 'Saved! ✓'}
          {feedbackGiven === 'dislike' && 'Noted! ✓'}
          {feedbackGiven === 'skip' && 'Skipped! ✓'}
        </div>
      )}
    </div>
  );
};

export default ContentCard;
