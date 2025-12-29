/**
 * Centralized Error Monitoring and Reporting Service
 * Comprehensive error handling with context, categorization, and recovery
 */

import * as Sentry from '@sentry/react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { Platform } from 'react-native';
import NetInfo from '@react-native-community/netinfo';

// Error severity levels
export enum ErrorSeverity {
  DEBUG = 'debug',
  INFO = 'info',
  WARNING = 'warning',
  ERROR = 'error',
  FATAL = 'fatal',
}

// Error categories
export enum ErrorCategory {
  NETWORK = 'network',
  API = 'api',
  AUTH = 'auth',
  PAYMENT = 'payment',
  OCR = 'ocr',
  STORAGE = 'storage',
  PERMISSION = 'permission',
  UI = 'ui',
  UNKNOWN = 'unknown',
}

// Error with context
export interface ErrorContext {
  errorId: string;
  timestamp: number;
  severity: ErrorSeverity;
  category: ErrorCategory;
  message: string;
  stack?: string;
  userId?: string;
  userEmail?: string;
  
  // Device context
  platform: string;
  osVersion: string;
  appVersion: string;
  
  // Network context
  isConnected: boolean;
  connectionType?: string;
  
  // App context
  screen?: string;
  action?: string;
  breadcrumbs: Breadcrumb[];
  
  // Additional data
  extra?: Record<string, any>;
}

export interface Breadcrumb {
  timestamp: number;
  category: string;
  message: string;
  level: string;
  data?: Record<string, any>;
}

// Error recovery suggestion
export interface RecoverySuggestion {
  title: string;
  message: string;
  action?: {
    label: string;
    callback: () => void;
  };
}

class ErrorMonitoringService {
  private breadcrumbs: Breadcrumb[] = [];
  private maxBreadcrumbs = 50;
  private errorQueue: ErrorContext[] = [];
  private lastErrors: Map<string, number> = new Map(); // For deduplication
  private deduplicationWindow = 60000; // 1 minute

  constructor() {
    this.setupGlobalHandlers();
    this.loadQueuedErrors();
  }

  /**
   * Setup global error handlers
   */
  private setupGlobalHandlers(): void {
    // Handle unhandled promise rejections
    if (global.Promise) {
      const originalRejection = Promise.prototype['catch'];
      Promise.prototype['catch'] = function (onRejected: any) {
        if (!onRejected) {
          onRejected = (error: Error) => {
            errorMonitoring.captureException(error, {
              category: ErrorCategory.UNKNOWN,
              severity: ErrorSeverity.ERROR,
              extra: { type: 'unhandled_rejection' },
            });
            throw error;
          };
        }
        return originalRejection.call(this, onRejected);
      };
    }

    // Handle uncaught errors (React Native specific)
    if (global.ErrorUtils) {
      const originalHandler = global.ErrorUtils.getGlobalHandler();
      global.ErrorUtils.setGlobalHandler((error: Error, isFatal?: boolean) => {
        errorMonitoring.captureException(error, {
          category: ErrorCategory.UNKNOWN,
          severity: isFatal ? ErrorSeverity.FATAL : ErrorSeverity.ERROR,
          extra: { isFatal },
        });
        
        if (originalHandler) {
          originalHandler(error, isFatal);
        }
      });
    }
  }

  /**
   * Add breadcrumb for context
   */
  addBreadcrumb(breadcrumb: Omit<Breadcrumb, 'timestamp'>): void {
    const fullBreadcrumb: Breadcrumb = {
      ...breadcrumb,
      timestamp: Date.now(),
    };

    this.breadcrumbs.push(fullBreadcrumb);

    // Keep only recent breadcrumbs
    if (this.breadcrumbs.length > this.maxBreadcrumbs) {
      this.breadcrumbs = this.breadcrumbs.slice(-this.maxBreadcrumbs);
    }

    // Also send to Sentry
    Sentry.addBreadcrumb({
      category: breadcrumb.category,
      message: breadcrumb.message,
      level: breadcrumb.level as any,
      data: breadcrumb.data,
    });
  }

