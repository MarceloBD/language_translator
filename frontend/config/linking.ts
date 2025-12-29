/**
 * Deep Linking configuration for Expo Router
 */

import * as Linking from 'expo-linking';

export const prefix = Linking.createURL('/');

export const linking = {
  prefixes: [prefix, 'ocr-translation://', 'https://ocr-translation.app'],
  config: {
    screens: {
      index: '',
      results: 'results/:id',
      'subscription/plans': 'subscription/plans',
      'subscription/success': 'subscription/success',
      '(tabs)': {
        screens: {
          'home/index': 'home',
          'history/index': 'history',
          'account/index': 'account',
        },
      },
      '(auth)': {
        screens: {
          login: 'login',
        },
      },
      onboarding: 'onboarding',
    },
  },
};

/**
 * Parse deep link URL with validation
 * SECURITY FIX: Sanitize parameters to prevent injection
 */
export const parseDeepLink = (url: string) => {
  const { hostname, path, queryParams } = Linking.parse(url);
  
  // Sanitize query parameters
  const sanitizedParams: Record<string, string> = {};
  if (queryParams) {
    for (const [key, value] of Object.entries(queryParams)) {
      if (typeof value === 'string') {
        // Remove potentially malicious characters
        sanitizedParams[key] = value.replace(/[<>\"']/g, '');
      }
    }
  }
  
  return { hostname, path, queryParams: sanitizedParams };
};

/**
 * Create deep link for sharing results
 */
export const createResultLink = (resultId: string): string => {
  return Linking.createURL(`results/${resultId}`);
};

/**
 * Create deep link for subscription plans
 */
export const createSubscriptionLink = (): string => {
  return Linking.createURL('subscription/plans');
};

/**
 * Handle incoming deep links
 */
export const handleDeepLink = (url: string, router: any) => {
  const { path, queryParams } = parseDeepLink(url);
  
  if (!path) return;

  // Handle different paths
  if (path.startsWith('results/')) {
    const resultId = path.replace('results/', '');
    router.push(`/results?id=${resultId}`);
  } else if (path === 'subscription/plans') {
    router.push('/subscription/plans');
  } else if (path === 'home') {
    router.push('/home');
  }
  
  // Add more path handlers as needed
};

