import { useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useRecommendationStore } from '@/store/recommendationStore';
import { OnboardingStep } from '@/types';
import { REFINEMENT_MOVIES, RefinementMovie } from '@/data/refinementMovies';

interface ContentFeedback {
  contentId: string;
  contentTitle: string;
  contentType: string;
  feedback: 'like' | 'dislike';
  timestamp: string;
}

const SUGGESTED_REACTIONS = 5;

export default function PreferencesPage() {
  const navigate = useNavigate();
  const { goToStep, completeStep, updatePreferences, getPreferences } = useRecommendationStore();
  const savedFeedback = getPreferences().titleFeedback || [];

  const [feedbackMap, setFeedbackMap] = useState<Record<string, ContentFeedback>>(
    () =>
      Object.fromEntries(
        savedFeedback.map((item) => [
          item.contentId,
          {
            contentId: item.contentId,
            contentTitle: item.contentTitle,
            contentType: item.contentType,
            feedback: item.feedback === 'dislike' ? 'dislike' : 'like',
            timestamp: item.timestamp,
          },
        ])
      )
  );

  const feedback = useMemo(() => Object.values(feedbackMap), [feedbackMap]);
  const likes = feedback.filter((item) => item.feedback === 'like').length;
  const dislikes = feedback.filter((item) => item.feedback === 'dislike').length;
  const remaining = Math.max(0, SUGGESTED_REACTIONS - feedback.length);

  const recordReaction = (movie: RefinementMovie, reaction: 'like' | 'dislike') => {
    setFeedbackMap((prev) => ({
      ...prev,
      [movie.id]: {
        contentId: movie.id,
        contentTitle: movie.title,
        contentType: 'movie',
        feedback: reaction,
        timestamp: new Date().toISOString(),
      },
    }));
  };

  const handleContinue = () => {
    updatePreferences({ titleFeedback: feedback });
    completeStep(OnboardingStep.REFINE);
    goToStep(OnboardingStep.REVIEW);
    navigate('/review');
  };

  return (
    <div className="min-h-screen cinematic-page px-4 py-6 md:px-8 md:py-10">
      <div className="mx-auto max-w-7xl space-y-8">
        <div className="space-y-5">
          <div className="flex items-start justify-between gap-6 flex-wrap">
            <div className="space-y-3 max-w-3xl">
              <p className="inline-flex items-center rounded-full border border-brand-accent/40 bg-brand-accent/10 px-3 py-1 text-[11px] font-semibold uppercase tracking-[0.24em] text-brand-accent">
                Step 3 of 5 (Optional)
              </p>
              <div>
                <h1 className="section-title">Train Your Taste With Quick Movie Reactions</h1>
                <p className="mt-2 text-sm text-brand-text-muted md:text-base">
                  This step is optional. Add a few movie reactions to sharpen personalization,
                  or continue now and refine later.
                </p>
              </div>
            </div>

            <div className="min-w-[240px] rounded-[24px] border border-slate-700/50 bg-[radial-gradient(circle_at_top_left,_rgba(225,29,72,0.18),_rgba(15,23,42,0.92)_48%)] p-5 shadow-[0_28px_70px_rgba(2,6,23,0.32)]">
              <p className="text-xs font-semibold uppercase tracking-[0.22em] text-brand-text-muted">Reaction Progress</p>
              <p className="mt-3 text-4xl font-bold text-brand-text">{feedback.length}</p>
              <p className="mt-1 text-sm text-brand-text-muted">{SUGGESTED_REACTIONS} reactions suggested</p>
              <div className="mt-4 h-2 rounded-full bg-slate-700/40">
                <div
                  className="h-2 rounded-full bg-gradient-to-r from-brand-accent via-orange-400 to-brand-secondary transition-all duration-300"
                  style={{ width: `${Math.min(100, (feedback.length / SUGGESTED_REACTIONS) * 100)}%` }}
                />
              </div>
            </div>
          </div>

          <div className="grid gap-4 md:grid-cols-3">
            <div className="rounded-2xl border border-emerald-500/30 bg-emerald-500/10 p-4">
              <p className="text-xs font-semibold uppercase tracking-[0.18em] text-emerald-300">Liked</p>
              <p className="mt-2 text-3xl font-bold text-white">{likes}</p>
              <p className="mt-1 text-sm text-emerald-100/70">Strong positive signals to amplify.</p>
            </div>
            <div className="rounded-2xl border border-red-500/30 bg-red-500/10 p-4">
              <p className="text-xs font-semibold uppercase tracking-[0.18em] text-red-300">Disliked</p>
              <p className="mt-2 text-3xl font-bold text-white">{dislikes}</p>
              <p className="mt-1 text-sm text-red-100/70">Negative signals to suppress similar picks.</p>
            </div>
            <div className="rounded-2xl border border-slate-700/50 bg-slate-800/50 p-4">
              <p className="text-xs font-semibold uppercase tracking-[0.18em] text-brand-text-muted">Remaining</p>
              <p className="mt-2 text-3xl font-bold text-white">{remaining}</p>
              <p className="mt-1 text-sm text-brand-text-muted">Suggested to improve recommendation quality.</p>
            </div>
          </div>
        </div>

        <div className="grid gap-5 sm:grid-cols-2 xl:grid-cols-3">
          {REFINEMENT_MOVIES.map((movie) => (
            <MovieTasteCard
              key={movie.id}
              movie={movie}
              selectedFeedback={feedbackMap[movie.id]?.feedback}
              onReact={recordReaction}
            />
          ))}
        </div>

        <div className="sticky bottom-6 flex flex-wrap gap-4 rounded-[24px] border border-slate-700/50 bg-slate-950/80 p-4 backdrop-blur">
          <button
            onClick={() => navigate('/psychometric')}
            className="min-w-[160px] flex-1 rounded-xl border border-slate-700/60 bg-slate-800/40 px-5 py-3 font-semibold text-brand-text transition-colors hover:bg-slate-800/70"
          >
            Back To Questions
          </button>
          <button
            onClick={handleContinue}
            className="min-w-[220px] flex-[1.4] rounded-xl px-5 py-3 font-semibold transition-all bg-gradient-to-r from-brand-accent to-brand-secondary text-white hover:shadow-lg hover:shadow-brand-accent/30"
          >
            Continue To Review
          </button>
        </div>
      </div>
    </div>
  );
}

