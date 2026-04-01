/**
 * Configuration for psychometric assessment questions
 * 
 * Each question has weekday and weekend variants with different phrasing
 * but same core intent and answer options
 */

import { DayType } from '@/utils/dayDetection';

export interface QuestionAnswer {
  id: string;
  label: string;
  description?: string;
  icon?: string;
  score?: number; // For future recommendation algorithm
}

export interface PsychometricQuestion {
  id: string;
  category:
    | 'energy'
    | 'emotion'
    | 'complexity'
    | 'watching-with'
    | 'time'
    | 'pace'
    | 'discovery'
    | 'subtitle';
  required: boolean; // At least 3 of 5 must be answered
  
  // Weekday variant
  weekdayQuestion: string;
  weekdaySubtitle?: string;
  
  // Weekend variant
  weekendQuestion: string;
  weekendSubtitle?: string;
  
  // Shared
  answers: QuestionAnswer[];
  helpText?: string;
}

/**
 * Get the appropriate question text based on day type
 */
export const getQuestionText = (
  question: PsychometricQuestion,
  dayType: DayType
): { question: string; subtitle?: string } => {
  if (dayType === 'weekend') {
    return {
      question: question.weekendQuestion,
      subtitle: question.weekendSubtitle,
    };
  } else {
    return {
      question: question.weekdayQuestion,
      subtitle: question.weekdaySubtitle,
    };
  }
};

/**
 * Assessment questions configuration
 */
