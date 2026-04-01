/**
 * Validation logic for psychometric assessment screen
 */

import { MINIMUM_QUESTIONS_REQUIRED } from '@/data/psychometricQuestions';

export interface PsychometricAnswers {
  [questionId: string]: string; // questionId -> answerId
}

export interface PsychometricValidationError {
  minAnswersRequired: boolean;
  requiredQuestionsUnanswered?: string[];
  message?: string;
}

/**
 * Validate psychometric answers
 * 
 * Requirements:
 * - At least the configured minimum number of questions must be answered
 * 
 * @param answers - Map of question IDs to answer IDs
 * @returns Validation result with errors if any
 */
export const validatePsychometricAnswers = (
  answers: PsychometricAnswers
): PsychometricValidationError => {
  const answerCount = Object.keys(answers).filter((key) => answers[key]).length;

  if (answerCount < MINIMUM_QUESTIONS_REQUIRED) {
    return {
      minAnswersRequired: true,
      message: `Please answer at least ${MINIMUM_QUESTIONS_REQUIRED} questions (you've answered ${answerCount})`,
    };
  }

  return {
    minAnswersRequired: false,
  };
};

/**
 * Check if answers are valid
 */
export const isAnswersValid = (errors: PsychometricValidationError): boolean => {
  return !errors.minAnswersRequired;
};

/**
 * Get number of answered questions
 */
export const getAnsweredCount = (answers: PsychometricAnswers): number => {
  return Object.values(answers).filter((answer) => answer && answer.trim() !== '').length;
};
