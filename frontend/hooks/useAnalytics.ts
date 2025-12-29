/**
 * React hook for analytics
 */

import { useEffect } from 'react';
import { analyticsService, AnalyticsEvents } from '@/services/analytics';
import { usePathname } from 'expo-router';

export const useAnalytics = () => {
  const pathname = usePathname();

  // Track screen views automatically
  useEffect(() => {
    if (pathname) {
      analyticsService.trackScreen(pathname);
    }
  }, [pathname]);

  const track = async (eventName: string, properties?: Record<string, any>) => {
    await analyticsService.track(eventName, properties);
  };

  const trackScreen = async (screenName: string, properties?: Record<string, any>) => {
    await analyticsService.trackScreen(screenName, properties);
  };

  const trackAction = async (action: string, properties?: Record<string, any>) => {
    await analyticsService.trackAction(action, properties);
  };

  const trackOCR = async (properties: {
    targetLanguage: string;
    sourceLanguage?: string;
    success: boolean;
    duration?: number;
  }) => {
    await analyticsService.trackOCR(properties);
  };

  const trackSubscription = async (action: 'view' | 'subscribe' | 'cancel', plan?: string) => {
    await analyticsService.trackSubscription(action, plan);
  };

  return {
    track,
    trackScreen,
    trackAction,
    trackOCR,
    trackSubscription,
    AnalyticsEvents,
  };
};

