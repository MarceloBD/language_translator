/**
 * Security utilities for the frontend application
 * Implements various security best practices
 */

import * as Crypto from 'expo-crypto';
import DOMPurify from 'isomorphic-dompurify';

/**
 * Sanitize user input to prevent XSS attacks
 */
export const sanitizeInput = (input: string): string => {
  if (!input) return '';
  
  // Remove any HTML tags
  return DOMPurify.sanitize(input, { ALLOWED_TAGS: [] });
};

/**
 * Sanitize HTML content but allow safe tags
 */
export const sanitizeHTML = (html: string): string => {
  if (!html) return '';
  
  return DOMPurify.sanitize(html, {
    ALLOWED_TAGS: ['b', 'i', 'em', 'strong', 'p', 'br'],
    ALLOWED_ATTR: [],
  });
};

/**
 * Generate a cryptographically secure random ID
 */
export const generateSecureId = async (): Promise<string> => {
  const randomBytes = await Crypto.getRandomBytesAsync(16);
  return Array.from(randomBytes, byte => byte.toString(16).padStart(2, '0')).join('');
};

/**
 * Generate a secure client ID for WebSocket
 */
export const generateClientId = async (): Promise<string> => {
  const timestamp = Date.now();
  const random = await generateSecureId();
  return `client_${timestamp}_${random}`;
};

/**
 * Validate file type by magic numbers (file signatures)
 */
export const validateImageFile = async (uri: string): Promise<boolean> => {
  try {
    // Read first few bytes to check magic numbers
    const response = await fetch(uri);
    const blob = await response.blob();
    const arrayBuffer = await blob.arrayBuffer();
    const bytes = new Uint8Array(arrayBuffer);
    
    // Check magic numbers for common image types
    // JPEG: FF D8 FF
    if (bytes[0] === 0xFF && bytes[1] === 0xD8 && bytes[2] === 0xFF) {
      return true;
    }
    
    // PNG: 89 50 4E 47
    if (bytes[0] === 0x89 && bytes[1] === 0x50 && bytes[2] === 0x4E && bytes[3] === 0x47) {
      return true;
    }
    
    // WebP: 52 49 46 46 ... 57 45 42 50
    if (bytes[0] === 0x52 && bytes[1] === 0x49 && bytes[2] === 0x46 && bytes[3] === 0x46 &&
        bytes[8] === 0x57 && bytes[9] === 0x45 && bytes[10] === 0x42 && bytes[11] === 0x50) {
      return true;
    }
    
    return false;
  } catch (error) {
    console.error('File validation failed:', error);
    return false;
  }
};

/**
 * Validate and sanitize URL parameters from deep links
 */
