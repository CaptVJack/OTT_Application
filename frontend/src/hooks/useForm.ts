/**
 * Custom hook for form state management
 * 
 * Provides easy form handling with validation
 */

import { useState, useCallback } from 'react';
import { FormValidationResult } from '@/types';

interface UseFormOptions {
  initialValues: Record<string, any>;
  validate?: (data: Record<string, any>) => FormValidationResult;
  onSubmit: (data: Record<string, any>) => void | Promise<void>;
}

export function useForm(options: UseFormOptions) {
  const { initialValues, validate, onSubmit } = options;
  const [values, setValues] = useState(initialValues);
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [touched, setTouched] = useState<Record<string, boolean>>({});
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleChange = useCallback(
    (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>) => {
      const { name, value, type } = e.target;
      const finalValue = type === 'checkbox' ? (e.target as HTMLInputElement).checked : value;

      setValues((prev) => ({
        ...prev,
        [name]: finalValue,
      }));
    },
    []
  );

  const handleBlur = useCallback((e: React.FocusEvent<HTMLInputElement | HTMLTextAreaElement>) => {
    const { name } = e.target;
    setTouched((prev) => ({
      ...prev,
      [name]: true,
    }));
  }, []);

  const handleSubmit = useCallback(
    async (e: React.FormEvent<HTMLFormElement>) => {
      e.preventDefault();

      setIsSubmitting(true);

      try {
        if (validate) {
          const result = validate(values);
          setErrors(
            result.errors.reduce(
              (acc: Record<string, string>, error) => {
                acc[error.field] = error.message;
                return acc;
              },
              {} as Record<string, string>
            )
          );

          if (!result.isValid) {
            setIsSubmitting(false);
            return;
          }
        }

        await onSubmit(values);
      } finally {
        setIsSubmitting(false);
      }
    },
    [values, validate, onSubmit]
  );

  const reset = useCallback(() => {
    setValues(initialValues);
    setErrors({});
    setTouched({});
  }, [initialValues]);

  const setFieldValue = useCallback((name: string, value: any) => {
    setValues((prev) => ({
      ...prev,
      [name]: value,
    }));
  }, []);

  return {
    values,
    errors,
    touched,
    isSubmitting,
    handleChange,
    handleBlur,
    handleSubmit,
    reset,
    setFieldValue,
  };
}
