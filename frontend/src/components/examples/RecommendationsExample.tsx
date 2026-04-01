/**
 * Example: Recommendations Display Component
 * 
 * Demonstrates:
 * - Reading recommendations from store
 * - Displaying recommendation cards
 * - Using recommendation explanations
 * - Querying store state with selectors
 * - Navigation between routes
 * 
 * Features:
 * - Shows top 10 recommendations
 * - Displays match scores and explanations
 * - Shows available streaming services
 */

import React, { useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useRecommendationStore } from '@/store/recommendationStore';
import { Recommendation } from '@/types';

const RecommendationsExample: React.FC = () => {
  const navigate = useNavigate();
  
  // ========== STORE ACCESS ==========
  const {
    recommendations,
    loading,
    error,
    getRecommendations,
    reset,
  } = useRecommendationStore();

  // ========== EFFECTS ==========

  /**
   * In a real app, this is where you'd fetch recommendations
   * after completing the onboarding/assessment flow
   */
  useEffect(() => {
    // Example: Mock data (in real app, call API here)
    if (recommendations.length === 0) {
      // Simulating API call
      console.log('Recommendations would be fetched here from /api/recommendations');
    }
  }, []);

  // ========== EVENT HANDLERS ==========

  /**
   * Reset everything and start over
   */
  const handleStartOver = () => {
    reset();
    navigate('/onboarding');
  };

  /**
   * Show streaming service link
   */
  const handleWatch = (url: string) => {
    window.open(url, '_blank');
  };

  // ========== RENDER STATES ==========

  if (loading) {
    return (
      <div className="flex justify-center items-center min-h-screen">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4" />
          <p className="text-gray-600">Finding perfect recommendations for you...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="max-w-2xl mx-auto p-8">
        <div className="bg-red-50 border border-red-200 rounded-lg p-6">
          <h2 className="text-xl font-bold text-red-800 mb-2">Error Loading Recommendations</h2>
          <p className="text-red-700 mb-4">{error}</p>
          <button
            onClick={handleStartOver}
            className="px-6 py-3 bg-red-600 text-white rounded-lg hover:bg-red-700"
          >
            Try Again
          </button>
        </div>
      </div>
    );
  }

  if (recommendations.length === 0) {
    return (
      <div className="max-w-2xl mx-auto p-8 text-center">
        <h1 className="text-3xl font-bold mb-4">No Recommendations Yet</h1>
        <p className="text-gray-600 mb-8">
          Complete the onboarding process to get personalized recommendations
        </p>
        <button
          onClick={() => navigate('/onboarding')}
          className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
        >
          Start Onboarding
        </button>
      </div>
    );
  }

  // ========== MAIN RENDER ==========

  return (
    <div className="recommendations-container max-w-6xl mx-auto p-8">
      <div className="mb-12">
        <h1 className="text-4xl font-bold mb-2">Your Top Recommendations</h1>
        <p className="text-gray-600">
          Handpicked based on your preferences and mood
        </p>
      </div>

      {/* ========== RECOMMENDATIONS GRID ========== */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8 mb-12">
        {recommendations.map((rec: Recommendation, index: number) => (
          <RecommendationCard 
            key={rec.id} 
            recommendation={rec} 
            onWatch={handleWatch}
          />
        ))}
      </div>

      {/* ========== ACTION BUTTONS ========== */}
      <div className="flex gap-4 justify-center pt-8 border-t">
        <button
          onClick={() => navigate('/review')}
          className="px-6 py-3 border border-gray-300 rounded-lg hover:bg-gray-50"
        >
          Refine Recommendations
        </button>
        <button
          onClick={handleStartOver}
          className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
        >
          Start New Search
        </button>
      </div>
    </div>
  );
};

/**
 * Individual recommendation card component
 */
const RecommendationCard: React.FC<{
  recommendation: Recommendation;
  onWatch: (url: string) => void;
}> = ({ recommendation, onWatch }) => {
  const { movie, matchScore, explanations, rank } = recommendation;

  // Determine color based on match score
  const getScoreColor = (score: number) => {
    if (score >= 90) return 'text-green-600 bg-green-50';
    if (score >= 75) return 'text-yellow-600 bg-yellow-50';
    return 'text-orange-600 bg-orange-50';
  };

  return (
    <div className="bg-white rounded-lg shadow-lg overflow-hidden hover:shadow-xl transition-shadow">
      {/* ========== POSTER IMAGE ========== */}
      <div className="relative h-48 bg-gray-200">
        <img
          src={movie.posterUrl}
          alt={movie.title}
          className="w-full h-full object-cover"
        />
        {/* Rank badge */}
        <div className="absolute top-2 left-2 bg-blue-600 text-white px-3 py-1 rounded-full text-sm font-bold">
          #{rank}
        </div>
      </div>

      <div className="p-6">
        {/* ========== TITLE & YEAR ========== */}
        <h3 className="text-xl font-bold mb-1">{movie.title}</h3>
        <p className="text-sm text-gray-500 mb-4">{movie.year}</p>

        {/* ========== MATCH SCORE ========== */}
        <div className={`inline-block rounded-full px-4 py-2 mb-4 font-semibold ${getScoreColor(matchScore)}`}>
          {matchScore}% Match
        </div>

        {/* ========== METADATA ========== */}
        <div className="space-y-2 text-sm mb-4">
          <p className="text-gray-600">
            <span className="font-semibold">Genres:</span> {movie.genres.join(', ')}
          </p>
          <p className="text-gray-600">
            <span className="font-semibold">Rating:</span> {movie.rating}/10 • {movie.runtime} min
          </p>
          <p className="text-gray-600">
            <span className="font-semibold">Language:</span> {movie.language}
          </p>
        </div>

        {/* ========== WHY RECOMMENDED ========== */}
        <div className="mb-4">
          <h4 className="font-semibold text-sm mb-2">Why This Pick:</h4>
          <ul className="space-y-1">
            {explanations.slice(0, 2).map((exp, idx) => (
              <li key={idx} className="text-sm text-gray-700 flex items-start">
                <span className="mr-2">•</span>
                <span>{exp.text}</span>
              </li>
            ))}
          </ul>
        </div>

        {/* ========== STREAMING SERVICES ========== */}
        {movie.availableOn.length > 0 && (
          <div className="mb-4">
            <h4 className="font-semibold text-sm mb-2">Watch On:</h4>
            <div className="flex flex-wrap gap-2">
              {movie.availableOn.map((service) => (
                <button
                  key={service.name}
                  onClick={() => onWatch(service.url)}
                  className="px-3 py-1 bg-gray-100 hover:bg-gray-200 rounded text-sm font-medium flex items-center gap-2 transition-colors"
                >
                  {service.logo && (
                    <img
                      src={service.logo}
                      alt={service.name}
                      className="w-4 h-4"
                    />
                  )}
                  {service.name}
                </button>
              ))}
            </div>
          </div>
        )}

        {/* ========== DESCRIPTION ========== */}
        <p className="text-sm text-gray-700 line-clamp-3">
          {movie.description}
        </p>
      </div>
    </div>
  );
};

export default RecommendationsExample;
