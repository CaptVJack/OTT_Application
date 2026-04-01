/**
 * API Service Layer
 * 
 * Centralized HTTP client and API endpoints for communicating with the FastAPI backend.
 * Uses axios for HTTP requests and provides type-safe interfaces for all endpoints.
 * 
 * Features:
 * - Request/response interceptors
 * - Error handling
 * - Type safety with TypeScript
 * - Base URL configuration for environment-based connection
 */

import axios, { AxiosInstance, AxiosError } from 'axios';
import {
  ApiResponse,
  UserProfile,
  PsychometricQuestion,
  AssessmentResult,
  Recommendation,
  RecommendationSet,
  Movie,
  PaginatedResponse,
} from '@/types';

// Configure base URL (defaults to proxy defined in vite.config.ts)
const API_BASE_URL = process.env.VITE_API_URL || '/api';

// Create axios instance with defaults
const axiosInstance: AxiosInstance = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor - add auth token if available
axiosInstance.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('authToken');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor - handle common errors
axiosInstance.interceptors.response.use(
  (response) => response,
  (error: AxiosError) => {
    if (error.response?.status === 401) {
      // Clear auth token and redirect to login if needed
      localStorage.removeItem('authToken');
    }
    return Promise.reject(error);
  }
);

/**
 * User Profile API endpoints
 */
export const userApi = {
  // Get or create user profile
  getProfile: async (userId: string): Promise<UserProfile> => {
    const response = await axiosInstance.get<ApiResponse<UserProfile>>(`/profile/${userId}/profile`);
    return response.data.data!;
  },

  // Update user preferences
  updatePreferences: async (userId: string, preferences: any): Promise<UserProfile> => {
    const response = await axiosInstance.put<ApiResponse<UserProfile>>(
      `/profile/${userId}/preferences`,
      preferences
    );
    return response.data.data!;
  },

  // ==================== Onboarding Flow ====================

  // Screen 1: Submit onboarding preferences
  submitOnboarding: async (onboardingData: {
    country: string;
    ott_services: string[];
    languages: string[];
    genres: string[];
    content_types: string[];
  }): Promise<any> => {
    const response = await axiosInstance.post<ApiResponse<any>>(
      '/profile/onboarding',
      onboardingData
    );
    return response.data.data!;
  },

  // Screen 2: Submit psychometric assessment
  submitPsychometric: async (userId: string, answers: any[]): Promise<any> => {
    const response = await axiosInstance.post<ApiResponse<any>>(
      '/profile/psychometric',
      {
        user_id: userId,
        answers: answers.map(a => ({
          question_id: a.question_id,
          answer_id: a.answer_id,
        })),
      }
    );
    return response.data.data!;
  },

  // Screen 3: Submit title feedback
  submitTitleFeedback: async (userId: string, feedbacks: any[]): Promise<any> => {
    const response = await axiosInstance.post<ApiResponse<any>>(
      '/profile/title-feedback',
      {
        user_id: userId,
        feedbacks: feedbacks.map(f => ({
          title: f.title,
          feedback_type: f.feedback_type,
          reason: f.reason || null,
        })),
      }
    );
    return response.data.data!;
  },

  // Screen 4: Confirm profile
  confirmProfile: async (userId: string): Promise<any> => {
    const response = await axiosInstance.post<ApiResponse<any>>(
      '/profile/confirm',
      { user_id: userId }
    );
    return response.data.data!;
  },
};

/**
 * Psychometric Assessment API endpoints
 */
export const assessmentApi = {
  // Get all psychometric questions
  getQuestions: async (): Promise<PsychometricQuestion[]> => {
    const response = await axiosInstance.get<ApiResponse<PsychometricQuestion[]>>(
      '/assessment/questions'
    );
    return response.data.data!;
  },

  // Submit assessment responses
  submitResponses: async (userId: string, result: AssessmentResult): Promise<AssessmentResult> => {
    const response = await axiosInstance.post<ApiResponse<AssessmentResult>>(
      `/assessment/submit`,
      { ...result, userId }
    );
    return response.data.data!;
  },

  // Get assessment result
  getResult: async (userId: string): Promise<AssessmentResult> => {
    const response = await axiosInstance.get<ApiResponse<AssessmentResult>>(
      `/assessment/results/${userId}`
    );
    return response.data.data!;
  },
};

