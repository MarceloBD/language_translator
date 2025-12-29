/**
 * React Query mutation hook for OCR processing
 */

import { useMutation, useQueryClient } from '@tanstack/react-query';
import { apiService } from '@/services/api';
import type { ProcessImageResponse } from '@/types/api';
import * as Haptics from 'expo-haptics';

interface OCRProcessInput {
  imageUri: string;
  targetLanguage: string;
  shouldCompress?: boolean;
}

export const useOCRProcess = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: async ({ imageUri, targetLanguage, shouldCompress = true }: OCRProcessInput) => {
      return await apiService.processImage(imageUri, targetLanguage, shouldCompress);
    },
    
    onSuccess: async (data: ProcessImageResponse) => {
      // Haptic feedback on success
      await Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success);
      
      // Invalidate relevant queries to refresh data
      queryClient.invalidateQueries({ queryKey: ['translation-history'] });
      queryClient.invalidateQueries({ queryKey: ['subscription'] });
      queryClient.invalidateQueries({ queryKey: ['usage-stats'] });
    },
    
    onError: async (error: Error) => {
      // Haptic feedback on error
      await Haptics.notificationAsync(Haptics.NotificationFeedbackType.Error);
      
      console.error('OCR processing failed:', error);
    },
    
    // Retry once on failure
    retry: 1,
    retryDelay: 2000,
  });
};

