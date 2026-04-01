/**
 * Onboarding Form Validation
 * 
 * Validation rules for the initial onboarding screen
 */

export interface OnboardingFormData {
  country: string;
  ottServices: string[];
  languages: string[];
  genres: string[];
  contentTypes: string[];
}

export interface OnboardingFormErrors {
  country?: string;
  ottServices?: string;
  languages?: string;
  genres?: string;
  contentTypes?: string;
}

/**
 * Validate onboarding form data
 * 
 * Returns an object with error messages for invalid fields.
 * Empty object means all validation passed.
 */
export const validateOnboardingForm = (data: OnboardingFormData): OnboardingFormErrors => {
  const errors: OnboardingFormErrors = {};

  // Validate country
  if (!data.country || data.country.trim() === '') {
    errors.country = 'Please select your country or region';
  }

  // Validate OTT services
  if (!data.ottServices || data.ottServices.length === 0) {
    errors.ottServices = 'Please select at least one streaming service';
  }

  // Validate languages
  if (!data.languages || data.languages.length === 0) {
    errors.languages = 'Please select at least one language';
  }

  // Validate genres
  if (!data.genres || data.genres.length === 0) {
    errors.genres = 'Please select at least one genre';
  }

  // Validate content types
  if (!data.contentTypes || data.contentTypes.length === 0) {
    errors.contentTypes = 'Please select at least one content type';
  }

  return errors;
};

/**
 * Check if form is valid (no errors)
 */
export const isFormValid = (errors: OnboardingFormErrors): boolean => {
  return Object.keys(errors).length === 0;
};
