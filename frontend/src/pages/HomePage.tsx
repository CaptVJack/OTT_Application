import { useEffect, useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useRecommendationStore } from '@/store/recommendationStore';

type LastRecommendationFeedback = 'liked' | 'disliked' | 'watched' | 'neutral' | 'yet-to-watch';

interface LastRecommendation {
  recommendation_id: string;
  title_id: string;
  title: string;
  genres: string[];
  recommended_at?: string | null;
  had_feedback: boolean;
  existing_feedback?: LastRecommendationFeedback | null;
}

interface DashboardResponse {
  user: {
    id: string;
    email: string;
    display_name?: string | null;
    country?: string | null;
    language?: string | null;
    languages?: string[];
  };
  profile_completed: boolean;
  previous_selections: {
    country?: string | null;
    language?: string | null;
    languages?: string[];
    genres: string[];
    content_types: string[];
    psychometric_answers: Record<string, string>;
  };
  last_recommendations: LastRecommendation[];
  pending_feedback_count: number;
}

interface PersonStat {
  name: string;
  title_count: number;
  avg_rating: number;
}

interface PersonMovie {
  id: string;
  title: string;
  year?: number | null;
  rating?: number | null;
  genres?: string[];
}

interface TopPeopleResponse {
  directors: PersonStat[];
  actors: PersonStat[];
}

interface PersonTitlesResponse {
  person_name: string;
  role: 'director' | 'actor';
  titles: PersonMovie[];
  total: number;
}

const FEEDBACK_CHOICES: Array<{ id: LastRecommendationFeedback; label: string }> = [
  { id: 'liked', label: 'Liked' },
  { id: 'disliked', label: 'Disliked' },
  { id: 'watched', label: 'Watched' },
  { id: 'neutral', label: 'Neutral' },
  { id: 'yet-to-watch', label: 'Yet To Watch' },
];