  /**
   * Capture exception with full context
   */
  async captureException(
    error: Error,
    options?: {
      category?: ErrorCategory;
      severity?: ErrorSeverity;
      userId?: string;
      userEmail?: string;
      screen?: string;
      action?: string;
      extra?: Record<string, any>;
    }
  ): Promise<void> {
    try {
      // Check for duplicates
      const errorKey = `${error.message}-${error.stack}`;
      const lastOccurrence = this.lastErrors.get(errorKey);
      if (lastOccurrence && Date.now() - lastOccurrence < this.deduplicationWindow) {
        // Skip duplicate error
        return;
      }
      this.lastErrors.set(errorKey, Date.now());

      // Get network state
      const netState = await NetInfo.fetch();

      // Build error context
      const errorContext: ErrorContext = {
        errorId: this.generateErrorId(),
        timestamp: Date.now(),
        severity: options?.severity || ErrorSeverity.ERROR,
        category: options?.category || this.categorizeError(error),
        message: error.message,
        stack: error.stack,
        userId: options?.userId,
        userEmail: options?.userEmail,
        platform: Platform.OS,
        osVersion: Platform.Version.toString(),
        appVersion: '2.0.0', // Should come from app config
        isConnected: netState.isConnected ?? false,
        connectionType: netState.type,
        screen: options?.screen,
        action: options?.action,
        breadcrumbs: [...this.breadcrumbs],
        extra: options?.extra,
      };

      // Log to console in development
      if (__DEV__) {
        this.logToConsole(errorContext);
      }

      // Send to Sentry
      Sentry.captureException(error, {
        level: this.mapSeverityToSentryLevel(errorContext.severity),
        tags: {
          category: errorContext.category,
          platform: errorContext.platform,
          screen: errorContext.screen || 'unknown',
        },
        contexts: {
          device: {
            platform: errorContext.platform,
            os_version: errorContext.osVersion,
            app_version: errorContext.appVersion,
          },
          network: {
            is_connected: errorContext.isConnected,
            connection_type: errorContext.connectionType,
          },
        },
        extra: {
          action: errorContext.action,
          ...errorContext.extra,
        },
        user: errorContext.userId
          ? {
              id: errorContext.userId,
              email: errorContext.userEmail,
            }
          : undefined,
      });

      // Queue error if offline
      if (!netState.isConnected) {
        await this.queueError(errorContext);
      }

      // Track in analytics
      this.trackError(errorContext);
    } catch (monitoringError) {
      // Fallback if monitoring itself fails
      console.error('Error in monitoring service:', monitoringError);
      console.error('Original error:', error);
    }
  }

  /**
   * Capture message (non-error logging)
   */
  captureMessage(
    message: string,
    options?: {
      severity?: ErrorSeverity;
      category?: ErrorCategory;
      extra?: Record<string, any>;
    }
  ): void {
    const severity = options?.severity || ErrorSeverity.INFO;

    // Log to console
    if (__DEV__) {
      console.log(`[${severity.toUpperCase()}] ${message}`, options?.extra);
    }

    // Send to Sentry
    Sentry.captureMessage(message, {
      level: this.mapSeverityToSentryLevel(severity),
      tags: {
        category: options?.category || ErrorCategory.UNKNOWN,
      },
      extra: options?.extra,
    });
  }

  /**
   * Set user context
   */
  setUser(userId: string, email?: string, username?: string): void {
    Sentry.setUser({
      id: userId,
      email,
      username,
    });
  }

  /**
   * Clear user context
   */
  clearUser(): void {
    Sentry.setUser(null);
  }

  /**
   * Set current screen context
   */
  setScreen(screenName: string): void {
    Sentry.setTag('screen', screenName);
    this.addBreadcrumb({
      category: 'navigation',
      message: `Navigated to ${screenName}`,
      level: 'info',
    });
  }

