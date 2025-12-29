/**
 * Application configuration constants
 * 
 * SECURITY NOTE: All sensitive keys should come from environment variables,
 * not hardcoded values. Use .env files that are not committed to git.
 */

import Constants from 'expo-constants';

// API Configuration
export const API_BASE_URL = __DEV__ 
  ? process.env.EXPO_PUBLIC_API_URL || 'http://localhost:8000'
  : process.env.EXPO_PUBLIC_API_URL || 'https://your-production-api.com';

// WebSocket Configuration
export const WS_BASE_URL = __DEV__
  ? process.env.EXPO_PUBLIC_WS_URL || 'ws://localhost:8000'
  : process.env.EXPO_PUBLIC_WS_URL || 'wss://your-production-api.com';

// Sentry Configuration (for Error Boundaries)
export const SENTRY_DSN = process.env.EXPO_PUBLIC_SENTRY_DSN || '';

// Supabase Configuration
// SECURITY: These should come from environment variables
export const SUPABASE_URL = process.env.EXPO_PUBLIC_SUPABASE_URL || Constants.expoConfig?.extra?.supabaseUrl || '';
export const SUPABASE_ANON_KEY = process.env.EXPO_PUBLIC_SUPABASE_ANON_KEY || Constants.expoConfig?.extra?.supabaseAnonKey || '';

// Stripe Configuration
// SECURITY: Use test keys in development, live keys in production
export const STRIPE_PUBLISHABLE_KEY = __DEV__
  ? (process.env.EXPO_PUBLIC_STRIPE_TEST_KEY || Constants.expoConfig?.extra?.stripeTestKey || '')
  : (process.env.EXPO_PUBLIC_STRIPE_LIVE_KEY || Constants.expoConfig?.extra?.stripeLiveKey || '');

// Warn if keys are missing in production
if (!__DEV__ && (!SUPABASE_URL || !SUPABASE_ANON_KEY || !STRIPE_PUBLISHABLE_KEY)) {
  console.error('SECURITY WARNING: Missing required environment variables in production');
}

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