export default function HomePage() {
  const navigate = useNavigate();
  const { onboarding, updatePreferences, updateUserProfile, reset } = useRecommendationStore();

  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [dashboard, setDashboard] = useState<DashboardResponse | null>(null);
  const [feedbackByRecommendation, setFeedbackByRecommendation] = useState<Record<string, LastRecommendationFeedback>>({});
  const [topPeople, setTopPeople] = useState<TopPeopleResponse>({ directors: [], actors: [] });
  const [selectedRole, setSelectedRole] = useState<'director' | 'actor'>('director');
  const [selectedPerson, setSelectedPerson] = useState<string | null>(null);
  const [personMovies, setPersonMovies] = useState<PersonMovie[]>([]);
  const [loadingPersonMovies, setLoadingPersonMovies] = useState(false);

  const token = localStorage.getItem('cinema_auth_token');
  const userId = onboarding.userProfile?.id || localStorage.getItem('cinema_user_id');

  const mandatoryFeedbackComplete = useMemo(() => {
    const items = dashboard?.last_recommendations || [];
    if (items.length === 0) {
      return true;
    }
    return items.every((item) => Boolean(feedbackByRecommendation[item.recommendation_id]));
  }, [dashboard?.last_recommendations, feedbackByRecommendation]);

  const canContinue = mandatoryFeedbackComplete && !saving;

  const loadDashboard = async () => {
    if (!token) {
      navigate('/login', { replace: true });
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const response = await fetch('/api/auth/dashboard', {
        headers: { Authorization: `Bearer ${token}` },
      });

      if (!response.ok) {
        throw new Error('Could not load dashboard data');
      }

      const payload: DashboardResponse = await response.json();
      setDashboard(payload);

      updateUserProfile({
        id: payload.user.id,
        email: payload.user.email,
        displayName: payload.user.display_name || undefined,
      });

      updatePreferences({
        country: payload.previous_selections.country || '',
        languages: payload.previous_selections.languages || (payload.previous_selections.language ? [payload.previous_selections.language] : []),
        genres: payload.previous_selections.genres || [],
        contentTypes: payload.previous_selections.content_types || [],
        psychometricAnswers: payload.previous_selections.psychometric_answers || {},
      });

      const existingFeedback: Record<string, LastRecommendationFeedback> = {};
      payload.last_recommendations.forEach((item) => {
        if (item.existing_feedback) {
          existingFeedback[item.recommendation_id] = item.existing_feedback;
        }
      });
      setFeedbackByRecommendation(existingFeedback);
    } catch (dashboardError) {
      const message = dashboardError instanceof Error ? dashboardError.message : 'Unable to load dashboard';
      setError(message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadDashboard();
  }, []);

  const loadTopPeople = async () => {
    const query = '?limit=12';

    const response = await fetch(`/api/movies/people/top${query}`);
    if (!response.ok) {
      throw new Error('Unable to load top directors and actors');
    }

    const payload = await response.json();
    setTopPeople(payload.data || { directors: [], actors: [] });
  };

  useEffect(() => {
    if (!dashboard) {
      return;
    }

    loadTopPeople().catch((peopleError) => {
      const message = peopleError instanceof Error ? peopleError.message : 'Unable to load top people';
      setError(message);
    });
  }, [dashboard?.previous_selections.languages, dashboard?.previous_selections.language]);

  const handlePersonClick = async (role: 'director' | 'actor', name: string) => {
    try {
      setSelectedRole(role);
      setSelectedPerson(name);
      setLoadingPersonMovies(true);

      const query = `?role=${role}&limit=30`;

      const response = await fetch(`/api/movies/people/${encodeURIComponent(name)}/titles${query}`);
      if (!response.ok) {
        throw new Error('Unable to load titles for selected person');
      }

      const payload = await response.json();
      const data: PersonTitlesResponse = payload.data;
      setPersonMovies(data.titles || []);
    } catch (personError) {
      const message = personError instanceof Error ? personError.message : 'Unable to load person titles';
      setError(message);
    } finally {
      setLoadingPersonMovies(false);
    }
  };

  const handleSignout = () => {
    localStorage.removeItem('cinema_auth_token');
    localStorage.removeItem('cinema_user_id');
    reset();
    navigate('/login', { replace: true });
  };

  const submitFeedback = async () => {
    if (!dashboard || !userId) {
      return;
    }

    const requests = dashboard.last_recommendations.map((item) => {
      const feedbackType = feedbackByRecommendation[item.recommendation_id];
      if (!feedbackType) {
        return null;
      }

      return fetch('/api/feedback', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          user_id: userId,
          recommendation_id: item.recommendation_id,
          title_id: item.title_id,
          feedback_type: feedbackType,
        }),
      });
    });

    const filteredRequests = requests.filter(Boolean) as Promise<Response>[];
    if (!filteredRequests.length) {
      return;
    }

    const responses = await Promise.all(filteredRequests);
    const failed = responses.find((response) => !response.ok);
    if (failed) {
      throw new Error('Failed to save recommendation feedback');
    }
  };

  const handleContinueToRecommendations = async () => {
    setSaving(true);
    setError(null);

    try {
      await submitFeedback();
      navigate('/recommendations');
    } catch (submitError) {
      const message = submitError instanceof Error ? submitError.message : 'Could not continue to recommendations';
      setError(message);
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen cinematic-page p-6 flex items-center justify-center">
        <div className="space-y-3 text-center">
          <div className="w-10 h-10 border-4 border-brand-accent/30 border-t-brand-accent rounded-full animate-spin mx-auto" />
          <p className="text-brand-text-muted">Loading your profile dashboard...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen cinematic-page p-4 md:p-8">
      <div className="max-w-6xl mx-auto space-y-8">
        <div className="flex items-start justify-between gap-6 flex-wrap">
          <div className="space-y-2">
            <p className="text-xs uppercase text-brand-text-muted brand-wordmark">
              cine<span className="brand-ma">MA</span>tch Home
            </p>
            <p className="text-[11px] text-amber-300/90">Movie Aficionado</p>
            <h1 className="section-title">Welcome back, {dashboard?.user.display_name || 'Viewer'}</h1>
            <p className="text-sm text-brand-text-muted">
              Review your previous signals, give mandatory feedback for the last batch, and refresh tonight's picks.
            </p>
          </div>
          <div className="text-right rounded-2xl border border-slate-700/50 bg-slate-900/50 p-4 min-w-[220px]">
            <p className="text-sm font-semibold text-brand-text">{dashboard?.user.display_name || dashboard?.user.email}</p>
            <p className="mt-1 text-xs text-brand-text-muted">{dashboard?.user.country || dashboard?.previous_selections.country || 'Location not set'}</p>
            <button
              onClick={handleSignout}
              className="mt-3 w-full rounded-lg border border-red-500/40 bg-red-500/10 px-3 py-2 text-xs font-semibold uppercase tracking-[0.14em] text-red-300 hover:bg-red-500/20"
            >
              Sign Out
            </button>
          </div>
        </div>

        {error && (
          <div className="rounded-xl border border-red-500/40 bg-red-500/10 p-4 text-sm text-red-300">{error}</div>
        )}

        <section className="rounded-2xl border border-slate-700/50 bg-slate-900/40 p-6 space-y-4">
          <div className="flex items-center justify-between gap-4 flex-wrap">
            <div>
              <p className="text-sm font-semibold text-brand-text">Previous Selections</p>
              <p className="text-xs text-brand-text-muted mt-1">Your saved profile preferences from last time.</p>
            </div>
            <button
              onClick={() => navigate('/onboarding')}
              className="rounded-lg border border-brand-accent/50 bg-brand-accent/10 px-4 py-2 text-xs font-semibold uppercase tracking-[0.14em] text-brand-accent hover:bg-brand-accent/20"
            >
              Change Preferences
            </button>
          </div>

          <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-4">
            <InfoCard label="Country" value={dashboard?.previous_selections.country || 'Not set'} />
            <InfoCard
              label="Languages"
              value={(dashboard?.previous_selections.languages || []).join(', ') || dashboard?.previous_selections.language || 'Not set'}
            />
            <InfoCard label="Genres" value={(dashboard?.previous_selections.genres || []).join(', ') || 'Not set'} />
            <InfoCard
              label="Content Types"
              value={(dashboard?.previous_selections.content_types || []).join(', ') || 'Not set'}
            />
          </div>
        </section>

        <section className="rounded-2xl border border-slate-700/50 bg-slate-900/40 p-6 space-y-4">
          <div>
            <p className="text-sm font-semibold text-brand-text">Mandatory: Feedback On Last Recommendations</p>
            <p className="mt-1 text-xs text-brand-text-muted">
              Please classify each previous recommendation before continuing.
            </p>
          </div>

          {(dashboard?.last_recommendations || []).length === 0 ? (
            <div className="rounded-lg border border-emerald-500/30 bg-emerald-500/10 p-4 text-sm text-emerald-200">
              No previous recommendations found. You can continue to get fresh recommendations.
            </div>
          ) : (
            <div className="grid gap-4 md:grid-cols-2">
              {(dashboard?.last_recommendations || []).map((item) => (
                <article key={item.recommendation_id} className="rounded-xl border border-slate-700/50 bg-slate-800/50 p-4 space-y-3">
                  <div>
                    <p className="text-sm font-semibold text-brand-text">{item.title}</p>
                    <p className="mt-1 text-xs text-brand-text-muted">{(item.genres || []).join(', ') || 'No genres'} • Last shown {item.recommended_at ? new Date(item.recommended_at).toLocaleDateString() : 'recently'}</p>
                  </div>
                  <div className="grid grid-cols-2 gap-2">
                    {FEEDBACK_CHOICES.map((choice) => {
                      const isActive = feedbackByRecommendation[item.recommendation_id] === choice.id;
                      return (
                        <button
                          key={choice.id}
                          onClick={() =>
                            setFeedbackByRecommendation((prev) => ({
                              ...prev,
                              [item.recommendation_id]: choice.id,
                            }))
                          }
                          className={`rounded-lg border px-3 py-2 text-xs font-semibold transition-colors ${
                            isActive
                              ? 'border-brand-accent bg-brand-accent/25 text-white'
                              : 'border-slate-600 bg-slate-900/40 text-brand-text-muted hover:border-brand-accent/60'
                          }`}
                        >
                          {choice.label}
                        </button>
                      );
                    })}
                  </div>
                </article>
              ))}
            </div>
          )}
        </section>

        <section className="rounded-2xl border border-slate-700/50 bg-slate-900/40 p-6 space-y-4">
          <div>
            <p className="text-sm font-semibold text-brand-text">Discover By Top People</p>
            <p className="mt-1 text-xs text-brand-text-muted">
              Tap a top-rated director or actor to see their available titles in your selected language.
            </p>
          </div>

          <div className="grid gap-6 md:grid-cols-2">
            <div className="space-y-3">
              <p className="text-xs uppercase tracking-[0.16em] text-brand-text-muted">Top Directors</p>
              <div className="grid gap-2">
                {(topPeople.directors || []).map((person) => (
                  <button
                    key={`director-${person.name}`}
                    onClick={() => handlePersonClick('director', person.name)}
                    className="rounded-lg border border-slate-600 bg-slate-900/40 px-3 py-2 text-left hover:border-brand-accent/60"
                  >
                    <p className="text-sm font-semibold text-brand-text">{person.name}</p>
                    <p className="text-xs text-brand-text-muted">{person.title_count} titles • Avg {person.avg_rating.toFixed(1)}</p>
                  </button>
                ))}
              </div>
            </div>

            <div className="space-y-3">
              <p className="text-xs uppercase tracking-[0.16em] text-brand-text-muted">Top Actors</p>
              <div className="grid gap-2">
                {(topPeople.actors || []).map((person) => (
                  <button
                    key={`actor-${person.name}`}
                    onClick={() => handlePersonClick('actor', person.name)}
                    className="rounded-lg border border-slate-600 bg-slate-900/40 px-3 py-2 text-left hover:border-brand-secondary/60"
                  >
                    <p className="text-sm font-semibold text-brand-text">{person.name}</p>
                    <p className="text-xs text-brand-text-muted">{person.title_count} titles • Avg {person.avg_rating.toFixed(1)}</p>
                  </button>
                ))}
              </div>
            </div>
          </div>

          <div className="rounded-xl border border-slate-700/50 bg-slate-800/40 p-4 space-y-3">
            <p className="text-sm font-semibold text-brand-text">
              {selectedPerson
                ? `${selectedRole === 'director' ? 'Director' : 'Actor'}: ${selectedPerson}`
                : 'Select a director or actor to view titles'}
            </p>

            {loadingPersonMovies ? (
              <p className="text-xs text-brand-text-muted">Loading titles...</p>
            ) : selectedPerson && personMovies.length === 0 ? (
              <p className="text-xs text-brand-text-muted">No titles found for this selection in your current language.</p>
            ) : (
              <div className="grid gap-2 md:grid-cols-2">
                {personMovies.slice(0, 20).map((movie) => (
                  <div key={movie.id} className="rounded-lg border border-slate-700/50 bg-slate-900/30 p-3">
                    <p className="text-sm font-semibold text-brand-text">{movie.title}</p>
                    <p className="mt-1 text-xs text-brand-text-muted">
                      {(movie.year || 'Year NA')} • {(movie.rating || 0).toFixed(1)} • {(movie.genres || []).slice(0, 2).join(', ')}
                    </p>
                  </div>
                ))}
              </div>
            )}
          </div>
        </section>

        <div className="sticky bottom-6 rounded-2xl border border-slate-700/50 bg-slate-950/85 p-4 backdrop-blur">
          <button
            onClick={handleContinueToRecommendations}
            disabled={!canContinue}
            className={`w-full rounded-xl px-5 py-3 text-sm font-semibold transition-all ${
              canContinue
                ? 'bg-gradient-to-r from-brand-accent to-brand-secondary text-white hover:shadow-lg hover:shadow-brand-accent/30'
                : 'cursor-not-allowed bg-slate-700/40 text-slate-400'
            }`}
          >
            {saving
              ? 'Saving feedback and tuning profile...'
              : 'Continue To New Recommendations'}
          </button>
          {!mandatoryFeedbackComplete && (
            <p className="mt-2 text-xs text-amber-300 text-center">
              Please submit one feedback choice for each previous recommendation.
            </p>
          )}
        </div>
      </div>
    </div>
  );
}

interface InfoCardProps {
  label: string;
  value: string;
}

function InfoCard({ label, value }: InfoCardProps) {
  return (
    <div className="rounded-xl border border-slate-700/50 bg-slate-800/40 p-3">
      <p className="text-[11px] uppercase tracking-[0.16em] text-brand-text-muted">{label}</p>
      <p className="mt-2 text-sm font-semibold text-brand-text">{value}</p>
    </div>
  );
}
