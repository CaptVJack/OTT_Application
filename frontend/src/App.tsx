/**
 * Main App Component
 * 
 * Root component that wraps the entire application.
 * Manages global layout and outlet for route components.
 */

import { Outlet, useLocation, useNavigate } from 'react-router-dom';
import { useRecommendationStore } from '@/store/recommendationStore';
import { OnboardingStep } from '@/types';
import '@/styles/globals.css';

const BACKDROP_IMAGES = [
  'https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?auto=format&fit=crop&w=2400&q=80',
  'https://images.unsplash.com/photo-1517604931442-7e0c8ed2963c?auto=format&fit=crop&w=2400&q=80',
  'https://images.unsplash.com/photo-1478720568477-152d9b164e26?auto=format&fit=crop&w=2400&q=80',
  'https://images.unsplash.com/photo-1440404653325-ab127d49abc1?auto=format&fit=crop&w=2400&q=80',
  'https://images.unsplash.com/photo-1485846234645-a62644f84728?auto=format&fit=crop&w=2400&q=80',
];

export default function App() {
  const navigate = useNavigate();
  const location = useLocation();
  const { error, setError, onboarding, getProgress } = useRecommendationStore();

  const routeLabelMap: Record<string, string> = {
    '/login': 'Sign in',
    '/home': 'Home',
    '/profile': 'Profile',
    '/onboarding': 'Preferences',
    '/psychometric': 'Mood',
    '/refine': 'Refine',
    '/review': 'Review',
    '/recommendations': 'Results',
  };

  const isAuthRoute = location.pathname === '/login';
  const profile = onboarding.userProfile;
  const prefs = profile?.preferences;
  const progress = getProgress();

  const stepMap: Array<{ step: OnboardingStep; label: string; path: string }> = [
    { step: OnboardingStep.ONBOARDING, label: 'Preferences', path: '/onboarding' },
    { step: OnboardingStep.PSYCHOMETRIC, label: 'Mood', path: '/psychometric' },
    { step: OnboardingStep.REFINE, label: 'Refine', path: '/refine' },
    { step: OnboardingStep.REVIEW, label: 'Review', path: '/review' },
    { step: OnboardingStep.RESULTS, label: 'Results', path: '/recommendations' },
  ];

  const selectedLanguages = prefs?.languages?.slice(0, 2).join(' • ') || 'No language set';
  const selectedOttCount = prefs?.ottServices?.length || 0;

  return (
    <div className="app-shell text-brand-text">
      <div className="cinematic-backdrop" aria-hidden="true">
        {BACKDROP_IMAGES.map((image, index) => (
          <div
            key={image}
            className="backdrop-slide"
            style={{
              backgroundImage: `url(${image})`,
              animationDelay: `${index * 6}s`,
            }}
          />
        ))}
      </div>

      <div className="relative z-10 pb-8">
      {!isAuthRoute && (
        <header className="sticky top-0 z-40 border-b border-slate-700/40 bg-slate-950/65 backdrop-blur-md">
          <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-4 px-4 py-3 md:px-6">
            <div className="flex items-center gap-4">
              <button
                onClick={() => navigate('/home')}
                className="rounded-full border border-slate-600/80 bg-slate-900/75 px-4 py-2 text-sm font-semibold text-brand-text shadow-lg transition-colors hover:bg-slate-800"
              >
                cineMAatch
              </button>
              <div>
                <p className="text-xs uppercase tracking-[0.18em] text-brand-text-muted">Now Viewing</p>
                <p className="text-sm font-semibold text-brand-text">{routeLabelMap[location.pathname] || 'Journey'}</p>
              </div>
            </div>

            <div className="flex items-center gap-3">
              <div className="hidden rounded-2xl border border-slate-700/70 bg-slate-900/60 px-3 py-2 md:block">
                <p className="text-xs text-brand-text-muted">Profile Snapshot</p>
                <p className="text-sm font-semibold text-brand-text">
                  {selectedLanguages} • {selectedOttCount} OTT
                </p>
              </div>
              <button
                onClick={() => navigate('/profile')}
                className="rounded-lg border border-slate-700/70 bg-slate-900/70 px-3 py-2 text-xs font-semibold text-brand-text transition-colors hover:bg-slate-800"
              >
                Profile
              </button>
              <button
                onClick={() => navigate('/home')}
                className="rounded-lg border border-slate-700/70 bg-slate-900/70 px-3 py-2 text-xs font-semibold text-brand-text transition-colors hover:bg-slate-800"
              >
                Dashboard
              </button>
            </div>
          </div>

          <div className="mx-auto flex max-w-7xl flex-wrap items-center gap-2 px-4 pb-3 md:px-6">
            {stepMap.map((item) => {
              const completed = onboarding.completedSteps.includes(item.step);
              const active = location.pathname === item.path;
              return (
                <button
                  key={item.step}
                  onClick={() => navigate(item.path)}
                  className={`rounded-full px-3 py-1.5 text-xs font-semibold transition-all ${
                    active
                      ? 'bg-brand-accent/25 text-brand-accent border border-brand-accent/50'
                      : completed
                        ? 'bg-emerald-500/15 text-emerald-200 border border-emerald-400/30'
                        : 'bg-slate-800/60 text-brand-text-muted border border-slate-700/50 hover:text-brand-text'
                  }`}
                >
                  {item.label}
                </button>
              );
            })}
            <div className="ml-auto hidden min-w-[180px] items-center gap-2 md:flex">
              <div className="h-1.5 flex-1 rounded-full bg-slate-700/60">
                <div className="h-1.5 rounded-full bg-gradient-to-r from-brand-accent to-brand-secondary" style={{ width: `${progress}%` }} />
              </div>
              <span className="text-xs font-semibold text-brand-text-muted">{progress}%</span>
            </div>
          </div>
        </header>
      )}

      {/* Global error notification */}
      {error && (
        <div className="fixed top-4 right-4 bg-red-500 text-white px-6 py-3 rounded-lg shadow-lg z-50 max-w-md">
          <div className="flex items-center justify-between gap-4">
            <span>{error}</span>
            <button
              onClick={() => setError(null)}
              className="text-xl leading-none hover:text-red-200"
            >
              ×
            </button>
          </div>
        </div>
      )}

      {/* Page outlet */}
      <Outlet />
      </div>
    </div>
  );
}
