/**
 * Centralized logging utility
 * Replaces direct console.log/error/warn calls with context-aware logging
 */

import { errorMonitoring, ErrorSeverity, ErrorCategory } from '@/services/errorMonitoring';

class Logger {
  /**
   * Debug log (development only)
   */
  debug(message: string, data?: any): void {
    if (__DEV__) {
      console.log(`🐛 [DEBUG] ${message}`, data || '');
    }
  }

  /**
   * Info log
   */
  info(message: string, data?: any): void {
    if (__DEV__) {
      console.log(`ℹ️ [INFO] ${message}`, data || '');
    }
    
    errorMonitoring.captureMessage(message, {
      severity: ErrorSeverity.INFO,
      extra: data,
    });
  }

  /**
   * Warning log
   */
  warn(message: string, data?: any, category?: ErrorCategory): void {
    if (__DEV__) {
      console.warn(`⚠️ [WARN] ${message}`, data || '');
    }
    
    errorMonitoring.captureMessage(message, {
      severity: ErrorSeverity.WARNING,
      category: category || ErrorCategory.UNKNOWN,
      extra: data,
    });
  }

  /**
   * Error log
   */
  error(message: string, error?: Error | any, category?: ErrorCategory): void {
    if (__DEV__) {
      console.error(`❌ [ERROR] ${message}`, error || '');
    }
    
    if (error instanceof Error) {
      errorMonitoring.captureException(error, {
        severity: ErrorSeverity.ERROR,
        category: category || ErrorCategory.UNKNOWN,
        extra: { message },
      });
    } else {
      errorMonitoring.captureMessage(message, {
        severity: ErrorSeverity.ERROR,
        category: category || ErrorCategory.UNKNOWN,
        extra: error,
      });
    }
  }

  /**
   * Fatal error log (critical errors that crash the app)
   */
  fatal(message: string, error: Error, category?: ErrorCategory): void {
    console.error(`💀 [FATAL] ${message}`, error);
    
    errorMonitoring.captureException(error, {
      severity: ErrorSeverity.FATAL,
      category: category || ErrorCategory.UNKNOWN,
      extra: { message },
    });
  }

  /**
   * Log API request
   */
  apiRequest(method: string, url: string, data?: any): void {
    if (__DEV__) {
      console.log(`🌐 [API] ${method} ${url}`, data || '');
    }
    
    errorMonitoring.addBreadcrumb({
      category: 'api',
      message: `${method} ${url}`,
      level: 'info',
      data,
    });
  }

  /**
   * Log API response
   */
  apiResponse(method: string, url: string, status: number, duration?: number): void {
    if (__DEV__) {
      const emoji = status < 400 ? '✅' : '❌';
      console.log(`${emoji} [API] ${method} ${url} - ${status}`, duration ? `(${duration}ms)` : '');
    }
    
    errorMonitoring.addBreadcrumb({
      category: 'api',
      message: `${method} ${url} - ${status}`,
      level: status < 400 ? 'info' : 'error',
      data: { status, duration },
    });
  }

  /**
   * Log API error
   */
  apiError(method: string, url: string, error: Error): void {
    console.error(`❌ [API ERROR] ${method} ${url}`, error);
    
    errorMonitoring.captureException(error, {
      severity: ErrorSeverity.ERROR,
      category: ErrorCategory.API,
      extra: { method, url },
    });
  }

  /**
   * Log navigation
   */
  navigation(from: string, to: string): void {
    if (__DEV__) {
      console.log(`🧭 [NAV] ${from} → ${to}`);
    }
    
    errorMonitoring.addBreadcrumb({
      category: 'navigation',
      message: `${from} → ${to}`,
      level: 'info',
    });
    
    errorMonitoring.setScreen(to);
  }

  /**
   * Log user action
   */
  action(action: string, data?: any): void {
    if (__DEV__) {
      console.log(`👆 [ACTION] ${action}`, data || '');
    }
    
    errorMonitoring.addBreadcrumb({
      category: 'user',
      message: action,
      level: 'info',
      data,
    });
  }

  /**
   * Log performance metric
   */
  performance(metric: string, value: number, unit: string = 'ms'): void {
    if (__DEV__) {
      console.log(`⚡ [PERF] ${metric}: ${value}${unit}`);
    }
    
    errorMonitoring.addBreadcrumb({
      category: 'performance',
      message: `${metric}: ${value}${unit}`,
      level: 'info',
      data: { metric, value, unit },
    });
  }
}

// Singleton instance
export const logger = new Logger();

/**
 * Performance timer utility
 */
export class PerformanceTimer {
  private startTime: number;
  private name: string;

  constructor(name: string) {
    this.name = name;
    this.startTime = Date.now();
  }

  end(): number {
    const duration = Date.now() - this.startTime;
    logger.performance(this.name, duration);
    return duration;
  }
}

/**
 * Start performance timer
 */
export const startTimer = (name: string): PerformanceTimer => {
  return new PerformanceTimer(name);
};

