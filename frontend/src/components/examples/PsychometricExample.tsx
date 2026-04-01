/**
 * Example: Psychometric Assessment Component
 * 
 * Demonstrates:
 * - Collecting assessment responses
 * - Computing results from responses
 * - Storing assessments in the store
 * - Deriving personality traits and mood recommendations
 * 
 * Collects responses to questions about:
 * - Current mood and energy
 * - Time available
 * - Social context
 * - Attention span
 */

import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useRecommendationStore } from '@/store/recommendationStore';
import {
  OnboardingStep,
  PsychometricResponse,
  AssessmentResult,
  GenreAffinity,
} from '@/types';

interface Question {
  id: string;
  text: string;
  type: 'slider' | 'multiple-choice';
  min?: number;
  max?: number;
  options?: string[];
  minLabel?: string;
  maxLabel?: string;
}

const PsychometricExample: React.FC = () => {
  const navigate = useNavigate();
  const {
    onboarding,
    setAssessmentResult,
    completeStep,
    goToStep,
  } = useRecommendationStore();

  // ========== ASSESSMENT QUESTIONS ==========
  const ASSESSMENT_QUESTIONS: Question[] = [
    {
      id: 'energy',
      text: 'How would you rate your energy level right now?',
      type: 'slider',
      min: 1,
      max: 10,
      minLabel: 'Very tired',
      maxLabel: 'Very energetic',
    },
    {
      id: 'mood',
      text: 'How would you describe your current emotional mood?',
      type: 'slider',
      min: 1,
      max: 10,
      minLabel: 'Sad/serious',
      maxLabel: 'Happy/upbeat',
    },
    {
      id: 'time',
      text: 'How much time do you have available?',
      type: 'multiple-choice',
      options: ['Less than 1 hour', '1-2 hours', '2+ hours'],
    },
    {
      id: 'context',
      text: 'Who will you be watching with?',
      type: 'multiple-choice',
      options: ['Alone', 'Partner', 'Friends', 'Family', 'Kids'],
    },
    {
      id: 'focus',
      text: 'What is your attention span like today?',
      type: 'slider',
      min: 1,
      max: 10,
      minLabel: 'Scattered',
      maxLabel: 'Very focused',
    },
  ];

  // ========== LOCAL STATE ==========
  const [responses, setResponses] = useState<Record<string, number | string>>({});
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0);

  // ========== HELPER FUNCTIONS ==========

  /**
   * Compute personality traits and genre affinities from responses
   */
  const computeAssessmentResult = (): AssessmentResult => {
    const energy = Number(responses['energy']) || 5;
    const mood = Number(responses['mood']) || 5;
    const time = responses['time'] as string;
    const focus = Number(responses['focus']) || 5;

    // Derive personality traits
    const traits: string[] = [];
    if (energy < 4) traits.push('low-energy');
    if (energy > 7) traits.push('high-energy');
    if (mood < 4) traits.push('contemplative');
    if (mood > 7) traits.push('upbeat');
    if (focus > 7) traits.push('focused');
    if (time === 'Less than 1 hour') traits.push('time-conscious');

    // Derive genre affinities based on mood/energy
    const affinities: GenreAffinity[] = [];
    
    if (energy < 4) {
      // Low energy: recommend slower, thoughtful content
      affinities.push({ genre: 'Drama', score: 85 });
      affinities.push({ genre: 'Comedy', score: 70 });
    }
    if (energy > 7) {
      // High energy: recommend action, dynamic content
      affinities.push({ genre: 'Action', score: 85 });
      affinities.push({ genre: 'Sci-Fi', score: 80 });
    }
    if (mood < 4) {
      // Sad mood: recommend uplifting or emotionally resonant
      affinities.push({ genre: 'Drama', score: 80 });
      affinities.push({ genre: 'Animation', score: 75 });
    }
    if (mood > 7) {
      // Happy mood: recommend light, fun content
      affinities.push({ genre: 'Comedy', score: 85 });
      affinities.push({ genre: 'Animation', score: 75 });
    }

    return {
      userId: 'current-user', // Would come from auth in real app
      responses: Object.entries(responses).map(([qId, value]) => ({
        questionId: qId,
        value,
        timestamp: new Date().toISOString(),
      })),
      discoveredGenreAffinities: affinities,
      personalityTraits: traits,
      recommendedMoodTags: computeMoodTags(energy, mood),
    };
  };

  /**
   * Compute mood tags based on assessment
   */
  const computeMoodTags = (energy: number, mood: number): string[] => {
    const tags: string[] = [];
    if (energy < 4) tags.push('relaxing');
    if (energy > 7) tags.push('adrenaline-rush');
    if (mood < 4) tags.push('cathartic');
    if (mood > 7) tags.push('feel-good');
    return tags;
  };

  /**
   * Handle moving to next question (or submit if last)
   */
  const handleNext = () => {
    const currentQuestion = ASSESSMENT_QUESTIONS[currentQuestionIndex];
    
    if (!responses[currentQuestion.id]) {
      alert('Please answer the current question');
      return;
    }

    if (currentQuestionIndex < ASSESSMENT_QUESTIONS.length - 1) {
      setCurrentQuestionIndex(currentQuestionIndex + 1);
    } else {
      handleSubmit();
    }
  };

  /**
   * Handle form submission
   */
  const handleSubmit = () => {
    const result = computeAssessmentResult();
    
    // Store assessment result
    setAssessmentResult(result);
    
    // Mark step completed
    completeStep(OnboardingStep.PSYCHOMETRIC);
    
    // Navigate to next step
    goToStep(OnboardingStep.REFINE);
    navigate('/refine');
  };

  // ========== CURRENT QUESTION ==========
  const currentQuestion = ASSESSMENT_QUESTIONS[currentQuestionIndex];

  // ========== RENDER ==========

  return (
    <div className="assessment-container max-w-2xl mx-auto p-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-2">Understand Your Preferences</h1>
        <p className="text-gray-600">
          Answer a few questions about your current mood and preferences
        </p>
      </div>

      {/* ========== PROGRESS BAR ========== */}
      <div className="mb-8">
        <div className="flex justify-between mb-2 text-sm">
          <span>Question {currentQuestionIndex + 1} of {ASSESSMENT_QUESTIONS.length}</span>
          <span>{Math.round(((currentQuestionIndex + 1) / ASSESSMENT_QUESTIONS.length) * 100)}%</span>
        </div>
        <div className="w-full bg-gray-200 rounded-full h-2">
          <div
            className="bg-blue-600 h-2 rounded-full transition-all"
            style={{
              width: `${((currentQuestionIndex + 1) / ASSESSMENT_QUESTIONS.length) * 100}%`,
            }}
          />
        </div>
      </div>

      <form onSubmit={(e) => e.preventDefault()} className="space-y-8">
        {/* ========== QUESTION DISPLAY ========== */}
        <section className="bg-white p-6 rounded-lg border border-gray-200">
          <h2 className="text-xl font-semibold mb-6">{currentQuestion.text}</h2>

          {currentQuestion.type === 'slider' && (
            <div className="space-y-4">
              <input
                type="range"
                min={currentQuestion.min || 1}
                max={currentQuestion.max || 10}
                value={responses[currentQuestion.id] || 5}
                onChange={(e) =>
                  setResponses({
                    ...responses,
                    [currentQuestion.id]: Number(e.target.value),
                  })
                }
                className="w-full h-2 bg-gray-200 rounded-lg appearance-none cursor-pointer"
              />
              <div className="flex justify-between text-sm text-gray-500">
                <span>{currentQuestion.minLabel || 'Low'}</span>
                <span className="font-semibold text-lg">
                  {responses[currentQuestion.id] || 5}
                </span>
                <span>{currentQuestion.maxLabel || 'High'}</span>
              </div>
            </div>
          )}

          {currentQuestion.type === 'multiple-choice' && (
            <div className="space-y-3">
              {currentQuestion.options?.map((option) => (
                <label key={option} className="flex items-center p-4 border rounded-lg cursor-pointer hover:bg-gray-50">
                  <input
                    type="radio"
                    name={currentQuestion.id}
                    value={option}
                    checked={responses[currentQuestion.id] === option}
                    onChange={(e) =>
                      setResponses({
                        ...responses,
                        [currentQuestion.id]: e.target.value,
                      })
                    }
                    className="w-4 h-4 mr-3"
                  />
                  <span>{option}</span>
                </label>
              ))}
            </div>
          )}
        </section>

        {/* ========== BUTTONS ========== */}
        <div className="flex gap-4">
          <button
            type="button"
            onClick={() => setCurrentQuestionIndex(Math.max(0, currentQuestionIndex - 1))}
            disabled={currentQuestionIndex === 0}
            className="px-6 py-3 border border-gray-300 rounded-lg hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Previous
          </button>
          <button
            type="button"
            onClick={handleNext}
            className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
          >
            {currentQuestionIndex === ASSESSMENT_QUESTIONS.length - 1
              ? 'Continue'
              : 'Next'}
          </button>
        </div>
      </form>
    </div>
  );
};

export default PsychometricExample;
