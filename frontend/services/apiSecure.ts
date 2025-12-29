/**
 * Secure API service with enhanced security features
 * Replaces the original api.ts with security improvements
 */

import axios, { AxiosError, AxiosInstance, AxiosRequestConfig } from 'axios';
import * as FileSystem from 'expo-file-system';
import * as ImageManipulator from 'expo-image-manipulator';
import {
  ProcessImageResponse,
  LanguagesResponse,
  HealthResponse,
  ErrorResponse,
} from '@/types/api';
import {
  API_BASE_URL,
  API_TIMEOUT_MS,
  IMAGE_MAX_WIDTH,
  IMAGE_MAX_HEIGHT,
  IMAGE_COMPRESSION_QUALITY,
} from '@/constants/config';
import { getAccessToken } from './auth';
import {
  sanitizeErrorMessage,
  validateImageFile,
  rateLimiter,
  secureLog,
} from '@/utils/security';

class SecureApiService {
  private client: AxiosInstance;

  constructor() {
    this.client = axios.create({
      baseURL: API_BASE_URL,
      timeout: API_TIMEOUT_MS,
      headers: {
        'Accept': 'application/json',
        'X-Client-Version': '2.0.0', // For API versioning
        'X-Platform': 'mobile',
      },
    });

    // Request interceptor to add auth token and rate limiting
    this.client.interceptors.request.use(
      async (config) => {
        // Add auth token
        const token = await getAccessToken();
        if (token) {
          config.headers.Authorization = `Bearer ${token}`;
        }

        // Rate limiting check (client-side protection)
        const endpoint = config.url || '';
        if (endpoint.includes('/ocr/process')) {
          if (!rateLimiter.isAllowed('ocr-process', 10, 60000)) { // 10 requests per minute
            throw new Error('Too many requests. Please wait before trying again.');
          }
        }

        return config;
      },
      (error) => Promise.reject(error)
    );

    // Response interceptor for error handling with sanitized messages
    this.client.interceptors.response.use(
      (response) => response,
      (error: AxiosError<ErrorResponse>) => {
        // Log sanitized error
        secureLog('error', 'API request failed', {
          status: error.response?.status,
          endpoint: error.config?.url,
        });

        // Return sanitized error messages to users
        if (error.response?.status === 401) {
          throw new Error('Session expired. Please sign in again.');
        }

        if (error.response?.status === 402) {
          const detail = error.response.data?.detail;
          if (typeof detail === 'object' && detail !== null) {
            throw new QuotaExceededError(detail);
          }
          throw new Error('Quota exceeded. Please upgrade your plan.');
        }

        if (error.response?.status === 429) {
          throw new Error('Too many requests. Please try again later.');
        }

        // Use sanitized error messages
        const sanitized = sanitizeErrorMessage(error);
        throw new Error(sanitized);
      }
    );
  }

  /**
   * Update the API base URL (useful for configuration)
   */
  setBaseUrl(url: string): void {
    // Validate URL format
    try {
      new URL(url);
      this.client.defaults.baseURL = url;
    } catch {
      secureLog('error', 'Invalid API URL provided');
    }
  }

  /**
   * Generic GET request
   */
  async get<T>(url: string, config?: AxiosRequestConfig): Promise<T> {
    const response = await this.client.get<T>(url, config);
    return response.data;
  }

  /**
   * Generic POST request
   */
  async post<T>(url: string, data?: unknown, config?: AxiosRequestConfig): Promise<T> {
    const response = await this.client.post<T>(url, data, config);
    return response.data;
  }

  /**
   * Generic PATCH request
   */
  async patch<T>(url: string, data?: unknown, config?: AxiosRequestConfig): Promise<T> {
    const response = await this.client.patch<T>(url, data, config);
    return response.data;
  }

  /**
   * Generic DELETE request
   */
  async delete<T>(url: string, config?: AxiosRequestConfig): Promise<T> {
    const response = await this.client.delete<T>(url, config);
    return response.data;
  }

  /**
   * Check API health status
   */
  async checkHealth(): Promise<HealthResponse> {
    return this.get<HealthResponse>('/api/health');
  }

  /**
   * Get list of supported languages
   */
  async getLanguages(): Promise<LanguagesResponse> {
    return this.get<LanguagesResponse>('/api/languages');
  }

  /**
   * Compress and resize image before upload
   */
  private async compressImage(imageUri: string): Promise<string> {
    const manipResult = await ImageManipulator.manipulateAsync(
      imageUri,
      [
        {
          resize: {
            width: IMAGE_MAX_WIDTH,
            height: IMAGE_MAX_HEIGHT,
          },
        },
      ],
      {
        compress: IMAGE_COMPRESSION_QUALITY,
        format: ImageManipulator.SaveFormat.JPEG,
      }
    );
    return manipResult.uri;
  }

  /**
   * Process an image through OCR and translation
   * SECURITY: Added file validation and rate limiting
   */
  async processImage(
    imageUri: string,
    targetLanguage: string,
    shouldCompressImage: boolean = true
  ): Promise<ProcessImageResponse> {
    // Validate file type by magic numbers
    const isValidImage = await validateImageFile(imageUri);
    if (!isValidImage) {
      throw new Error('Invalid image file. Only JPEG, PNG, and WebP are supported.');
    }

    // Optionally compress the image
    const processedUri = shouldCompressImage 
      ? await this.compressImage(imageUri)
      : imageUri;

    // Read the file and create form data
    const fileInfo = await FileSystem.getInfoAsync(processedUri);
    
    if (!fileInfo.exists) {
      throw new Error('Image file not found');
    }

    // Validate file size (max 10MB)
    if ('size' in fileInfo && fileInfo.size && fileInfo.size > 10 * 1024 * 1024) {
      throw new Error('Image file too large. Maximum size is 10MB.');
    }

    // Determine file name and type
    const fileName = processedUri.split('/').pop() || 'image.jpg';
    const fileType = fileName.endsWith('.png') ? 'image/png' : 'image/jpeg';

    // Create form data
    const formData = new FormData();
    formData.append('file', {
      uri: processedUri,
      name: fileName,
      type: fileType,
    } as unknown as Blob);
    formData.append('target_language', targetLanguage);

    const response = await this.client.post<ProcessImageResponse>(
      '/api/ocr/process',
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      }
    );

    return response.data;
  }

  /**
   * Get remaining rate limit for OCR
   */
  getRemainingOCRRequests(): number {
    return rateLimiter.getRemaining('ocr-process', 10, 60000);
  }
}

/**
 * Custom error for quota exceeded scenarios
 */
export class QuotaExceededError extends Error {
  public readonly details: Record<string, unknown>;
  
  constructor(details: Record<string, unknown>) {
    super('Quota exceeded');
    this.name = 'QuotaExceededError';
    this.details = details;
  }
}

// Singleton instance
export const secureApiService = new SecureApiService();

