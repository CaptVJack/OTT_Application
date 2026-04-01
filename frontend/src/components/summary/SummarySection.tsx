/**
 * SummarySection Component
 *
 * Reusable card component for displaying a section of user data
 * in the review screen. Shows:
 * - Section title and description
 * - Formatted list of selected values
 * - Edit button to navigate back to source screen
 * - Completion indicator
 *
 * Props:
 * - title: Section title
 * - description: Brief description
 * - values: Array of values to display
 * - onEdit: Callback when Edit button clicked
 * - isComplete: Whether section has data
 * - isEmpty: Whether to show empty state
 */

import React from 'react';

interface SummarySectionProps {
  title: string;
  description?: string;
  values: string[] | null | undefined;
  onEdit: () => void;
  isComplete?: boolean;
  isEmpty?: boolean;
  customRender?: React.ReactNode;
  icon?: string;
}

export const SummarySection: React.FC<SummarySectionProps> = ({
  title,
  description,
  values,
  onEdit,
  isComplete = true,
  isEmpty = false,
  customRender,
  icon = '📋',
}) => {
  const hasValues = values && values.length > 0;

  return (
    <div className="bg-slate-800/30 border border-slate-700/50 rounded-lg p-6 hover:border-brand-accent/30 transition-colors">
      {/* Header */}
      <div className="flex items-start justify-between mb-4">
        <div className="flex items-start gap-3 flex-1">
          <span className="text-2xl mt-0.5">{icon}</span>
          <div>
            <h3 className="text-lg font-semibold text-brand-text">{title}</h3>
            {description && <p className="text-sm text-brand-text-muted mt-1">{description}</p>}
          </div>
        </div>

        {/* Edit Button */}
        <button
          onClick={onEdit}
          className="ml-4 px-4 py-1.5 rounded-lg bg-brand-accent/10 hover:bg-brand-accent/20 text-brand-accent border border-brand-accent/30 hover:border-brand-accent/50 text-sm font-medium transition-all duration-200 flex-shrink-0"
          title="Edit this section"
        >
          Edit
        </button>
      </div>

      {/* Content */}
      <div className="space-y-3">
        {customRender ? (
          <div className="text-brand-text">{customRender}</div>
        ) : isEmpty ? (
          <div className="py-4 text-center">
            <p className="text-sm text-brand-text-muted italic">No data provided (optional)</p>
          </div>
        ) : hasValues ? (
          <div className="space-y-2">
            {values.map((value, idx) => (
              <div key={idx} className="flex items-center gap-3 text-sm">
                <span className="text-brand-accent">✓</span>
                <span className="text-brand-text">{value}</span>
              </div>
            ))}
          </div>
        ) : (
          <div className="py-4 text-center">
            <p className="text-sm text-brand-text-muted italic">Not completed yet</p>
          </div>
        )}
      </div>

      {/* Completion Indicator */}
      {isComplete && hasValues && (
        <div className="mt-4 pt-4 border-t border-slate-700/30 flex items-center gap-2">
          <span className="text-xs text-brand-accent font-semibold">✓ Completed</span>
          <span className="text-xs text-brand-text-muted">({values.length} item{values.length !== 1 ? 's' : ''})</span>
        </div>
      )}
    </div>
  );
};

export default SummarySection;
