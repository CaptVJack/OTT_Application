/**
 * Psychometric Assessment Page
 * 
 * Presents questions to understand user preferences and personality
 * related to movie consumption. Results inform initial recommendations.
 */

import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useRecommendationStore } from '@/store/recommendationStore';
import { assessmentApi } from '@/services/api';
import { PsychometricQuestion, OnboardingStep } from '@/types';

export default function PsychometricPage() {
  const navigate = useNavigate();
  const { goToStep, completeStep, setAssessmentResult, setLoading, setError } =
    useRecommendationStore();

  const [questions, setQuestions] = useState<PsychometricQuestion[]>([]);
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0);
  const [responses, setResponses] = useState<Record<string, number | string>>({});
  const [isLoading, setIsLoading] = useState(true);

  // Load questions on mount
  useEffect(() => {
    const loadQuestions = async () => {
      try {
        const data = await assessmentApi.getQuestions();
        setQuestions(data);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to load assessment');
      } finally {
        setIsLoading(false);
      }
    };

    loadQuestions();
  }, [setError]);

  const currentQuestion = questions[currentQuestionIndex];
  const isLastQuestion = currentQuestionIndex === questions.length - 1;
  const progress = ((currentQuestionIndex + 1) / questions.length) * 100;

  const handleResponse = (value: number | string) => {
    setResponses((prev) => ({
      ...prev,
      [currentQuestion.id]: value,
    }));

    // Auto-advance if not last question
    if (!isLastQuestion) {
      setTimeout(() => {
        setCurrentQuestionIndex((prev) => prev + 1);
      }, 300);
    }
  };

  const handleNext = () => {
    if (currentQuestionIndex < questions.length - 1) {
      setCurrentQuestionIndex((prev) => prev + 1);
    }
  };

  const handlePrevious = () => {
    if (currentQuestionIndex > 0) {
      setCurrentQuestionIndex((prev) => prev - 1);
    }
  };

  const handleComplete = async () => {
    try {
      setLoading(true);
      
      // Format responses for API
      const psychometricResponses = Object.entries(responses).map(([questionId, value]) => ({
        questionId,
        value,
        timestamp: new Date().toISOString(),
      }));

      // Mock assessment result - replace with actual API call when available
      const result = {
        userId: 'temp-user', // Will be replaced with actual user ID
        responses: psychometricResponses,
        discoveredGenreAffinities: [
          { genre: 'Drama', score: 85 },
          { genre: 'Thriller', score: 72 },
          { genre: 'Adventure', score: 65 },
        ],
        personalityTraits: [],
      };

      setAssessmentResult(result);
      completeStep(OnboardingStep.PSYCHOMETRIC);
      goToStep(OnboardingStep.REFINE);
      navigate('/preferences');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to submit assessment');
    } finally {
      setLoading(false);
    }
  };

  if (isLoading) {
    return (
      <div className="min-h-screen cinematic-page flex items-center justify-center">
        <div className="text-center space-y-4">
          <div className="w-12 h-12 border-4 border-brand-accent/30 border-t-brand-accent rounded-full animate-spin mx-auto" />
          <p className="text-brand-text-muted">Loading assessment...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen cinematic-page p-4 md:p-8 flex flex-col">
      {/* Header with progress */}
      <div className="max-w-2xl mx-auto w-full space-y-6">
        <h1 className="section-title">Let's Learn About Your Taste</h1>
        
        {/* Progress bar */}
        <div className="space-y-2">
          <div className="flex justify-between text-sm text-brand-text-muted">
            <span>Question {currentQuestionIndex + 1} of {questions.length}</span>
            <span>{Math.round(progress)}%</span>
          </div>
          <div className="w-full bg-slate-700/50 rounded-full h-2">
            <div
              className="bg-gradient-to-r from-brand-accent to-brand-secondary h-2 rounded-full transition-all duration-300"
              style={{ width: `${progress}%` }}
            />
          </div>
        </div>
      </div>

      {/* Question Card */}
      {currentQuestion && (
        <div className="max-w-2xl mx-auto w-full flex-1 flex items-center py-12">
          <div className="space-y-8 w-full animate-slide-up">
            <div className="space-y-4">
              <h2 className="text-2xl font-semibold text-brand-text">{currentQuestion.question}</h2>
            </div>

            {/* Question options based on type */}
            <div className="space-y-3">
              {currentQuestion.type === 'likert' && currentQuestion.options && (
                <div className="flex gap-2 flex-wrap">
                  {currentQuestion.options.map((option, idx) => (
                    <button
                      key={idx}
                      onClick={() => handleResponse(idx + 1)}
                      className={`px-4 py-3 rounded-lg font-medium transition-all ${
                        responses[currentQuestion.id] === idx + 1
                          ? 'bg-brand-accent text-white'
                          : 'bg-slate-700/50 text-brand-text hover:bg-slate-700'
                      }`}
                    >
                      {option}
                    </button>
                  ))}
                </div>
              )}

              {currentQuestion.type === 'multiple-choice' && currentQuestion.options && (
                <div className="space-y-2">
                  {currentQuestion.options.map((option, idx) => (
                    <button
                      key={idx}
                      onClick={() => handleResponse(option)}
                      className={`w-full text-left px-4 py-3 rounded-lg border-2 transition-all ${
                        responses[currentQuestion.id] === option
                          ? 'border-brand-accent bg-brand-accent/10 text-brand-text'
                          : 'border-slate-700 bg-slate-800/50 text-brand-text hover:border-slate-600'
                      }`}
                    >
                      {option}
                    </button>
                  ))}
                </div>
              )}

              {currentQuestion.type === 'slider' && (
                <div className="space-y-4">
                  <input
                    type="range"
                    min={currentQuestion.minValue || 0}
                    max={currentQuestion.maxValue || 10}
                    value={responses[currentQuestion.id] || 5}
                    onChange={(e) => handleResponse(parseInt(e.target.value))}
                    className="w-full"
                  />
                  <div className="flex justify-between text-sm text-brand-text-muted">
                    <span>{currentQuestion.minLabel || 'Not at all'}</span>
                    <span className="text-brand-accent font-semibold">{responses[currentQuestion.id] || 5}</span>
                    <span>{currentQuestion.maxLabel || 'Very much'}</span>
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      {/* Navigation */}
      <div className="max-w-2xl mx-auto w-full flex gap-4 mt-12">
        <button
          onClick={handlePrevious}
          disabled={currentQuestionIndex === 0}
          className={`flex-1 ${currentQuestionIndex === 0 ? 'btn-disabled' : 'btn-ghost'}`}
        >
          Previous
        </button>
        {!isLastQuestion ? (
          <button onClick={handleNext} className="flex-1 btn-primary">
            Next
          </button>
        ) : (
          <button onClick={handleComplete} className="flex-1 btn-primary">
            Complete Assessment
          </button>
        )}
      </div>
    </div>
  );
}
