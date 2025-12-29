/**
 * CRITICAL FLOW TEST: OCR & Translation
 * Tests the main feature - image upload, OCR, and translation
 */

import { renderHook, act, waitFor } from '@testing-library/react-native';
import { useTranslationStore } from '@/store';
import { apiService } from '@/services/api';

// Mock API service
jest.mock('@/services/api');

describe('OCR & Translation Flow - CRITICAL (MAIN FEATURE)', () => {
  beforeEach(() => {
    // Reset store
    useTranslationStore.setState({
      isProcessing: false,
      processingError: null,
      currentImageUri: null,
      currentResult: null,
      wordMappingLookup: new Map(),
    });
    jest.clearAllMocks();
  });

  describe('Language Selection', () => {
    it('should load available languages on initialization', async () => {
      const mockLanguages = [
        { code: 'en', name: 'English', native_name: 'English' },
        { code: 'es', name: 'Spanish', native_name: 'Español' },
        { code: 'pt', name: 'Portuguese', native_name: 'Português' },
      ];

      (apiService.getLanguages as jest.Mock).mockResolvedValue({
        languages: mockLanguages,
      });

      const { result } = renderHook(() => useTranslationStore());

      await act(async () => {
        await result.current.loadLanguages();
      });

      await waitFor(() => {
        expect(result.current.availableLanguages).toEqual(mockLanguages);
        expect(result.current.languagesLoaded).toBe(true);
      });
    });

    it('should change target language', async () => {
      const { result } = renderHook(() => useTranslationStore());

      await act(async () => {
        await result.current.setTargetLanguage('es');
      });

      expect(result.current.targetLanguage).toBe('es');
    });

    it('should handle language loading failure with fallback', async () => {
      (apiService.getLanguages as jest.Mock).mockRejectedValue(
        new Error('Network error')
      );

      const { result } = renderHook(() => useTranslationStore());

      await act(async () => {
        await result.current.loadLanguages();
      });

      await waitFor(() => {
        // Should load fallback languages
        expect(result.current.availableLanguages.length).toBeGreaterThan(0);
        expect(result.current.languagesLoaded).toBe(true);
      });
    });
  });

  describe('Image Processing - Happy Path', () => {
    it('should successfully process image and return translation', async () => {
      const mockResponse = {
        original_text: 'Hello World',
        translated_text: 'Hola Mundo',
        detected_language: 'en',
        target_language: 'es',
        confidence_score: 0.95,
        word_mappings: [
          { original: 'Hello', translated: 'Hola', position: 0 },
          { original: 'World', translated: 'Mundo', position: 1 },
        ],
        pages_used: 1,
        remaining_quota: 99,
      };

      (apiService.processImage as jest.Mock).mockResolvedValue(mockResponse);

      const { result } = renderHook(() => useTranslationStore());

      // Set target language
      await act(async () => {
        await result.current.setTargetLanguage('es');
      });

      // Process image
      const imageUri = 'file://test-image.jpg';
      await act(async () => {
        await result.current.processImage(imageUri);
      });

      // Verify processing completed successfully
      await waitFor(() => {
        expect(result.current.isProcessing).toBe(false);
        expect(result.current.processingError).toBeNull();
        expect(result.current.currentResult).toEqual(mockResponse);
        expect(result.current.currentImageUri).toBe(imageUri);
      });

      // Verify word mappings are available
      expect(result.current.getWordTranslation('Hello')).toBe('Hola');
      expect(result.current.getWordTranslation('World')).toBe('Mundo');
    });

    it('should handle case-insensitive word lookups', async () => {
      const mockResponse = {
        original_text: 'Hello',
        translated_text: 'Hola',
        word_mappings: [
          { original: 'Hello', translated: 'Hola', position: 0 },
        ],
        pages_used: 1,
      };

      (apiService.processImage as jest.Mock).mockResolvedValue(mockResponse);

      const { result } = renderHook(() => useTranslationStore());

      await act(async () => {
        await result.current.processImage('file://test.jpg');
      });

      await waitFor(() => {
        expect(result.current.getWordTranslation('hello')).toBe('Hola');
        expect(result.current.getWordTranslation('HELLO')).toBeDefined();
      });
    });
  });

  describe('Image Processing - Error Handling', () => {
    it('should handle API errors gracefully', async () => {
      (apiService.processImage as jest.Mock).mockRejectedValue(
        new Error('Failed to process image')
      );

      const { result } = renderHook(() => useTranslationStore());

      await act(async () => {
        await result.current.processImage('file://test.jpg');
      });

      await waitFor(() => {
        expect(result.current.isProcessing).toBe(false);
        expect(result.current.processingError).toBe('Failed to process image');
        expect(result.current.currentResult).toBeNull();
      });
    });

    it('should handle quota exceeded error', async () => {
      (apiService.processImage as jest.Mock).mockRejectedValue({
        response: {
          status: 402,
          data: { error: 'Quota exceeded' },
        },
      });

      const { result } = renderHook(() => useTranslationStore());

      await act(async () => {
        await result.current.processImage('file://test.jpg');
      });

      await waitFor(() => {
        expect(result.current.processingError).toBeTruthy();
        expect(result.current.isProcessing).toBe(false);
      });
    });

    it('should handle network errors', async () => {
      (apiService.processImage as jest.Mock).mockRejectedValue(
        new Error('Network request failed')
      );

      const { result } = renderHook(() => useTranslationStore());

      await act(async () => {
        await result.current.processImage('file://test.jpg');
      });

      await waitFor(() => {
        expect(result.current.processingError).toBe('Network request failed');
      });
    });

    it('should handle invalid image format', async () => {
      (apiService.processImage as jest.Mock).mockRejectedValue(
        new Error('Invalid image format')
      );

      const { result } = renderHook(() => useTranslationStore());

      await act(async () => {
        await result.current.processImage('file://invalid.txt');
      });

      await waitFor(() => {
        expect(result.current.processingError).toBe('Invalid image format');
      });
    });
  });

  describe('Processing State Management', () => {
    it('should show loading state during processing', async () => {
      (apiService.processImage as jest.Mock).mockImplementation(
        () =>
          new Promise((resolve) =>
            setTimeout(
              () =>
                resolve({
                  original_text: 'Test',
                  translated_text: 'Prueba',
                  word_mappings: [],
                }),
              100
            )
          )
      );

      const { result } = renderHook(() => useTranslationStore());

      // Start processing
      act(() => {
        result.current.processImage('file://test.jpg');
      });

      // Should be processing
      expect(result.current.isProcessing).toBe(true);
      expect(result.current.processingError).toBeNull();

      // Wait for completion
      await waitFor(
        () => {
          expect(result.current.isProcessing).toBe(false);
        },
        { timeout: 200 }
      );
    });

    it('should clear previous results when starting new processing', async () => {
      // Set up existing result
      useTranslationStore.setState({
        currentResult: {
          original_text: 'Old text',
          translated_text: 'Texto antiguo',
          word_mappings: [],
        },
      });

      (apiService.processImage as jest.Mock).mockResolvedValue({
        original_text: 'New text',
        translated_text: 'Texto nuevo',
        word_mappings: [],
      });

      const { result } = renderHook(() => useTranslationStore());

      await act(async () => {
        await result.current.processImage('file://new.jpg');
      });

      await waitFor(() => {
        expect(result.current.currentResult?.original_text).toBe('New text');
      });
    });

    it('should allow clearing results', () => {
      useTranslationStore.setState({
        currentResult: {
          original_text: 'Test',
          translated_text: 'Prueba',
          word_mappings: [],
        },
        currentImageUri: 'file://test.jpg',
      });

      const { result } = renderHook(() => useTranslationStore());

      act(() => {
        result.current.clearResult();
      });

      expect(result.current.currentResult).toBeNull();
      expect(result.current.currentImageUri).toBeNull();
      expect(result.current.processingError).toBeNull();
    });
  });

  describe('Word Translation Feature', () => {
    it('should provide word-level translations for interactive text', async () => {
      const mockResponse = {
        original_text: 'The quick brown fox',
        translated_text: 'El rápido zorro marrón',
        word_mappings: [
          { original: 'The', translated: 'El', position: 0 },
          { original: 'quick', translated: 'rápido', position: 1 },
          { original: 'brown', translated: 'marrón', position: 2 },
          { original: 'fox', translated: 'zorro', position: 3 },
        ],
      };

      (apiService.processImage as jest.Mock).mockResolvedValue(mockResponse);

      const { result } = renderHook(() => useTranslationStore());

      await act(async () => {
        await result.current.processImage('file://test.jpg');
      });

      await waitFor(() => {
        // Test word lookups (case-sensitive)
        expect(result.current.getWordTranslation('The')).toBe('El');
        expect(result.current.getWordTranslation('quick')).toBe('rápido');
        expect(result.current.getWordTranslation('brown')).toBe('marrón');
        expect(result.current.getWordTranslation('fox')).toBe('zorro');

        // Test case-insensitive lookups
        expect(result.current.getWordTranslation('the')).toBeDefined();
        expect(result.current.getWordTranslation('QUICK')).toBeDefined();
      });
    });

    it('should return undefined for words without translation', async () => {
      const mockResponse = {
        original_text: 'Hello',
        translated_text: 'Hola',
        word_mappings: [
          { original: 'Hello', translated: 'Hola', position: 0 },
        ],
      };

      (apiService.processImage as jest.Mock).mockResolvedValue(mockResponse);

      const { result } = renderHook(() => useTranslationStore());

      await act(async () => {
        await result.current.processImage('file://test.jpg');
      });

      await waitFor(() => {
        expect(result.current.getWordTranslation('NonExistent')).toBeUndefined();
      });
    });
  });
});

