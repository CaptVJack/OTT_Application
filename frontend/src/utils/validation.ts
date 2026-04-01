/**
 * Utility functions for form validation
 * 
 * Provides validation rules and error handling for forms
 */

import { FormValidationResult, FormValidationError } from '@/types';

/**
 * Validate email format
 */
export const validateEmail = (email: string): boolean => {
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  return emailRegex.test(email);
};

/**
 * Validate required field
 */
export const validateRequired = (value: any): boolean => {
  return value !== null && value !== undefined && value !== '';
};

/**
 * Validate minimum length
 */
export const validateMinLength = (value: string, min: number): boolean => {
  return value.length >= min;
};

/**
 * Generic form validation function
 */
export const validateForm = (
  data: Record<string, any>,
  rules: Record<string, (value: any) => boolean | string>
): FormValidationResult => {
  const errors: FormValidationError[] = [];

  Object.entries(rules).forEach(([field, validate]) => {
    const value = data[field];
    const result = validate(value);

    if (result !== true) {
      errors.push({
        field,
        message: typeof result === 'string' ? result : `${field} is invalid`,
      });
    }
  });

  return {
    isValid: errors.length === 0,
    errors,
  };
};

/**
 * Create validation rule for required field
 */
export const required = (message = 'This field is required') => {
  return (value: any) => validateRequired(value) || message;
};

/**
 * Create validation rule for minimum length
 */
export const minLength = (min: number, message?: string) => {
  return (value: string) => 
    validateMinLength(value, min) || 
    message || 
    `Minimum ${min} characters required`;
};

/**
 * Create validation rule for email
 */
export const email = (message = 'Invalid email address') => {
  return (value: string) => 
    !value || validateEmail(value) || message;
};
