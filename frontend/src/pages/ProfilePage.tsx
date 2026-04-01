import { useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useRecommendationStore } from '@/store/recommendationStore';
import { COUNTRIES, OTT_SERVICES, LANGUAGES, GENRES, CONTENT_TYPES } from '@/data/onboardingOptions';
import { MultiSelect, Select } from '@/components/forms/SelectComponents';

export default function ProfilePage() {
  const navigate = useNavigate();
  const { onboarding, updatePreferences } = useRecommendationStore();

  const userId = onboarding.userProfile?.id || localStorage.getItem('cinema_user_id') || '';
  const email = onboarding.userProfile?.email || '';
  const existingPrefs = onboarding.userProfile?.preferences;

  const [country, setCountry] = useState(existingPrefs?.country || '');
  const [ottServices, setOttServices] = useState<string[]>(existingPrefs?.ottServices || []);
  const [languages, setLanguages] = useState<string[]>(existingPrefs?.languages || []);
  const [genres, setGenres] = useState<string[]>(existingPrefs?.genres || []);
  const [contentTypes, setContentTypes] = useState<string[]>(existingPrefs?.contentTypes || []);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState<string | null>(null);

  const canSave = useMemo(() => {
    return Boolean(country) && ottServices.length > 0 && languages.length > 0 && genres.length > 0 && contentTypes.length > 0;
  }, [country, ottServices, languages, genres, contentTypes]);

  const saveProfile = async () => {
    if (!canSave) {
      setMessage('Please complete country, OTT, languages, genres, and content types.');
      return;
    }

    const nextPrefs = {
      country,
      ottServices,
      languages,
      genres,
      contentTypes,
    };

    updatePreferences(nextPrefs);
    setSaving(true);
    setMessage(null);

    try {
      if (userId && email) {
        const response = await fetch('/api/users/profile', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            userId,
            email,
            preferences: {
              ...nextPrefs,
              psychometricAnswers: existingPrefs?.psychometricAnswers || {},
              titleFeedback: existingPrefs?.titleFeedback || [],
            },
          }),
        });

        if (!response.ok) {
          throw new Error('Unable to save profile to server');
        }
      }

      setMessage('Profile saved successfully.');
    } catch (error) {
      const text = error instanceof Error ? error.message : 'Unable to save profile right now';
      setMessage(text);
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="min-h-screen cinematic-page p-4 md:p-8">
      <div className="mx-auto max-w-5xl space-y-8">
        <div className="space-y-2">
          <h1 className="section-title">Your Profile</h1>
          <p className="section-subtitle">Update your persistent preferences to improve recommendation quality.</p>
        </div>

        <div className="app-surface p-5 md:p-6 space-y-6">
          <div className="grid gap-5 md:grid-cols-2">
            <Select
              label="Country / Region"
              options={COUNTRIES}
              value={country}
              onChange={setCountry}
              required
              placeholder="Select your country"
            />

            <div className="rounded-xl border border-slate-700/60 bg-slate-900/45 p-4">
              <p className="text-xs uppercase tracking-[0.15em] text-brand-text-muted">Account</p>
              <p className="mt-2 text-sm font-semibold text-brand-text">{email || 'No email in session'}</p>
              <p className="mt-1 text-xs text-brand-text-muted">User ID: {userId || 'Not available'}</p>
            </div>
          </div>

          <MultiSelect
            label="Streaming Services"
            options={OTT_SERVICES}
            selected={ottServices}
            onChange={setOttServices}
            variant="ott"
            required
          />

          <MultiSelect
            label="Preferred Languages"
            options={LANGUAGES}
            selected={languages}
            onChange={setLanguages}
            variant="language"
            required
          />

          <MultiSelect
            label="Favorite Genres"
            options={GENRES}
            selected={genres}
            onChange={setGenres}
            variant="genre"
            required
          />

          <MultiSelect
            label="Content Types"
            options={CONTENT_TYPES}
            selected={contentTypes}
            onChange={setContentTypes}
            required
          />
        </div>

        {message && (
          <div className="rounded-lg border border-slate-700/60 bg-slate-900/70 p-3 text-sm text-brand-text">
            {message}
          </div>
        )}

        <div className="flex flex-wrap gap-3">
          <button
            onClick={() => navigate('/home')}
            className="rounded-lg border border-slate-700/70 bg-slate-900/70 px-4 py-2 text-sm font-semibold text-brand-text hover:bg-slate-800"
          >
            Back to Home
          </button>
          <button
            onClick={() => navigate('/recommendations')}
            className="rounded-lg border border-brand-accent/50 bg-brand-accent/10 px-4 py-2 text-sm font-semibold text-brand-accent hover:bg-brand-accent/20"
          >
            View Recommendations
          </button>
          <button
            onClick={saveProfile}
            disabled={saving}
            className="btn-primary px-5 py-2 text-sm font-semibold disabled:opacity-60"
          >
            {saving ? 'Saving...' : 'Save Profile'}
          </button>
        </div>
      </div>
    </div>
  );
}
