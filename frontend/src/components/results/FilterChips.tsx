/**
 * FilterChips Component
 *
 * Displays filter options for recommendations:
 * - Content Type (Movies, Series, Documentaries)
 * - Platform Filter (On my platforms only)
 * - Mood Filter (Mood match)
 */

import React from 'react';

export interface FilterState {
  contentType: 'all' | 'movie' | 'series' | 'documentary';
  platformOnly: boolean;
  moodMatch: boolean;
}

interface FilterChipsProps {
  filters: FilterState;
  onFilterChange: (filters: FilterState) => void;
  isLoading?: boolean;
}

export const FilterChips: React.FC<FilterChipsProps> = ({
  filters,
  onFilterChange,
  isLoading = false,
}) => {
  const handleContentTypeChange = (type: FilterState['contentType']) => {
    onFilterChange({ ...filters, contentType: type });
  };

  const handlePlatformToggle = () => {
    onFilterChange({ ...filters, platformOnly: !filters.platformOnly });
  };

  const handleMoodToggle = () => {
    onFilterChange({ ...filters, moodMatch: !filters.moodMatch });
  };

  const ChipButton: React.FC<{
    active: boolean;
    icon: string;
    label: string;
    onClick: () => void;
  }> = ({ active, icon, label, onClick }) => (
    <button
      onClick={onClick}
      disabled={isLoading}
      className={`px-4 py-2 rounded-full text-sm font-semibold transition-all duration-200 flex items-center gap-2 ${
        active
          ? 'bg-brand-accent/20 text-brand-accent border border-brand-accent/50 hover:bg-brand-accent/30'
          : 'bg-slate-700/30 text-slate-300 border border-slate-700/50 hover:bg-slate-700/50 hover:border-slate-600'
      } disabled:opacity-50 disabled:cursor-not-allowed`}
    >
      {icon}
      {label}
    </button>
  );

  return (
    <div className="space-y-4">
      {/* Content Type Filters */}
      <div>
        <p className="text-xs font-semibold text-brand-text-muted uppercase tracking-wider mb-3">
          Content Type
        </p>
        <div className="flex flex-wrap gap-2">
          <ChipButton
            active={filters.contentType === 'all'}
            icon="🎬"
            label="All"
            onClick={() => handleContentTypeChange('all')}
          />
          <ChipButton
            active={filters.contentType === 'movie'}
            icon="🎥"
            label="Movies"
            onClick={() => handleContentTypeChange('movie')}
          />
          <ChipButton
            active={filters.contentType === 'series'}
            icon="📺"
            label="Series"
            onClick={() => handleContentTypeChange('series')}
          />
          <ChipButton
            active={filters.contentType === 'documentary'}
            icon="🎞️"
            label="Documentaries"
            onClick={() => handleContentTypeChange('documentary')}
          />
        </div>
      </div>

      {/* Additional Filters */}
      <div>
        <p className="text-xs font-semibold text-brand-text-muted uppercase tracking-wider mb-3">
          Filters
        </p>
        <div className="flex flex-wrap gap-2">
          <ChipButton
            active={filters.platformOnly}
            icon="📱"
            label="On my platforms only"
            onClick={handlePlatformToggle}
          />
          <ChipButton
            active={filters.moodMatch}
            icon="✨"
            label="Mood match"
            onClick={handleMoodToggle}
          />
        </div>
      </div>

      {/* Info Text */}
      <p className="text-xs text-brand-text-muted/70 pt-2">
        💡 Select filters to refine your recommendations. Mood match shows films matching your
        current psychometric profile.
      </p>
    </div>
  );
};
