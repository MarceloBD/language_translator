/**
 * Initialize monitoring services
 * Call this early in app lifecycle
 */

import * as Sentry from '@sentry/react-native';
import { SENTRY_DSN } from '@/constants/config';
import { errorMonitoring } from './errorMonitoring';
import NetInfo from '@react-native-community/netinfo';

export const initializeMonitoring = (): void => {
  // Initialize Sentry
  if (SENTRY_DSN) {
    Sentry.init({
      dsn: SENTRY_DSN,
      debug: __DEV__,
      environment: __DEV__ ? 'development' : 'production',
      enableAutoSessionTracking: true,
      sessionTrackingIntervalMillis: 30000,
      tracesSampleRate: __DEV__ ? 1.0 : 0.2, // 100% in dev, 20% in prod
      enableNative: true,
      enableNativeNagger: __DEV__,
      attachStacktrace: true,
      maxBreadcrumbs: 50,
      beforeSend(event, hint) {
        // Filter out sensitive data
        if (event.request?.cookies) {
          delete event.request.cookies;
        }
        if (event.request?.headers) {
          // Remove auth headers
          delete event.request.headers.Authorization;
          delete event.request.headers.Cookie;
        }
        return event;
      },
    });

    if (__DEV__) {
      console.log('✅ Sentry initialized');
    }
  } else if (__DEV__) {
    console.warn('⚠️  Sentry DSN not configured');
  }

  // Set up network state monitoring
  NetInfo.addEventListener((state) => {
    if (state.isConnected) {
      // Upload queued errors when online
      errorMonitoring.uploadQueuedErrors();
    }
    
    errorMonitoring.addBreadcrumb({
      category: 'network',
      message: `Network ${state.isConnected ? 'connected' : 'disconnected'}: ${state.type}`,
      level: 'info',
      data: { isConnected: state.isConnected, type: state.type },
    });
  });

  if (__DEV__) {
    console.log('✅ Error monitoring initialized');
  }
};