  /**
   * Get recovery suggestion based on error
   */
  getRecoverySuggestion(error: Error, category: ErrorCategory): RecoverySuggestion | null {
    const suggestions: Record<ErrorCategory, RecoverySuggestion> = {
      [ErrorCategory.NETWORK]: {
        title: 'Connection Issue',
        message: 'Please check your internet connection and try again.',
        action: {
          label: 'Retry',
          callback: () => {
            // App should implement retry logic
          },
        },
      },
      [ErrorCategory.API]: {
        title: 'Server Error',
        message: 'Our servers are experiencing issues. Please try again in a moment.',
        action: {
          label: 'Retry',
          callback: () => {},
        },
      },
      [ErrorCategory.AUTH]: {
        title: 'Authentication Required',
        message: 'Your session has expired. Please log in again.',
        action: {
          label: 'Log In',
          callback: () => {},
        },
      },
      [ErrorCategory.PAYMENT]: {
        title: 'Payment Issue',
        message: 'There was a problem processing your payment. Please check your payment method.',
      },
      [ErrorCategory.OCR]: {
        title: 'Processing Error',
        message: 'We couldn\'t process the image. Please try a different image with clear text.',
      },
      [ErrorCategory.STORAGE]: {
        title: 'Storage Error',
        message: 'Unable to save data. Please check your device storage.',
      },
      [ErrorCategory.PERMISSION]: {
        title: 'Permission Required',
        message: 'This feature requires additional permissions. Please check your settings.',
        action: {
          label: 'Open Settings',
          callback: () => {},
        },
      },
      [ErrorCategory.UI]: {
        title: 'Display Issue',
        message: 'Something went wrong displaying this content. Please try refreshing.',
        action: {
          label: 'Refresh',
          callback: () => {},
        },
      },
      [ErrorCategory.UNKNOWN]: {
        title: 'Unexpected Error',
        message: 'An unexpected error occurred. We\'ve been notified and will fix it soon.',
      },
    };

    return suggestions[category] || null;
  }

  /**
   * Categorize error automatically
   */
  private categorizeError(error: Error): ErrorCategory {
    const message = error.message.toLowerCase();
    const stack = error.stack?.toLowerCase() || '';

    if (message.includes('network') || message.includes('fetch') || message.includes('timeout')) {
      return ErrorCategory.NETWORK;
    }
    if (message.includes('auth') || message.includes('unauthorized') || message.includes('token')) {
      return ErrorCategory.AUTH;
    }
    if (message.includes('payment') || message.includes('stripe') || message.includes('subscription')) {
      return ErrorCategory.PAYMENT;
    }
    if (message.includes('ocr') || message.includes('translation') || message.includes('tesseract')) {
      return ErrorCategory.OCR;
    }
    if (message.includes('storage') || message.includes('asyncstorage')) {
      return ErrorCategory.STORAGE;
    }
    if (message.includes('permission') || message.includes('denied')) {
      return ErrorCategory.PERMISSION;
    }
    if (stack.includes('render') || stack.includes('component')) {
      return ErrorCategory.UI;
    }
    if (message.includes('api') || message.includes('status code')) {
      return ErrorCategory.API;
    }

    return ErrorCategory.UNKNOWN;
  }

