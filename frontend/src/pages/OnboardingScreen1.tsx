/**
 * Onboarding Screen 1: Collection of User Preferences
 * 
 * Collects:
 * - Country/Region
 * - OTT Subscriptions
 * - Preferred Languages
 * - Preferred Genres
 * - Content Types
 * 
 * Shows: Step 1 of 5 progress
 * 
 * Validates all fields before allowing continue
 * Stores all data in Zustand store
 */

import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useRecommendationStore } from '@/store/recommendationStore';
import { OnboardingStep } from '@/types';
import { MultiSelect, Select } from '@/components/forms/SelectComponents';
import {
  COUNTRIES,
  OTT_SERVICES,
  LANGUAGES,
  GENRES,
  CONTENT_TYPES,
} from '@/data/onboardingOptions';
import {
  validateOnboardingForm,
  isFormValid,
  OnboardingFormData,
  OnboardingFormErrors,
} from '@/utils/onboardingValidation';

export default function OnboardingScreen1() {
  const navigate = useNavigate();
  const { goToStep, completeStep, updatePreferences, getPreferences } = useRecommendationStore();

  // Get saved preferences or initialize with empty values
  const savedPreferences = getPreferences();
  const [formData, setFormData] = useState<OnboardingFormData>({
    country: (savedPreferences.country as string) || '',
    ottServices: (savedPreferences.ottServices as string[]) || [],
    languages: (savedPreferences.languages as string[]) || [],
    genres: (savedPreferences.genres as string[]) || [],
    contentTypes: (savedPreferences.contentTypes as string[]) || [],
  });

  const [errors, setErrors] = useState<OnboardingFormErrors>({});
  const [touched, setTouched] = useState<Record<string, boolean>>({});

  // Validate form whenever data changes - validate immediately, not just when touched
  useEffect(() => {
    const newErrors = validateOnboardingForm(formData);
    setErrors(newErrors);
  }, [formData]);

  const handleCountryChange = (value: string) => {
    setFormData((prev) => ({ ...prev, country: value }));
    setTouched((prev) => ({ ...prev, country: true }));
  };

  const handleOTTChange = (services: string[]) => {
    setFormData((prev) => ({ ...prev, ottServices: services }));
    setTouched((prev) => ({ ...prev, ottServices: true }));
  };

  const handleLanguagesChange = (languages: string[]) => {
    setFormData((prev) => ({ ...prev, languages }));
    setTouched((prev) => ({ ...prev, languages: true }));
  };

  const handleGenresChange = (genres: string[]) => {
    setFormData((prev) => ({ ...prev, genres }));
    setTouched((prev) => ({ ...prev, genres: true }));
  };

  const handleContentTypesChange = (types: string[]) => {
    setFormData((prev) => ({ ...prev, contentTypes: types }));
    setTouched((prev) => ({ ...prev, contentTypes: true }));
  };

  const applyPreset = (preset: 'india' | 'global') => {
    if (preset === 'india') {
      setFormData((prev) => ({
        ...prev,
        country: 'IN',
        languages: prev.languages.length ? prev.languages : ['hi', 'en', 'ta'],
        ottServices: prev.ottServices.length ? prev.ottServices : ['netflix', 'prime', 'disney'],
      }));
      return;
    }

    setFormData((prev) => ({
      ...prev,
      languages: prev.languages.length ? prev.languages : ['en'],
      ottServices: prev.ottServices.length ? prev.ottServices : ['netflix', 'prime'],
      contentTypes: prev.contentTypes.length ? prev.contentTypes : ['movies', 'series'],
    }));
  };

  const handleContinue = () => {
    // Validate all fields
    const newErrors = validateOnboardingForm(formData);
    setErrors(newErrors);
    
    // Mark all fields as touched
    setTouched({
      country: true,
      ottServices: true,
      languages: true,
      genres: true,
      contentTypes: true,
    });

    // If valid, save and proceed
    if (isFormValid(newErrors)) {
      updatePreferences(formData);
      completeStep(OnboardingStep.ONBOARDING);
      goToStep(OnboardingStep.PSYCHOMETRIC);
      navigate('/psychometric');
    }
  };

  const isValid = isFormValid(errors);

  return (
    <div className="min-h-screen cinematic-page p-4 md:p-8">
      <div className="max-w-4xl mx-auto space-y-8">
        {/* Header with Progress */}
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <h1 className="section-title">Let's Get Started</h1>
            <div className="text-sm font-semibold text-brand-text-muted">Step 1 of 5</div>
          </div>

          {/* Progress Bar */}
          <div className="w-full bg-slate-700/30 rounded-full h-2">
            <div
              className="bg-gradient-to-r from-brand-accent to-brand-secondary h-2 rounded-full transition-all duration-300"
              style={{ width: '20%' }}
            />
          </div>

          <p className="section-subtitle">
            Tell us about your streaming preferences and what you love to watch
          </p>

          <div className="flex flex-wrap gap-2">
            <button
              type="button"
              onClick={() => applyPreset('india')}
              className="rounded-full border border-amber-400/40 bg-amber-300/10 px-3 py-1.5 text-xs font-semibold text-amber-200 transition-colors hover:bg-amber-300/20"
            >
              Use India preset
            </button>
            <button
              type="button"
              onClick={() => applyPreset('global')}
              className="rounded-full border border-sky-400/35 bg-sky-300/10 px-3 py-1.5 text-xs font-semibold text-sky-200 transition-colors hover:bg-sky-300/20"
            >
              Use global preset
            </button>
          </div>
        </div>

        {/* Form */}
        <div className="space-y-8">
          {/* Country Selection */}
          <div className="bg-slate-800/30 p-6 rounded-lg border border-slate-700/50 space-y-4">
            <Select
              label="Country / Region"
              options={COUNTRIES}
              value={formData.country}
              onChange={handleCountryChange}
              error={touched.country ? errors.country : undefined}
              required
              placeholder="Select your country..."
            />
            <p className="text-xs text-brand-text-muted">
              ℹ️ This helps us show content available in your region
            </p>
          </div>

          {/* OTT Services Selection */}
          <div className="bg-slate-800/30 p-6 rounded-lg border border-slate-700/50 space-y-4">
            <MultiSelect
              label="Streaming Services"
              options={OTT_SERVICES}
              selected={formData.ottServices}
              onChange={handleOTTChange}
              error={touched.ottServices ? errors.ottServices : undefined}
              variant="ott"
              required
            />
            <p className="text-xs text-brand-text-muted">
              ℹ️ Select all services you have access to. We'll show content available on your subscriptions.
            </p>
          </div>

          {/* Languages Selection */}
          <div className="bg-slate-800/30 p-6 rounded-lg border border-slate-700/50 space-y-4">
            <MultiSelect
              label="Preferred Languages"
              options={LANGUAGES}
              selected={formData.languages}
              onChange={handleLanguagesChange}
              error={touched.languages ? errors.languages : undefined}
              variant="language"
              required
            />
            <p className="text-xs text-brand-text-muted">
              ℹ️ You can select multiple languages. We'll filter recommendations based on these preferences.
            </p>
          </div>

          {/* Genres Selection */}
          <div className="bg-slate-800/30 p-6 rounded-lg border border-slate-700/50 space-y-4">
            <MultiSelect
              label="Favorite Genres"
              options={GENRES}
              selected={formData.genres}
              onChange={handleGenresChange}
              error={touched.genres ? errors.genres : undefined}
              variant="genre"
              required
            />
            <p className="text-xs text-brand-text-muted">
              ℹ️ Pick your favorite genres. This helps personalize your recommendations.
            </p>
          </div>

          {/* Content Types Selection */}
          <div className="bg-slate-800/30 p-6 rounded-lg border border-slate-700/50 space-y-4">
            <MultiSelect
              label="Content Types"
              options={CONTENT_TYPES}
              selected={formData.contentTypes}
              onChange={handleContentTypesChange}
              error={touched.contentTypes ? errors.contentTypes : undefined}
              variant="default"
              required
            />
            <p className="text-xs text-brand-text-muted">
              ℹ️ Choose what types of content interest you most.
            </p>
          </div>
        </div>

        {/* Summary Card */}
        {isValid && (
          <div className="card p-6 bg-gradient-to-r from-brand-accent/10 to-brand-secondary/10 border-brand-accent/30 space-y-3 animate-slide-up">
            <p className="text-sm font-semibold text-brand-text">✨ Your Preferences Summary</p>
            <div className="grid grid-cols-2 gap-4 text-sm text-brand-text-muted">
              <div>
                <p className="font-medium text-brand-text">Region</p>
                <p>{COUNTRIES.find((c) => c.id === formData.country)?.name || '-'}</p>
              </div>
              <div>
                <p className="font-medium text-brand-text">Services</p>
                <p>{formData.ottServices.length} selected</p>
              </div>
              <div>
                <p className="font-medium text-brand-text">Languages</p>
                <p>{formData.languages.length} selected</p>
              </div>
              <div>
                <p className="font-medium text-brand-text">Genres & Types</p>
                <p>{formData.genres.length + formData.contentTypes.length} selected</p>
              </div>
            </div>
          </div>
        )}

        {/* Navigation Buttons */}
        <div className="sticky bottom-4 z-20 mt-8 flex gap-4 rounded-2xl border border-slate-700/60 bg-slate-950/80 p-3 backdrop-blur">
          <button
            onClick={() => navigate('/')}
            className="flex-1 btn-ghost"
          >
            Back
          </button>
          <button
            onClick={handleContinue}
            disabled={!isValid}
            className={isValid ? 'flex-1 btn-primary' : 'flex-1 btn-disabled'}
          >
            Continue to Mood Profile
          </button>
        </div>

        {/* Helper Text */}
        {!isValid && Object.keys(errors).length > 0 && (
          <div className="space-y-2">
            <div className="text-center text-sm text-brand-text-muted">
              ℹ️ Please complete the following:
            </div>
            <ul className="max-w-sm mx-auto text-xs text-brand-text-muted space-y-1">
              {errors.country && <li>• {errors.country}</li>}
              {errors.ottServices && <li>• {errors.ottServices}</li>}
              {errors.languages && <li>• {errors.languages}</li>}
              {errors.genres && <li>• {errors.genres}</li>}
              {errors.contentTypes && <li>• {errors.contentTypes}</li>}
            </ul>
          </div>
        )}
      </div>
    </div>
  );
}
