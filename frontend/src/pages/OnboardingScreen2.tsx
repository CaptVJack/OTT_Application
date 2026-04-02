/**
 * Onboarding Screen 2: Psychometric Assessment
 * 
 * Day-adaptive assessment that collects:
 * - Energy level
 * - Desired emotional experience
 * - Narrative complexity preference
 * - Who user is watching with (optional)
 * - Time commitment (optional)
 * 
 * Features:
 * - Weekday/weekend adapted messaging
 * - Minimum 3/5 questions required
 * - Animated question transitions
 * - Real-time validation
 * - Beautiful card-based UI
 */

import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useRecommendationStore } from '@/store/recommendationStore';
import { OnboardingStep } from '@/types';
import { QuestionCard } from '@/components/psychometric/QuestionCard';
import { PSYCHOMETRIC_QUESTIONS, MINIMUM_QUESTIONS_REQUIRED } from '@/data/psychometricQuestions';
import {
  validatePsychometricAnswers,
  isAnswersValid,
  getAnsweredCount,
  PsychometricAnswers,
} from '@/utils/psychometricValidation';
import { getCurrentDayType, getGreeting, getDayInfo } from '@/utils/dayDetection';

export default function OnboardingScreen2() {
  const navigate = useNavigate();
  const { goToStep, completeStep, updatePreferences, getPreferences } = useRecommendationStore();

  // Get day type for adaptive messaging
  const dayType = getCurrentDayType();
  const { dayName } = getDayInfo();
  const greeting = getGreeting();

  const savedPreferences = getPreferences();

  // Initialize with previously saved psychometric answers when available.
  const initialAnswers: PsychometricAnswers =
    Object.entries((savedPreferences.psychometricAnswers || {}) as Record<string, string | number>)
      .reduce<PsychometricAnswers>((acc, [questionId, answerId]) => {
        if (typeof answerId === 'string' && answerId.trim()) {
          acc[questionId] = answerId;
        }
        return acc;
      }, {});
  
  const [answers, setAnswers] = useState<PsychometricAnswers>(initialAnswers);
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState<number>(0);
  const [isLoadingAnswers] = useState<boolean>(false);
  const [errors, setErrors] = useState<any>({});
  const [showAllQuestionsOverview, setShowAllQuestionsOverview] = useState<boolean>(false);

  const currentQuestion = PSYCHOMETRIC_QUESTIONS[currentQuestionIndex];
  const answeredCount = getAnsweredCount(answers);
  const isValid = isAnswersValid(validatePsychometricAnswers(answers));
  const progress = ((currentQuestionIndex + 1) / PSYCHOMETRIC_QUESTIONS.length) * 100;

  // Validate whenever answers change
  useEffect(() => {
    const validationErrors = validatePsychometricAnswers(answers);
    setErrors(validationErrors);
  }, [answers]);

  const handleAnswerSelect = (answerId: string) => {
    setAnswers((prev: PsychometricAnswers) => {
      const nextAnswers = {
        ...prev,
        [currentQuestion.id]: answerId,
      };

      // Persist as the user answers so revisits can restore selections.
      updatePreferences({
        psychometricAnswers: nextAnswers,
      });

      return nextAnswers;
    });
  };

  const handleNext = () => {
    if (currentQuestionIndex < PSYCHOMETRIC_QUESTIONS.length - 1) {
      setCurrentQuestionIndex((prev: number) => prev + 1);
    }
  };

  const handlePrevious = () => {
    if (currentQuestionIndex > 0) {
      setCurrentQuestionIndex((prev: number) => prev - 1);
    }
  };

  const handleContinue = () => {
    const validationErrors = validatePsychometricAnswers(answers);

    if (!isAnswersValid(validationErrors)) {
      setErrors(validationErrors);
      return;
    }

    // Save answers to store
    updatePreferences({
      psychometricAnswers: answers,
    });

    completeStep(OnboardingStep.PSYCHOMETRIC);
    goToStep(OnboardingStep.REFINE);
    navigate('/refine');
  };

  return (
    <div className="min-h-screen cinematic-page p-4 md:p-8">
      <div className="max-w-3xl mx-auto space-y-8">
        {/* Header with Progress */}
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="section-title">Build Your Tonight Profile</h1>
              <p className="text-sm text-brand-text-muted mt-2">
                {dayName} • {greeting}
              </p>
            </div>
            <div className="text-sm font-semibold text-brand-text-muted text-right">
              Step 2 of 5
              <br />
              <span className="text-xs text-brand-text-muted/70">
                {answeredCount} of {MINIMUM_QUESTIONS_REQUIRED} minimum
              </span>
            </div>
          </div>

          {/* Progress Bar */}
          <div className="space-y-2">
            <div className="w-full bg-slate-700/30 rounded-full h-2">
              <div
                className="bg-gradient-to-r from-brand-accent to-brand-secondary h-2 rounded-full transition-all duration-300"
                style={{ width: `${progress}%` }}
              />
            </div>
            <p className="text-xs text-brand-text-muted/70">
              Question {currentQuestionIndex + 1} of {PSYCHOMETRIC_QUESTIONS.length}
            </p>
          </div>
        </div>

        {/* Main Content */}
        <div className="bg-[radial-gradient(circle_at_top_left,_rgba(225,29,72,0.12),_rgba(15,23,42,0.94)_45%)] p-6 md:p-8 rounded-[28px] border border-slate-700/50 min-h-[440px] shadow-[0_28px_80px_rgba(2,6,23,0.28)]">
          {isLoadingAnswers ? (
            <div className="flex items-center justify-center h-96">
              <div className="text-center space-y-4">
                <div className="w-12 h-12 border-4 border-brand-accent/30 border-t-brand-accent rounded-full animate-spin mx-auto" />
                <p className="text-brand-text-muted">Loading assessment...</p>
              </div>
            </div>
          ) : (
            <QuestionCard
              question={currentQuestion}
              selectedAnswer={answers[currentQuestion.id]}
              onAnswerSelect={handleAnswerSelect}
              dayType={dayType}
              isRequired={currentQuestion.required}
              showOptionalNote={true}
            />
          )}
        </div>

        {/* Error Message */}
        {!isValid && <ErrorBanner error={errors} answeredCount={answeredCount} />}

        {/* Summary Section - Show when user views all questions */}
        {showAllQuestionsOverview && (
          <AnswersSummary answers={answers} questions={PSYCHOMETRIC_QUESTIONS} />
        )}

        {/* Navigation */}
        <div className="flex gap-4 flex-wrap">
          <button
            onClick={() => navigate('/onboarding')}
            className="flex-1 min-w-[160px] btn-ghost"
          >
            Back To Preferences
          </button>

          <button
            onClick={handlePrevious}
            disabled={currentQuestionIndex === 0}
            className={`flex-1 min-w-[120px] ${
              currentQuestionIndex === 0 ? 'btn-disabled' : 'btn-ghost'
            }`}
          >
            Previous
          </button>

          {currentQuestionIndex < PSYCHOMETRIC_QUESTIONS.length - 1 ? (
            <button onClick={handleNext} className="flex-1 min-w-[120px] btn-secondary">
              Next
            </button>
          ) : (
            <button
              onClick={() => setShowAllQuestionsOverview(!showAllQuestionsOverview)}
              className="flex-1 min-w-[120px] btn-secondary"
            >
              {showAllQuestionsOverview ? 'Hide Summary' : 'Review Answers'}
            </button>
          )}

          <button
            onClick={handleContinue}
            disabled={!isValid}
            className={`flex-1 min-w-[120px] ${isValid ? 'btn-primary' : 'btn-disabled'}`}
          >
            Continue
          </button>
        </div>

        {/* Help Text */}
        <p className="text-xs text-center text-brand-text-muted/70">
          💡 Answer at least {MINIMUM_QUESTIONS_REQUIRED} questions to proceed. The more signals you give us,
          the less generic the recommendations become.
        </p>
      </div>
    </div>
  );
}

