/**
 * API service for communicating with the OCR Translation backend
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

class ApiService {
  private client: AxiosInstance;

  constructor() {
    this.client = axios.create({
      baseURL: API_BASE_URL,
      timeout: API_TIMEOUT_MS,
      headers: {
        'Accept': 'application/json',
      },
    });

    // Request interceptor to add auth token
    this.client.interceptors.request.use(
      async (config) => {
        const token = await getAccessToken();
        if (token) {
          config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
      },
      (error) => Promise.reject(error)
    );

    // Response interceptor for error handling
    this.client.interceptors.response.use(
      (response) => response,
      (error: AxiosError<ErrorResponse>) => {
        if (error.response?.status === 401) {
          // Token expired or invalid - will be handled by auth store
          throw new Error('Session expired. Please sign in again.');
        }
        if (error.response?.status === 402) {
          // Quota exceeded
          const detail = error.response.data?.detail;
          if (typeof detail === 'object' && detail !== null) {
            throw new QuotaExceededError(detail);
          }
          throw new Error('Quota exceeded. Please upgrade your plan.');
        }
        if (error.response?.data?.error) {
          throw new Error(error.response.data.error);
        }
        if (error.response?.data?.detail) {
          const detail = error.response.data.detail;
          throw new Error(typeof detail === 'string' ? detail : JSON.stringify(detail));
        }
        if (error.message === 'Network Error') {
          throw new Error('Unable to connect to server. Please check your connection.');
        }
        throw error;
      }
    );
  }

  /**
   * Update the API base URL (useful for configuration)
   */
  setBaseUrl(url: string): void {
    this.client.defaults.baseURL = url;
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
   */
  async processImage(
    imageUri: string,
    targetLanguage: string,
    shouldCompressImage: boolean = true
  ): Promise<ProcessImageResponse> {
    // Optionally compress the image
    const processedUri = shouldCompressImage 
      ? await this.compressImage(imageUri)
      : imageUri;

    // Read the file and create form data
    const fileInfo = await FileSystem.getInfoAsync(processedUri);
    
    if (!fileInfo.exists) {
      throw new Error('Image file not found');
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
export const apiService = new ApiService();
