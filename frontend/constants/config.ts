/**
 * Application configuration constants
 */

// API Configuration
export const API_BASE_URL = __DEV__ 
  ? 'http://localhost:8000' 
  : 'https://your-production-api.com';

// Supabase Configuration
export const SUPABASE_URL = 'https://your-project.supabase.co';
export const SUPABASE_ANON_KEY = 'your-supabase-anon-key';

// Stripe Configuration
export const STRIPE_PUBLISHABLE_KEY = __DEV__
  ? 'pk_test_your_stripe_test_key'
  : 'pk_live_your_stripe_live_key';

// Image processing
export const IMAGE_MAX_WIDTH = 1920;
export const IMAGE_MAX_HEIGHT = 1080;
export const IMAGE_COMPRESSION_QUALITY = 0.8;

// Timeouts
export const API_TIMEOUT_MS = 120000; // 2 minutes for OCR processing

// Default settings
export const DEFAULT_TARGET_LANGUAGE = 'en';

// Storage keys
export const STORAGE_KEYS = {
  TARGET_LANGUAGE: '@ocr_translation/target_language',
  TRANSLATION_HISTORY: '@ocr_translation/history',
  APP_SETTINGS: '@ocr_translation/settings',
  AUTH_TOKEN: '@ocr_translation/auth_token',
  USER_DATA: '@ocr_translation/user_data',
} as const;

// App scheme for OAuth redirects
export const APP_SCHEME = 'ocr-translation';

// OAuth redirect URL
export const getOAuthRedirectUrl = (): string => {
  if (__DEV__) {
    return 'exp://localhost:8081';
  }
  return `${APP_SCHEME}://`;
};
