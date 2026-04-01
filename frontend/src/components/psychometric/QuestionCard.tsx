/**
 * Question Card Component
 * 
 * Displays a single psychometric question with multiple answer options
 * as large, interactive cards with icons and descriptions
 */

import React from 'react';
import { PsychometricQuestion, QuestionAnswer, getQuestionText } from '@/data/psychometricQuestions';
import { DayType } from '@/utils/dayDetection';

interface QuestionCardProps {
  question: PsychometricQuestion;
  selectedAnswer: string | undefined;
  onAnswerSelect: (answerId: string) => void;
  dayType: DayType;
  isRequired?: boolean;
  showOptionalNote?: boolean;
}

export const QuestionCard: React.FC<QuestionCardProps> = ({
  question,
  selectedAnswer,
  onAnswerSelect,
  dayType,
  isRequired = true,
  showOptionalNote = false,
}) => {
  const { question: questionText, subtitle } = getQuestionText(question, dayType);
  const categoryLabel = question.category.replace(/-/g, ' ');

  return (
    <div className="space-y-8 animate-slide-up">
      {/* Question Header */}
      <div className="space-y-4">
        <div className="flex items-start justify-between gap-4 flex-wrap">
          <div className="flex-1 space-y-3">
            <div className="flex items-center gap-3 flex-wrap">
              <span className="inline-flex items-center rounded-full border border-brand-accent/40 bg-brand-accent/10 px-3 py-1 text-[11px] font-semibold uppercase tracking-[0.24em] text-brand-accent">
                Mission {categoryLabel}
              </span>
              <span className="inline-flex items-center rounded-full border border-slate-600/60 bg-slate-800/70 px-3 py-1 text-[11px] font-medium uppercase tracking-[0.18em] text-brand-text-muted">
                {dayType}
              </span>
            </div>
            <h2 className="text-3xl font-bold leading-tight text-brand-text md:text-4xl">{questionText}</h2>
            {subtitle && <p className="max-w-2xl text-sm text-brand-text-muted md:text-base">{subtitle}</p>}
          </div>
          {!isRequired && (
            <div className="px-3 py-1.5 rounded-full bg-brand-secondary/20 text-brand-secondary text-xs font-semibold whitespace-nowrap mt-1">
              Optional
            </div>
          )}
        </div>

        {showOptionalNote && !isRequired && (
          <p className="text-xs text-brand-text-muted/80 italic">
            ℹ️ This is optional but helps improve recommendations
          </p>
        )}

        {question.helpText && (
          <p className="text-sm text-brand-text-muted bg-gradient-to-r from-slate-800/80 to-slate-900/40 rounded-2xl p-4 border border-slate-700/50 shadow-[0_12px_40px_rgba(2,6,23,0.25)]">
            {question.helpText}
          </p>
        )}
      </div>

      {/* Answer Options */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
        {question.answers.map((answer) => (
          <AnswerButton
            key={answer.id}
            answer={answer}
            selected={selectedAnswer === answer.id}
            onClick={() => onAnswerSelect(answer.id)}
          />
        ))}
      </div>
    </div>
  );
};

/**
 * Individual answer button/card
 */

interface AnswerButtonProps {
  answer: QuestionAnswer;
  selected: boolean;
  onClick: () => void;
}

const AnswerButton: React.FC<AnswerButtonProps> = ({ answer, selected, onClick }) => {
  return (
    <button
      type="button"
      onClick={onClick}
      className={`relative overflow-hidden p-5 rounded-2xl border-2 transition-all text-left space-y-3 group min-h-[136px] ${
        selected
          ? 'border-brand-accent bg-[radial-gradient(circle_at_top_left,_rgba(225,29,72,0.22),_rgba(15,23,42,0.95))] shadow-[0_18px_45px_rgba(225,29,72,0.22)] -translate-y-0.5'
          : 'border-slate-700 bg-[linear-gradient(180deg,rgba(30,41,59,0.7),rgba(15,23,42,0.88))] hover:border-slate-500 hover:-translate-y-0.5 hover:shadow-[0_16px_35px_rgba(15,23,42,0.3)]'
      }`}
      aria-pressed={selected}
    >
      <div className="absolute inset-x-0 top-0 h-px bg-gradient-to-r from-transparent via-white/20 to-transparent" />

      {/* Icon and Label */}
      <div className="flex items-start justify-between gap-3">
        <div className="flex items-start gap-3 flex-1">
          {answer.icon && <span className="text-3xl leading-none mt-0.5">{answer.icon}</span>}
          <div className="flex-1">
            <h3 className={`font-semibold text-base transition-colors ${
              selected ? 'text-brand-accent' : 'text-brand-text group-hover:text-brand-text'
            }`}>
              {answer.label}
            </h3>
            {answer.description && (
              <p className={`mt-1 text-sm leading-relaxed transition-colors ${
                selected ? 'text-brand-accent/80' : 'text-brand-text-muted group-hover:text-brand-text-muted/80'
              }`}>
                {answer.description}
              </p>
            )}
          </div>
        </div>
        {selected && (
          <div className="flex-shrink-0 w-7 h-7 rounded-full bg-brand-accent flex items-center justify-center text-white font-bold text-sm shadow-lg shadow-brand-accent/40">
            ✓
          </div>
        )}
      </div>

      <div className="flex items-center justify-between pt-1 text-[11px] uppercase tracking-[0.18em]">
        <span className={selected ? 'text-brand-accent/80' : 'text-brand-text-muted/60'}>
          Tap to choose
        </span>
        {typeof answer.score === 'number' && (
          <span className={selected ? 'text-brand-accent/80' : 'text-brand-text-muted/60'}>
            Signal {answer.score}
          </span>
        )}
      </div>
    </button>
  );
};

/**
 * Loading state for questions
 */
export const QuestionSkeletonLoader: React.FC = () => {
  return (
    <div className="space-y-6">
      <div className="space-y-3">
        <div className="h-8 bg-slate-700/50 rounded-lg w-3/4 animate-pulse" />
        <div className="h-4 bg-slate-700/50 rounded-lg w-1/2 animate-pulse" />
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
        {Array.from({ length: 4 }).map((_, i) => (
          <div key={i} className="h-24 bg-slate-700/50 rounded-lg animate-pulse" />
        ))}
      </div>
    </div>
  );
};
