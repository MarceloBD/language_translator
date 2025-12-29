/**
 * React Query hook for fetching supported languages
 */

import { useQuery } from '@tanstack/react-query';
import { apiService } from '@/services/api';
import type { LanguagesResponse } from '@/types/api';

export const LANGUAGES_QUERY_KEY = ['languages'] as const;

export const useLanguages = () => {
  return useQuery({
    queryKey: LANGUAGES_QUERY_KEY,
    queryFn: () => apiService.getLanguages(),
    staleTime: Infinity, // Languages rarely change, cache forever
    cacheTime: Infinity, // Keep in cache forever
    retry: 2, // Only retry twice for languages
  });
};

// Pre-defined fallback languages in case API fails
export const FALLBACK_LANGUAGES: LanguagesResponse = {
  languages: [
    { code: 'en', name: 'English', native_name: 'English' },
    { code: 'es', name: 'Spanish', native_name: 'Español' },
    { code: 'pt', name: 'Portuguese', native_name: 'Português' },
    { code: 'fr', name: 'French', native_name: 'Français' },
    { code: 'de', name: 'German', native_name: 'Deutsch' },
    { code: 'zh', name: 'Chinese', native_name: '中文' },
    { code: 'ja', name: 'Japanese', native_name: '日本語' },
    { code: 'ko', name: 'Korean', native_name: '한국어' },
    { code: 'ar', name: 'Arabic', native_name: 'العربية' },
    { code: 'ru', name: 'Russian', native_name: 'Русский' },
  ],
};

