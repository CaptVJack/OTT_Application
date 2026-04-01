import { FormEvent, useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useRecommendationStore } from '@/store/recommendationStore';

interface AuthSession {
  access_token: string;
  token_type: string;
  user_id: string;
  email: string;
  display_name?: string;
  profile_completed: boolean;
  summary?: {
    recommendations_given: number;
    feedback_taken: number;
    title_refinements: number;
    assessments_submitted: number;
  };
}

export default function LoginPage() {
  const navigate = useNavigate();
  const { reset, updateUserProfile, updatePreferences } = useRecommendationStore();

  const [mode, setMode] = useState<'login' | 'register'>('login');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [displayName, setDisplayName] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const hydrateExistingProfile = async (session: AuthSession) => {
    try {
      const response = await fetch(`/api/users/profile/${session.user_id}`);
      if (!response.ok) {
        return;
      }

      const payload = await response.json();
      const preferences = payload?.data?.preferences;
      if (!preferences) {
        return;
      }

      updatePreferences({
        country: preferences.country || '',
        languages: preferences.languages || (preferences.language ? [preferences.language] : []),
        genres: preferences.genres || [],
        contentTypes: preferences.contentTypes || [],
        psychometricAnswers: preferences.psychometricAnswers || {},
      });
    } catch {
      // Ignore profile hydration failures
    }
  };

  const saveSession = async (session: AuthSession) => {
    const previousUserId = localStorage.getItem('cinema_user_id');
    if (!previousUserId || previousUserId !== session.user_id) {
      reset();
    }

    localStorage.setItem('cinema_auth_token', session.access_token);
    localStorage.setItem('cinema_user_id', session.user_id);

    updateUserProfile({
      id: session.user_id,
      email: session.email,
      displayName: session.display_name,
      authToken: session.access_token,
      createdAt: new Date().toISOString(),
      lastUpdated: new Date().toISOString(),
    });

    if (session.profile_completed) {
      await hydrateExistingProfile(session);
      navigate('/home');
    } else {
      navigate('/onboarding');
    }
  };

  useEffect(() => {
    const token = localStorage.getItem('cinema_auth_token');
    if (!token) return;

    const restore = async () => {
      try {
        const response = await fetch('/api/auth/me', {
          headers: { Authorization: `Bearer ${token}` },
        });
        if (!response.ok) return;
        const session: AuthSession = await response.json();
        await saveSession(session);
      } catch {
        // Ignore restore failures
      }
    };

    restore();
  }, []);

  const handleSubmit = async (event: FormEvent) => {
    event.preventDefault();
    setError(null);
    setLoading(true);

    try {
      const endpoint = mode === 'login' ? '/api/auth/login' : '/api/auth/register';
      const payload =
        mode === 'login'
          ? { email, password }
          : { email, password, display_name: displayName || undefined };

      const response = await fetch(endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });

      if (!response.ok) {
        const errorBody = await response.json().catch(() => ({}));
        throw new Error(errorBody.detail || 'Authentication failed');
      }

      const session: AuthSession = await response.json();
      await saveSession(session);
    } catch (submitError) {
      const message = submitError instanceof Error ? submitError.message : 'Authentication failed';
      setError(message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen cinematic-page p-4 md:p-8 flex items-center justify-center">
      <div className="w-full max-w-md rounded-2xl border border-slate-700/60 bg-[linear-gradient(180deg,rgba(30,41,59,0.8),rgba(15,23,42,0.95))] p-8 shadow-[0_28px_70px_rgba(2,6,23,0.35)] space-y-6">
        <div className="space-y-2 text-center">
          <p className="text-xs uppercase text-brand-text-muted brand-wordmark">
            cine<span className="brand-ma">MA</span>tch
          </p>
          <p className="text-[11px] text-amber-300/90">Movie Aficionado</p>
          <h1 className="section-title">{mode === 'login' ? 'Welcome Back' : 'Create Your Account'}</h1>
          <p className="text-sm text-brand-text-muted">
            {mode === 'login'
              ? 'Log in to continue your recommendation journey.'
              : 'Sign up to save profiles, recommendations, and feedback.'}
          </p>
        </div>

        <div className="grid grid-cols-2 gap-2 rounded-xl bg-slate-900/40 p-1">
          <button
            className={`rounded-lg py-2 text-sm font-semibold transition-colors ${
              mode === 'login' ? 'bg-brand-accent text-white' : 'text-brand-text-muted hover:text-brand-text'
            }`}
            onClick={() => setMode('login')}
            type="button"
          >
            Login
          </button>
          <button
            className={`rounded-lg py-2 text-sm font-semibold transition-colors ${
              mode === 'register' ? 'bg-brand-accent text-white' : 'text-brand-text-muted hover:text-brand-text'
            }`}
            onClick={() => setMode('register')}
            type="button"
          >
            Register
          </button>
        </div>

        <form className="space-y-4" onSubmit={handleSubmit}>
          {mode === 'register' && (
            <div className="space-y-1">
              <label className="text-xs uppercase tracking-[0.16em] text-brand-text-muted">Display Name</label>
              <input
                className="input"
                value={displayName}
                onChange={(e) => setDisplayName(e.target.value)}
                placeholder="How should we call you?"
              />
            </div>
          )}

          <div className="space-y-1">
            <label className="text-xs uppercase tracking-[0.16em] text-brand-text-muted">Email</label>
            <input
              className="input"
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
              placeholder="you@example.com"
            />
          </div>

          <div className="space-y-1">
            <label className="text-xs uppercase tracking-[0.16em] text-brand-text-muted">Password</label>
            <input
              className="input"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              minLength={8}
              placeholder="At least 8 characters"
            />
          </div>

          {error && (
            <div className="rounded-lg border border-red-500/50 bg-red-500/10 p-3 text-sm text-red-300">{error}</div>
          )}

          <button
            className={`w-full rounded-xl py-3 font-semibold transition-all ${
              loading
                ? 'bg-slate-600 text-slate-300 cursor-not-allowed'
                : 'bg-gradient-to-r from-brand-accent to-brand-secondary text-white hover:shadow-lg hover:shadow-brand-accent/30'
            }`}
            disabled={loading}
            type="submit"
          >
            {loading ? 'Please wait...' : mode === 'login' ? 'Log In' : 'Create Account'}
          </button>
        </form>
      </div>
    </div>
  );
}
