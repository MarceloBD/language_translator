/**
 * Analytics service for tracking user behavior
 * Simple implementation without external services
 */

import AsyncStorage from '@react-native-async-storage/async-storage';

const ANALYTICS_STORAGE_KEY = '@analytics_events';

export interface AnalyticsEvent {
  name: string;
  properties?: Record<string, any>;
  timestamp: number;
}

class AnalyticsService {
  private events: AnalyticsEvent[] = [];
  private maxStoredEvents = 100;

  /**
   * Track an event
   */
  async track(eventName: string, properties?: Record<string, any>): Promise<void> {
    const event: AnalyticsEvent = {
      name: eventName,
      properties,
      timestamp: Date.now(),
    };

    this.events.push(event);

    // Keep only last maxStoredEvents
    if (this.events.length > this.maxStoredEvents) {
      this.events = this.events.slice(-this.maxStoredEvents);
    }

    // Save to storage
    await this.saveEvents();

    // SECURITY FIX: Sanitize analytics data before logging
    if (__DEV__) {
      console.log('📊 Analytics:', eventName, this.sanitizeProperties(properties));
    }
  }

  /**
   * Track screen view
   */
  async trackScreen(screenName: string, properties?: Record<string, any>): Promise<void> {
    await this.track('screen_view', {
      screen: screenName,
      ...properties,
    });
  }

  /**
   * Track OCR processing
   */
  async trackOCR(properties: {
    targetLanguage: string;
    sourceLanguage?: string;
    success: boolean;
    duration?: number;
  }): Promise<void> {
    await this.track('ocr_process', properties);
  }

  /**
   * Track subscription events
   */
  async trackSubscription(action: 'view' | 'subscribe' | 'cancel', plan?: string): Promise<void> {
    await this.track('subscription', {
      action,
      plan,
    });
  }

  /**
   * Track user actions
   */
  async trackAction(action: string, properties?: Record<string, any>): Promise<void> {
    await this.track('user_action', {
      action,
      ...properties,
    });
  }

  /**
   * Get all tracked events
   */
  async getEvents(): Promise<AnalyticsEvent[]> {
    try {
      const stored = await AsyncStorage.getItem(ANALYTICS_STORAGE_KEY);
      if (stored) {
        this.events = JSON.parse(stored);
      }
      return this.events;
    } catch (error) {
      console.error('Error loading analytics events:', error);
      return [];
    }
  }

  /**
   * Save events to storage
   */
  private async saveEvents(): Promise<void> {
    try {
      await AsyncStorage.setItem(ANALYTICS_STORAGE_KEY, JSON.stringify(this.events));
    } catch (error) {
      console.error('Error saving analytics events:', error);
    }
  }

  /**
   * Clear all events
   */
  async clearEvents(): Promise<void> {
    this.events = [];
    await AsyncStorage.removeItem(ANALYTICS_STORAGE_KEY);
  }

  /**
   * Sanitize properties to remove PII
   * SECURITY FIX: Remove sensitive data from analytics
   */
  private sanitizeProperties(properties?: Record<string, any>): Record<string, any> | undefined {
    if (!properties) return undefined;

    const sanitized = { ...properties };
    const piiFields = ['email', 'phone', 'address', 'name', 'user_id', 'ip', 'token', 'password'];

    for (const field of piiFields) {
      if (field in sanitized) {
        delete sanitized[field];
      }
    }

    // Truncate long strings
    for (const [key, value] of Object.entries(sanitized)) {
      if (typeof value === 'string' && value.length > 100) {
        sanitized[key] = value.substring(0, 100) + '...';
      }
    }

    return sanitized;
  }

  /**
   * Get analytics summary
   */
  async getSummary(): Promise<{
    totalEvents: number;
    ocrCount: number;
    screenViews: number;
    lastEventTime: number | null;
  }> {
    const events = await this.getEvents();
    
    return {
      totalEvents: events.length,
      ocrCount: events.filter(e => e.name === 'ocr_process').length,
      screenViews: events.filter(e => e.name === 'screen_view').length,
      lastEventTime: events.length > 0 ? events[events.length - 1].timestamp : null,
    };
  }
}

export const analyticsService = new AnalyticsService();

/**
 * Common analytics events
 */
export const AnalyticsEvents = {
  // App lifecycle
  APP_OPENED: 'app_opened',
  APP_CLOSED: 'app_closed',
  
  // Authentication
  LOGIN_SUCCESS: 'login_success',
  LOGIN_FAILED: 'login_failed',
  LOGOUT: 'logout',
  
  // OCR
  OCR_STARTED: 'ocr_started',
  OCR_COMPLETED: 'ocr_completed',
  OCR_FAILED: 'ocr_failed',
  
  // Images
  IMAGE_CAPTURED: 'image_captured',
  IMAGE_SELECTED: 'image_selected',
  IMAGE_EDITED: 'image_edited',
  
  // Translation
  TRANSLATION_VIEWED: 'translation_viewed',
  TRANSLATION_SHARED: 'translation_shared',
  TRANSLATION_COPIED: 'translation_copied',
  WORD_TRANSLATION_VIEWED: 'word_translation_viewed',
  
  // Subscription
  SUBSCRIPTION_VIEWED: 'subscription_viewed',
  SUBSCRIPTION_STARTED: 'subscription_started',
  SUBSCRIPTION_COMPLETED: 'subscription_completed',
  SUBSCRIPTION_CANCELLED: 'subscription_cancelled',
  
  // Settings
  LANGUAGE_CHANGED: 'language_changed',
  THEME_CHANGED: 'theme_changed',
  NOTIFICATIONS_ENABLED: 'notifications_enabled',
  NOTIFICATIONS_DISABLED: 'notifications_disabled',
  
  // Errors
  ERROR_OCCURRED: 'error_occurred',
} as const;