/**
 * Recommendation API endpoints
 */
export const recommendationApi = {
  // Screen 5: Generate recommendations based on user profile
  generate: async (userId: string): Promise<any> => {
    const response = await axiosInstance.post<ApiResponse<any>>(
      '/recommendations',
      { user_id: userId }
    );
    return response.data.data!;
  },

  // Get saved recommendations for user
  getSaved: async (userId: string, page = 1, limit = 20): Promise<PaginatedResponse<Recommendation>> => {
    const response = await axiosInstance.get<ApiResponse<PaginatedResponse<Recommendation>>>(
      `/recommendations/saved`,
      { params: { userId, page, limit } }
    );
    return response.data.data!;
  },

  // Get recommendation set by ID
  getSet: async (setId: string): Promise<RecommendationSet> => {
    const response = await axiosInstance.get<ApiResponse<RecommendationSet>>(
      `/recommendations/${setId}`
    );
    return response.data.data!;
  },

  // Save recommendation set
  saveSet: async (userId: string, recommendations: Recommendation[]): Promise<RecommendationSet> => {
    const response = await axiosInstance.post<ApiResponse<RecommendationSet>>(
      `/recommendations/save`,
      { userId, recommendations }
    );
    return response.data.data!;
  },
};

/**
 * Feedback API endpoints
 */
export const feedbackApi = {
  // Submit feedback on a recommendation
  submitFeedback: async (userId: string, recommendationId: string, feedbackType: string, notes?: string): Promise<any> => {
    const response = await axiosInstance.post<ApiResponse<any>>(
      '/feedback',
      {
        user_id: userId,
        recommendation_id: recommendationId,
        feedback_type: feedbackType,
        notes: notes || null,
      }
    );
    return response.data.data!;
  },

  // Get feedback history
  getHistory: async (userId: string, limit = 20): Promise<any> => {
    const response = await axiosInstance.get<ApiResponse<any>>(
      `/feedback/${userId}/history`,
      { params: { limit } }
    );
    return response.data.data!;
  },

  // Mark recommendation as helpful
  markHelpful: async (recommendationId: string, userId: string): Promise<any> => {
    const response = await axiosInstance.post<ApiResponse<any>>(
      `/feedback/${recommendationId}/helpful`,
      { user_id: userId }
    );
    return response.data.data!;
  },
};

/**
 * Movies/Titles API endpoints
 */
export const movieApi = {
  // Search movies/titles
  search: async (query: string, filters?: any): Promise<PaginatedResponse<Movie>> => {
    const response = await axiosInstance.get<ApiResponse<PaginatedResponse<Movie>>>(
      `/movies/search`,
      { params: { query, ...filters } }
    );
    return response.data.data!;
  },

  // Get movie details
  getDetails: async (movieId: string): Promise<Movie> => {
    const response = await axiosInstance.get<ApiResponse<Movie>>(`/movies/${movieId}`);
    return response.data.data!;
  },

  // Get movies by genre
  getByGenre: async (genre: string, limit = 20): Promise<Movie[]> => {
    const response = await axiosInstance.get<ApiResponse<Movie[]>>(`/movies/genre/${genre}`, {
      params: { limit },
    });
    return response.data.data!;
  },

  // Get trending movies
  getTrending: async (limit = 20): Promise<Movie[]> => {
    const response = await axiosInstance.get<ApiResponse<Movie[]>>(`/movies/trending`, {
      params: { limit },
    });
    return response.data.data!;
  },
};

/**
 * Health check API
 */
export const healthApi = {
  check: async (): Promise<boolean> => {
    try {
      const response = await axiosInstance.get('/health');
      return response.status === 200;
    } catch {
      return false;
    }
  },
};

export default axiosInstance;