interface MovieTasteCardProps {
  movie: RefinementMovie;
  selectedFeedback?: 'like' | 'dislike';
  onReact: (movie: RefinementMovie, reaction: 'like' | 'dislike') => void;
}

function MovieTasteCard({ movie, selectedFeedback, onReact }: MovieTasteCardProps) {
  const displayLanguage = movie.language?.trim() && movie.language.toLowerCase() !== 'unknown'
    ? movie.language
    : 'Language metadata incomplete';

  return (
    <article className="overflow-hidden rounded-[28px] border border-slate-700/50 bg-[linear-gradient(180deg,rgba(30,41,59,0.78),rgba(15,23,42,0.96))] shadow-[0_22px_60px_rgba(2,6,23,0.26)] transition-transform duration-300 hover:-translate-y-1">
      <div className="relative aspect-[4/3] overflow-hidden">
        <img
          src={movie.posterUrl}
          alt={movie.title}
          className="h-full w-full object-cover"
          onError={(event) => {
            (event.target as HTMLImageElement).src = 'https://via.placeholder.com/300x450?text=Movie';
          }}
        />
        <div className="absolute inset-0 bg-gradient-to-t from-slate-950 via-slate-950/30 to-transparent" />
        <div className="absolute left-4 right-4 top-4 flex items-start justify-between gap-3">
          <span className="rounded-full border border-white/15 bg-black/35 px-3 py-1 text-[11px] font-semibold uppercase tracking-[0.18em] text-white backdrop-blur">
            {movie.vibe}
          </span>
          <span className="rounded-full border border-amber-400/30 bg-amber-400/15 px-3 py-1 text-xs font-semibold text-amber-200">
            {movie.rating}
          </span>
        </div>
        <div className="absolute bottom-4 left-4 right-4">
          <p className="text-xs uppercase tracking-[0.18em] text-white/70">{movie.year} • {displayLanguage}</p>
          <h2 className="mt-1 text-2xl font-bold text-white">{movie.title}</h2>
          <p className="mt-2 max-w-xl text-sm text-white/80">{movie.description}</p>
        </div>
      </div>

      <div className="space-y-4 p-5">
        <div className="flex flex-wrap gap-2">
          {movie.genres.map((genre) => (
            <span
              key={genre}
              className="rounded-full border border-slate-600/50 bg-slate-800/70 px-3 py-1 text-xs font-medium text-slate-200"
            >
              {genre}
            </span>
          ))}
        </div>

        <div className="rounded-2xl border border-slate-700/50 bg-slate-900/40 p-4">
          <p className="text-xs font-semibold uppercase tracking-[0.18em] text-brand-text-muted">Director Signal</p>
          <p className="mt-2 text-sm text-brand-text">{movie.director}</p>
        </div>

        <div className="grid grid-cols-2 gap-3">
          <button
            onClick={() => onReact(movie, 'like')}
            className={`rounded-2xl px-4 py-3 text-sm font-semibold transition-all ${
              selectedFeedback === 'like'
                ? 'border border-emerald-300/60 bg-emerald-500/20 text-emerald-100 shadow-[0_10px_25px_rgba(16,185,129,0.18)]'
                : 'border border-emerald-500/30 bg-emerald-500/10 text-emerald-200 hover:bg-emerald-500/20'
            }`}
          >
            ❤️ Love This Lane
          </button>
          <button
            onClick={() => onReact(movie, 'dislike')}
            className={`rounded-2xl px-4 py-3 text-sm font-semibold transition-all ${
              selectedFeedback === 'dislike'
                ? 'border border-red-300/60 bg-red-500/20 text-red-100 shadow-[0_10px_25px_rgba(239,68,68,0.18)]'
                : 'border border-red-500/30 bg-red-500/10 text-red-200 hover:bg-red-500/20'
            }`}
          >
            👎 Not My Taste
          </button>
        </div>
      </div>
    </article>
  );
}
