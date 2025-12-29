/**
 * React Query mutation for OCR processing
 * Handles image upload, processing, and translation
 */

import { useMutation, useQueryClient } from '@tanstack/react-query';
import { apiService } from '@/services/api';
import type { ProcessImageResponse } from '@/types/api';
import { useTranslationStore } from '@/store/translationStoreWithReactQuery';
import { logger } from '@/utils/logger';
import { ErrorCategory } from '@/services/errorMonitoring';

interface ProcessImageParams {
  imageUri: string;
  targetLanguage: string;
}

export const OCR_HISTORY_QUERY_KEY = ['ocr', 'history'] as const;

export const useOCRMutation = () => {
  const queryClient = useQueryClient();
  const { buildWordMappingLookup, setCurrentImageUri } = useTranslationStore();

  return useMutation({
    mutationFn: async ({ imageUri, targetLanguage }: ProcessImageParams): Promise<ProcessImageResponse> => {
      logger.action('ocr_process_started', { targetLanguage });
      
      try {
        const result = await apiService.processImage(imageUri, targetLanguage);
        return result;
      } catch (error) {
        logger.error('OCR processing failed', error as Error, ErrorCategory.OCR);
        throw error;
      }
    },
    
    onMutate: async ({ imageUri }) => {
      // Set image URI immediately (optimistic update)
      setCurrentImageUri(imageUri);
    },
    
    onSuccess: (data) => {
      logger.action('ocr_process_completed', {
        detectedLanguage: data.detected_language,
        targetLanguage: data.target_language,
        pagesUsed: data.pages_used,
      });
      
      // Build word mapping lookup for interactive text
      buildWordMappingLookup(data.word_mappings);
      
      // Invalidate related queries
      queryClient.invalidateQueries({ queryKey: OCR_HISTORY_QUERY_KEY });
      
      // Could also update usage quota here
      queryClient.invalidateQueries({ queryKey: ['subscription', 'balance'] });
    },
    
    onError: (error: Error) => {
      logger.error('OCR mutation error', error, ErrorCategory.OCR);
      
      // Could show a toast notification here
      // toast.error(error.message);
    },
    
    // Retry configuration
    retry: 1, // Retry once on failure
    retryDelay: 1000, // Wait 1 second before retry
  });
};

/**
 * Hook for getting OCR processing state
 */
export const useOCRState = () => {
  const { currentImageUri, getWordTranslation, clearResult } = useTranslationStore();
  
  return {
    currentImageUri,
    getWordTranslation,
    clearResult,
  };
};

