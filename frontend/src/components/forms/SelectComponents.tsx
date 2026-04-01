/**
 * Chip Component
 * 
 * Reusable selectable chip for multi-select functionality
 * with optional emoji/icon support and different visual styles
 */

import React from 'react';
import { useMemo, useState } from 'react';

interface ChipProps {
  id: string;
  label: string;
  selected: boolean;
  onClick: (id: string) => void;
  icon?: string;
  variant?: 'default' | 'ott' | 'genre' | 'language';
  disabled?: boolean;
}

export const Chip: React.FC<ChipProps> = ({
  id,
  label,
  selected,
  onClick,
  icon,
  variant = 'default',
  disabled = false,
}) => {
  const baseClasses = 'px-4 py-3 rounded-full font-medium transition-all cursor-pointer border-2 flex items-center gap-2';
  
  const variantStyles = {
    default: {
      unselected: 'border-slate-600 bg-slate-800/30 text-brand-text hover:border-slate-500',
      selected: 'border-brand-accent bg-brand-accent/20 text-brand-accent',
    },
    ott: {
      unselected: 'border-slate-700 bg-slate-900/50 text-brand-text hover:bg-slate-800/50',
      selected: 'border-brand-accent bg-brand-accent/30 text-brand-text shadow-lg shadow-brand-accent/30',
    },
    genre: {
      unselected: 'border-slate-700 bg-slate-800/40 text-brand-text hover:border-brand-secondary/50',
      selected: 'border-brand-secondary bg-brand-secondary/20 text-brand-secondary',
    },
    language: {
      unselected: 'border-slate-700 bg-slate-800/30 text-brand-text hover:border-slate-500',
      selected: 'border-brand-accent bg-brand-accent/20 text-brand-accent',
    },
  };

  const styleClass = selected ? variantStyles[variant].selected : variantStyles[variant].unselected;
  const disabledClass = disabled ? 'opacity-50 cursor-not-allowed' : '';

  return (
    <button
      type="button"
      onClick={() => !disabled && onClick(id)}
      disabled={disabled}
      className={`${baseClasses} ${styleClass} ${disabledClass}`}
      aria-pressed={selected}
    >
      {icon && <span className="text-lg">{icon}</span>}
      <span>{label}</span>
      {selected && <span className="ml-1">✓</span>}
    </button>
  );
};

/**
 * MultiSelect Component
 * 
 * Displays multiple chips for selection with label and error handling
 */

interface MultiSelectOption {
  id: string;
  name: string;
  logo?: string;
  icon?: string;
}

interface MultiSelectProps {
  label: string;
  options: MultiSelectOption[];
  selected: string[];
  onChange: (selected: string[]) => void;
  error?: string;
  variant?: 'default' | 'ott' | 'genre' | 'language';
  required?: boolean;
  maxSelections?: number;
  searchable?: boolean;
}

export const MultiSelect: React.FC<MultiSelectProps> = ({
  label,
  options,
  selected,
  onChange,
  error,
  variant = 'default',
  required = false,
  maxSelections,
  searchable = true,
}) => {
  const [searchQuery, setSearchQuery] = useState('');

  const filteredOptions = useMemo(() => {
    if (!searchQuery.trim()) {
      return options;
    }

    const needle = searchQuery.trim().toLowerCase();
    return options.filter((option) => option.name.toLowerCase().includes(needle));
  }, [options, searchQuery]);

  const handleChipClick = (id: string) => {
    if (selected.includes(id)) {
      onChange(selected.filter((s) => s !== id));
    } else {
      if (maxSelections && selected.length >= maxSelections) {
        return;
      }
      onChange([...selected, id]);
    }
  };

  return (
    <div className="space-y-3">
      <label className="block text-sm font-semibold text-brand-text">
        {label}
        {required && <span className="text-brand-accent ml-1">*</span>}
      </label>

      {searchable && options.length >= 8 && (
        <input
          type="text"
          value={searchQuery}
          onChange={(event) => setSearchQuery(event.target.value)}
          placeholder={`Search ${label.toLowerCase()}...`}
          className="w-full rounded-lg border border-slate-700 bg-slate-900/50 px-3 py-2 text-sm text-brand-text placeholder:text-brand-text-muted focus:border-brand-accent focus:outline-none"
        />
      )}

      {selected.length > 0 && (
        <div className="rounded-lg border border-slate-700/60 bg-slate-900/45 px-3 py-2">
          <p className="text-xs font-semibold uppercase tracking-[0.16em] text-brand-text-muted">Selected</p>
          <p className="mt-1 text-sm text-brand-text">
            {selected
              .map((id) => options.find((option) => option.id === id)?.name)
              .filter(Boolean)
              .join(' • ')}
          </p>
        </div>
      )}

      <div className="flex flex-wrap gap-3">
        {filteredOptions.map((option) => (
          <Chip
            key={option.id}
            id={option.id}
            label={option.name}
            selected={selected.includes(option.id)}
            onClick={handleChipClick}
            icon={option.logo || option.icon}
            variant={variant}
            disabled={Boolean(
              maxSelections && selected.length >= maxSelections && !selected.includes(option.id)
            )}
          />
        ))}
      </div>

      {filteredOptions.length === 0 && (
        <p className="text-xs text-brand-text-muted">No matches found. Try a different keyword.</p>
      )}

      {error && <p className="text-xs text-red-500 mt-2">{error}</p>}
      {maxSelections && (
        <p className="text-xs text-brand-text-muted">
          {selected.length} / {maxSelections} selected
        </p>
      )}
    </div>
  );
};

/**
 * Select Dropdown Component
 * 
 * Single-select dropdown for required options like country
 */

interface SelectOption {
  id: string;
  name: string;
}

interface SelectProps {
  label: string;
  options: SelectOption[];
  value: string;
  onChange: (value: string) => void;
  error?: string;
  required?: boolean;
  placeholder?: string;
}

export const Select: React.FC<SelectProps> = ({
  label,
  options,
  value,
  onChange,
  error,
  required = false,
  placeholder = 'Select an option...',
}) => {
  return (
    <div className="space-y-2">
      <label className="block text-sm font-semibold text-brand-text">
        {label}
        {required && <span className="text-brand-accent ml-1">*</span>}
      </label>
      <select
        value={value}
        onChange={(e) => onChange(e.target.value)}
        className={`w-full px-4 py-3 rounded-lg bg-slate-800 border-2 text-brand-text placeholder-brand-text-muted transition-all ${
          error
            ? 'border-red-500 focus:border-red-500'
            : 'border-slate-700 hover:border-slate-600 focus:border-brand-accent focus:outline-none focus:ring-1 focus:ring-brand-accent/30'
        }`}
      >
        <option value="">{placeholder}</option>
        {options.map((option) => (
          <option key={option.id} value={option.id}>
            {option.name}
          </option>
        ))}
      </select>
      {error && <p className="text-xs text-red-500 mt-1">{error}</p>}
    </div>
  );
};