export const PSYCHOMETRIC_QUESTIONS: PsychometricQuestion[] = [
  {
    id: 'energy-level',
    category: 'energy',
    required: true,
    weekdayQuestion: "How's your energy level after work?",
    weekdaySubtitle: "Be honest - it's been a long day",
    weekendQuestion: "What's your energy level today?",
    weekendSubtitle: 'Ready to go or just chilling?',
    helpText: 'This helps us match content to your current vibe',
    answers: [
      {
        id: 'exhausted',
        label: '😴 Exhausted',
        description: 'I need something light and easy',
        icon: '😴',
        score: 1,
      },
      {
        id: 'tired',
        label: '🪴 Tired',
        description: 'Low energy, but interested',
        icon: '🪴',
        score: 2,
      },
      {
        id: 'neutral',
        label: '😐 Neutral',
        description: 'Normal, just want to relax',
        icon: '😐',
        score: 3,
      },
      {
        id: 'energetic',
        label: '⚡ Energetic',
        description: 'Ready for something engaging',
        icon: '⚡',
        score: 4,
      },
      {
        id: 'hyper',
        label: '🚀 Hyper',
        description: 'I want action and excitement',
        icon: '🚀',
        score: 5,
      },
    ],
  },
  {
    id: 'emotional-vibe',
    category: 'emotion',
    required: true,
    weekdayQuestion: 'What emotional experience do you want to escape into?',
    weekdaySubtitle: "You've earned it",
    weekendQuestion: 'What emotional journey appeals to you?',
    weekendSubtitle: 'What will make you feel good?',
    helpText: 'This shapes the tone and style of recommendations',
    answers: [
      {
        id: 'comfort',
        label: '🤗 Comfort',
        description: 'Something warm and familiar',
        icon: '🤗',
        score: 1,
      },
      {
        id: 'laugh',
        label: '😂 Laugh',
        description: 'I need a good laugh',
        icon: '😂',
        score: 2,
      },
      {
        id: 'inspired',
        label: '✨ Inspired',
        description: 'Uplift and motivate me',
        icon: '✨',
        score: 3,
      },
      {
        id: 'thrilled',
        label: '🎢 Thrilled',
        description: 'Excitement and surprises',
        icon: '🎢',
        score: 4,
      },
      {
        id: 'profound',
        label: '🧠 Profound',
        description: 'Deep, thought-provoking content',
        icon: '🧠',
        score: 5,
      },
    ],
  },
  {
    id: 'pace-craving',
    category: 'pace',
    required: true,
    weekdayQuestion: 'What pacing wins tonight: slow burn or instant hook?',
    weekdaySubtitle: 'Choose the tempo your brain can actually handle',
    weekendQuestion: 'What pacing sounds fun right now?',
    weekendSubtitle: 'Slow immersion or full-send momentum?',
    helpText: 'We use this to balance slow dramas, breezy comfort picks, and fast thrillers.',
    answers: [
      {
        id: 'slow-burn',
        label: '🕯️ Slow Burn',
        description: 'Give me atmosphere and a patient build-up',
        icon: '🕯️',
        score: 1,
      },
      {
        id: 'steady',
        label: '🚶 Steady',
        description: 'Balanced pacing with room to settle in',
        icon: '🚶',
        score: 2,
      },
      {
        id: 'snappy',
        label: '⚡ Snappy',
        description: 'Keep things moving and interesting',
        icon: '⚡',
        score: 3,
      },
      {
        id: 'full-throttle',
        label: '🏎️ Full Throttle',
        description: 'Hook me instantly and do not let go',
        icon: '🏎️',
        score: 4,
      },
    ],
  },
  {
    id: 'narrative-complexity',
    category: 'complexity',
    required: true,
    weekdayQuestion: 'Do you have the mental bandwidth for complex storytelling?',
    weekdaySubtitle: 'Energy matters here',
    weekendQuestion: 'How complex should the story be?',
    weekendSubtitle: 'Plot depth and narrative layers',
    helpText: 'Complex stories have intricate plots and multiple timelines',
    answers: [
      {
        id: 'simple',
        label: '📺 Simple',
        description: 'Straightforward, easy to follow',
        icon: '📺',
        score: 1,
      },
      {
        id: 'moderate',
        label: '🎬 Moderate',
        description: 'Some plot twists but clear',
        icon: '🎬',
        score: 2,
      },
      {
        id: 'complex',
        label: '🧩 Complex',
        description: 'Intricate plots I can dig into',
        icon: '🧩',
        score: 3,
      },
      {
        id: 'very-complex',
        label: '🔮 Very Complex',
        description: 'Multi-layered, cerebral storytelling',
        icon: '🔮',
        score: 4,
      },
    ],
  },
  {
    id: 'discovery-mode',
    category: 'discovery',
    required: true,
    weekdayQuestion: 'Do you want a safe hit or a surprise pick?',
    weekdaySubtitle: 'Classic comfort vs. adventurous discovery',
    weekendQuestion: 'How adventurous are you feeling with tonight’s pick?',
    weekendSubtitle: 'Trusted favorite or hidden gem energy?',
    helpText: 'This helps us decide between mainstream crowd-pleasers and less obvious gems.',
    answers: [
      {
        id: 'comfort-pick',
        label: '🛋️ Comfort Pick',
        description: 'Keep it familiar and reliable',
        icon: '🛋️',
        score: 1,
      },
      {
        id: 'balanced-mix',
        label: '🎯 Balanced Mix',
        description: 'Mostly safe, with a little freshness',
        icon: '🎯',
        score: 2,
      },
      {
        id: 'surprise-me',
        label: '🎁 Surprise Me',
        description: 'I want something less obvious',
        icon: '🎁',
        score: 3,
      },
      {
        id: 'deep-cut',
        label: '🧭 Deep Cut',
        description: 'Find me the bold, niche, or overlooked gem',
        icon: '🧭',
        score: 4,
      },
    ],
  },
  {
    id: 'watching-with',
    category: 'watching-with',
    required: false,
    weekdayQuestion: 'Are you watching alone or with someone?',
    weekdaySubtitle: 'This affects content suitability',
    weekendQuestion: 'Who are you watching with?',
    weekendSubtitle: 'This helps match the right vibe',
    helpText: 'Optional - helps us pick family-friendly or adult content',
    answers: [
      {
        id: 'alone',
        label: '🎧 Alone',
        description: 'Just me and the screen',
        icon: '🎧',
      },
      {
        id: 'partner',
        label: '💑 Partner',
        description: 'Watching with my significant other',
        icon: '💑',
      },
      {
        id: 'friends',
        label: '👥 Friends',
        description: 'Group watch with friends',
        icon: '👥',
      },
      {
        id: 'family',
        label: '👨‍👩‍👧‍👦 Family',
        description: 'Family time (all ages)',
        icon: '👨‍👩‍👧‍👦',
      },
      {
        id: 'kids',
        label: '👶 Kids',
        description: 'Watching with children',
        icon: '👶',
      },
    ],
  },
  {
    id: 'time-commitment',
    category: 'time',
    required: true,
    weekdayQuestion: 'How much time can you dedicate?',
    weekdaySubtitle: 'Work morning comes early',
    weekendQuestion: 'How long are you planning to watch?',
    weekendSubtitle: 'All day binge or bite-sized?',
    helpText: 'Optional - helps match episode lengths and series depth',
    answers: [
      {
        id: 'short',
        label: '⏱️ Quick',
        description: 'Under 30 minutes (short films/sketches)',
        icon: '⏱️',
      },
      {
        id: 'medium',
        label: '📺 Medium',
        description: '30-90 minutes (a movie or 2 episodes)',
        icon: '📺',
      },
      {
        id: 'long',
        label: '🎬 Long',
        description: '2-3 hours (full movie or series)',
        icon: '🎬',
      },
      {
        id: 'binge',
        label: '🔥 Binge Mode',
        description: 'I can go all day/night',
        icon: '🔥',
      },
    ],
  },
  {
    id: 'subtitle-readiness',
    category: 'subtitle',
    required: false,
    weekdayQuestion: 'How ready are you for subtitles tonight?',
    weekdaySubtitle: 'Eyes-on-screen vs laid-back viewing',
    weekendQuestion: 'Would you enjoy subtitles right now?',
    weekendSubtitle: 'Open to global picks or keep it easy?',
    helpText: 'This helps us widen or narrow international recommendations.',
    answers: [
      {
        id: 'dub-only',
        label: '🔈 Keep It Easy',
        description: 'Prefer minimal reading tonight',
        icon: '🔈',
        score: 1,
      },
      {
        id: 'some-subtitles',
        label: '🌍 Open Enough',
        description: 'Subtitles are fine if the payoff is worth it',
        icon: '🌍',
        score: 2,
      },
      {
        id: 'bring-it-on',
        label: '🎬 Bring It On',
        description: 'International picks are absolutely welcome',
        icon: '🎬',
        score: 3,
      },
    ],
  },
];

/**
 * Get required questions
 */
export const getRequiredQuestions = (): PsychometricQuestion[] => {
  return PSYCHOMETRIC_QUESTIONS.filter((q) => q.required);
};

/**
 * Get optional questions
 */
export const getOptionalQuestions = (): PsychometricQuestion[] => {
  return PSYCHOMETRIC_QUESTIONS.filter((q) => !q.required);
};

/**
 * Minimum required questions
 */
export const MINIMUM_QUESTIONS_REQUIRED = 5;