export const sanitizeDeepLinkParams = (params: Record<string, any>): Record<string, string> => {
  const sanitized: Record<string, string> = {};
  
  for (const [key, value] of Object.entries(params)) {
    if (typeof value === 'string') {
      // Remove any potentially malicious characters
      sanitized[key] = value.replace(/[<>\"']/g, '');
    }
  }
  
  return sanitized;
};

/**
 * Validate WebSocket message schema
 */
export const validateWebSocketMessage = (data: any): boolean => {
  // Must be an object
  if (!data || typeof data !== 'object') {
    return false;
  }
  
  // Must have a valid type
  const validTypes = ['progress', 'complete', 'error', 'connected'];
  if (!validTypes.includes(data.type)) {
    return false;
  }
  
  // Validate based on type
  if (data.type === 'progress') {
    if (typeof data.progress !== 'number' || data.progress < 0 || data.progress > 100) {
      return false;
    }
  }
  
  return true;
};

/**
 * Remove PII from analytics events
 */
export const sanitizeAnalyticsData = (data: Record<string, any>): Record<string, any> => {
  const sanitized = { ...data };
  
  // Remove potential PII fields
  const piiFields = ['email', 'phone', 'address', 'name', 'user_id', 'ip'];
  
  for (const field of piiFields) {
    if (field in sanitized) {
      delete sanitized[field];
    }
  }
  
  // Truncate long strings that might contain sensitive data
  for (const [key, value] of Object.entries(sanitized)) {
    if (typeof value === 'string' && value.length > 100) {
      sanitized[key] = value.substring(0, 100) + '...';
    }
  }
  
  return sanitized;
};

/**
 * Create generic error message for user display
 */
export const sanitizeErrorMessage = (error: Error | string): string => {
  const message = typeof error === 'string' ? error : error.message;
  
  // Don't expose sensitive system information
  const sensitivePatterns = [
    /token/i,
    /key/i,
    /secret/i,
    /password/i,
    /api[_-]?key/i,
    /authorization/i,
    /bearer/i,
  ];
  
  for (const pattern of sensitivePatterns) {
    if (pattern.test(message)) {
      return 'An error occurred. Please try again.';
    }
  }
  
  // Return safe, generic messages
  if (message.includes('Network Error')) {
    return 'Network error. Please check your connection.';
  }
  
  if (message.includes('timeout')) {
    return 'Request timed out. Please try again.';
  }
  
  if (message.includes('401') || message.includes('unauthorized')) {
    return 'Session expired. Please sign in again.';
  }
  
  if (message.includes('403') || message.includes('forbidden')) {
    return 'Access denied.';
  }
  
  if (message.includes('404')) {
    return 'Resource not found.';
  }
  
  if (message.includes('500') || message.includes('502') || message.includes('503')) {
    return 'Server error. Please try again later.';
  }
  
  // Return generic message for unknown errors
  return 'An error occurred. Please try again.';
};

/**
 * Rate limiter for API requests
 */
export class RateLimiter {
  private requests: Map<string, number[]> = new Map();
  
  /**
   * Check if request is allowed
   * @param key - Identifier for the resource (e.g., 'ocr-process', 'api-call')
   * @param maxRequests - Maximum requests allowed
   * @param windowMs - Time window in milliseconds
   */
  isAllowed(key: string, maxRequests: number, windowMs: number): boolean {
    const now = Date.now();
    const timestamps = this.requests.get(key) || [];
    
    // Remove old timestamps outside the window
    const validTimestamps = timestamps.filter(ts => now - ts < windowMs);
    
    // Check if limit exceeded
    if (validTimestamps.length >= maxRequests) {
      return false;
    }
    
    // Add current timestamp
    validTimestamps.push(now);
    this.requests.set(key, validTimestamps);
    
    return true;
  }
  
  /**
   * Get remaining requests
   */
  getRemaining(key: string, maxRequests: number, windowMs: number): number {
    const now = Date.now();
    const timestamps = this.requests.get(key) || [];
    const validTimestamps = timestamps.filter(ts => now - ts < windowMs);
    
    return Math.max(0, maxRequests - validTimestamps.length);
  }
  
  /**
   * Reset rate limit for a key
   */
  reset(key: string): void {
    this.requests.delete(key);
  }
}

// Singleton rate limiter instance
export const rateLimiter = new RateLimiter();

/**
 * Validate session expiry and return minutes remaining
 */
export const getSessionExpiryMinutes = (expiresAt: number): number => {
  const now = Date.now() / 1000; // Convert to seconds
  const remaining = expiresAt - now;
  return Math.floor(remaining / 60);
};

/**
 * Check if session is about to expire (< 5 minutes)
 */
export const isSessionExpiringSoon = (expiresAt: number): boolean => {
  const minutes = getSessionExpiryMinutes(expiresAt);
  return minutes > 0 && minutes <= 5;
};

/**
 * Mask sensitive data for logging
 */
export const maskSensitiveData = (data: string, visibleChars: number = 4): string => {
  if (!data || data.length <= visibleChars) {
    return '***';
  }
  
  const visible = data.substring(0, visibleChars);
  const masked = '*'.repeat(Math.min(data.length - visibleChars, 10));
  
  return `${visible}${masked}`;
};

/**
 * Production-safe logger that removes sensitive data
 */
export const secureLog = (level: 'log' | 'error' | 'warn', message: string, data?: any) => {
  if (__DEV__) {
    // In development, log everything
    console[level](message, data);
  } else {
    // In production, only log sanitized errors
    if (level === 'error') {
      console.error(message, data ? sanitizeAnalyticsData(data) : undefined);
    }
  }
};

