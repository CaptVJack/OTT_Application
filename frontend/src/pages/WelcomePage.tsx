/**
 * Welcome/Onboarding Page
 * 
 * First step in the user journey. Introduces the app and starts the recommendation process.
 */

import { useNavigate } from 'react-router-dom';
import { useRecommendationStore } from '@/store/recommendationStore';
import { OnboardingStep } from '@/types';

export default function WelcomePage() {
  const navigate = useNavigate();
  const { goToStep, completeStep } = useRecommendationStore();

  const handleStartJourney = () => {
    completeStep(OnboardingStep.WELCOME);
    goToStep(OnboardingStep.ONBOARDING);
    navigate('/onboarding');
  };

  return (
    <div className="min-h-screen cinematic-page flex items-center justify-center px-4">
      {/* Animated background elements */}
      <div className="absolute inset-0 overflow-hidden">
        <div className="absolute top-20 left-10 w-72 h-72 bg-brand-accent/10 rounded-full blur-3xl animate-pulse" />
        <div className="absolute bottom-20 right-10 w-96 h-96 bg-brand-secondary/10 rounded-full blur-3xl animate-pulse delay-700" />
      </div>

      {/* Content */}
      <div className="relative z-10 max-w-md text-center space-y-8 animate-fade-in">
        {/* Logo/Branding */}
        <div className="space-y-4">
          <div className="text-5xl font-bold brand-wordmark">
            <span className="gradient-text">cine<span className="brand-ma">MA</span>tch</span>
          </div>
          <p className="text-[12px] text-amber-300/90">Movie Aficionado</p>
          <p className="text-brand-text-muted text-lg">
            Discover movies tailored to your unique taste
          </p>
        </div>

        {/* Description */}
        <div className="space-y-4 text-brand-text-muted">
          <p>
            Our AI-powered recommendation engine learns what you love and finds your next favorite movie.
          </p>
          <ul className="space-y-3 text-left">
            <li className="flex items-start gap-3">
              <span className="text-brand-accent mt-1">✨</span>
              <span>Personalized recommendations</span>
            </li>
            <li className="flex items-start gap-3">
              <span className="text-brand-accent mt-1">🎯</span>
              <span>Quick psychometric assessment</span>
            </li>
            <li className="flex items-start gap-3">
              <span className="text-brand-accent mt-1">🎬</span>
              <span>Filter by streaming service & ratings</span>
            </li>
          </ul>
        </div>

        {/* Call to Action */}
        <button
          onClick={handleStartJourney}
          className="btn-primary w-full py-3 text-lg font-semibold"
        >
          Start Your Journey
        </button>

        {/* Footer note */}
        <p className="text-xs text-brand-text-muted">
          Takes about 5 minutes • No account required
        </p>
      </div>
    </div>
  );
}