/**
 * Error banner component
 */
interface ErrorBannerProps {
  error: any;
  answeredCount: number;
}

const ErrorBanner: React.FC<ErrorBannerProps> = ({ error, answeredCount }) => {
  if (!error.minAnswersRequired) return null;

  return (
    <div className="bg-red-500/15 border border-red-500/50 rounded-lg p-4 space-y-2">
      <p className="text-sm font-semibold text-red-400">⚠️ {error.message}</p>
      <p className="text-xs text-red-400/80">
        You've answered {answeredCount} question{answeredCount !== 1 ? 's' : ''}. 
        Please answer more before continuing.
      </p>
    </div>
  );
};

/**
 * Summary of all answers
 */

interface AnswersSummaryProps {
  answers: PsychometricAnswers;
  questions: typeof PSYCHOMETRIC_QUESTIONS;
}

const AnswersSummary: React.FC<AnswersSummaryProps> = ({ answers, questions }) => {
  return (
    <div className="bg-gradient-to-r from-brand-accent/10 to-brand-secondary/10 border border-brand-accent/30 rounded-lg p-6 space-y-4 animate-slide-up">
      <p className="text-sm font-semibold text-brand-text">✨ Your Answers</p>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {questions.map((question) => {
          const answer = answers[question.id];
          const answerOption = question.answers.find((a) => a.id === answer);

          return (
            <div key={question.id} className="space-y-1">
              <p className="text-xs font-medium text-brand-text-muted uppercase">{question.id}</p>
              {answer ? (
                <p className="text-sm font-medium text-brand-text">
                  {answerOption?.icon} {answerOption?.label}
                </p>
              ) : (
                <p className="text-sm text-brand-text-muted italic">Not answered</p>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
};