  /**
   * Generate unique error ID
   */
  private generateErrorId(): string {
    return `err_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
  }

  /**
   * Map severity to Sentry level
   */
  private mapSeverityToSentryLevel(severity: ErrorSeverity): Sentry.SeverityLevel {
    const mapping: Record<ErrorSeverity, Sentry.SeverityLevel> = {
      [ErrorSeverity.DEBUG]: 'debug',
      [ErrorSeverity.INFO]: 'info',
      [ErrorSeverity.WARNING]: 'warning',
      [ErrorSeverity.ERROR]: 'error',
      [ErrorSeverity.FATAL]: 'fatal',
    };
    return mapping[severity];
  }

  /**
   * Log to console with formatting
   */
  private logToConsole(context: ErrorContext): void {
    const emoji = {
      [ErrorSeverity.DEBUG]: '🐛',
      [ErrorSeverity.INFO]: 'ℹ️',
      [ErrorSeverity.WARNING]: '⚠️',
      [ErrorSeverity.ERROR]: '❌',
      [ErrorSeverity.FATAL]: '💀',
    };

    console.group(`${emoji[context.severity]} ${context.category.toUpperCase()} Error`);
    console.error('Message:', context.message);
    console.error('Severity:', context.severity);
    console.error('Screen:', context.screen || 'unknown');
    console.error('Action:', context.action || 'unknown');
    console.error('Stack:', context.stack);
    if (context.extra) {
      console.error('Extra:', context.extra);
    }
    if (context.breadcrumbs.length > 0) {
      console.error('Recent Activity:', context.breadcrumbs.slice(-5));
    }
    console.groupEnd();
  }

  /**
   * Queue error for later upload (offline support)
   */
  private async queueError(context: ErrorContext): Promise<void> {
    try {
      this.errorQueue.push(context);
      await AsyncStorage.setItem(
        '@error_monitoring/queue',
        JSON.stringify(this.errorQueue)
      );
    } catch (error) {
      console.error('Failed to queue error:', error);
    }
  }

  /**
   * Load queued errors
   */
  private async loadQueuedErrors(): Promise<void> {
    try {
      const stored = await AsyncStorage.getItem('@error_monitoring/queue');
      if (stored) {
        this.errorQueue = JSON.parse(stored);
      }
    } catch (error) {
      console.error('Failed to load error queue:', error);
    }
  }

  /**
   * Upload queued errors when online
   */
  async uploadQueuedErrors(): Promise<void> {
    if (this.errorQueue.length === 0) return;

    const netState = await NetInfo.fetch();
    if (!netState.isConnected) return;

    const errors = [...this.errorQueue];
    this.errorQueue = [];

    for (const errorContext of errors) {
      try {
        // Re-send to Sentry
        Sentry.captureMessage(`Queued Error: ${errorContext.message}`, {
          level: this.mapSeverityToSentryLevel(errorContext.severity),
          extra: errorContext,
        });
      } catch (error) {
        console.error('Failed to upload queued error:', error);
        this.errorQueue.push(errorContext); // Re-queue
      }
    }

    await AsyncStorage.setItem(
      '@error_monitoring/queue',
      JSON.stringify(this.errorQueue)
    );
  }

  /**
   * Track error in analytics
   */
  private trackError(context: ErrorContext): void {
    // Simple analytics tracking
    // In production, send to your analytics service
    if (__DEV__) {
      console.log('📊 Error tracked:', {
        category: context.category,
        severity: context.severity,
        screen: context.screen,
      });
    }
  }

  /**
   * Clear old breadcrumbs
   */
  clearBreadcrumbs(): void {
    this.breadcrumbs = [];
    Sentry.configureScope((scope) => {
      scope.clearBreadcrumbs();
    });
  }

  /**
   * Get error statistics
   */
  async getErrorStats(): Promise<{
    queuedErrors: number;
    recentErrors: number;
  }> {
    await this.loadQueuedErrors();
    
    return {
      queuedErrors: this.errorQueue.length,
      recentErrors: this.breadcrumbs.filter(
        (b) => b.category === 'error' && Date.now() - b.timestamp < 3600000
      ).length,
    };
  }
}

// Singleton instance
export const errorMonitoring = new ErrorMonitoringService();

/**
 * Hook for using error monitoring in components
 */
export const useErrorMonitoring = () => {
  return {
    captureException: errorMonitoring.captureException.bind(errorMonitoring),
    captureMessage: errorMonitoring.captureMessage.bind(errorMonitoring),
    addBreadcrumb: errorMonitoring.addBreadcrumb.bind(errorMonitoring),
    setUser: errorMonitoring.setUser.bind(errorMonitoring),
    clearUser: errorMonitoring.clearUser.bind(errorMonitoring),
    setScreen: errorMonitoring.setScreen.bind(errorMonitoring),
    getRecoverySuggestion: errorMonitoring.getRecoverySuggestion.bind(errorMonitoring),
  };
};

