/**
 * Translation state management using Zustand
 */

import { create } from 'zustand';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { STORAGE_KEYS, DEFAULT_TARGET_LANGUAGE } from '@/constants/config';
import {
  ProcessImageResponse,
  LanguageInfo,
  WordMapping,
} from '@/types/api';
import { apiService } from '@/services/api';

interface TranslationState {
  // Current processing state
  isProcessing: boolean;
  processingError: string | null;
  
  // Current image and result
  currentImageUri: string | null;
  currentResult: ProcessImageResponse | null;
  
  // Language settings
  targetLanguage: string;
  availableLanguages: LanguageInfo[];
  languagesLoaded: boolean;
  
  // Word mapping for quick lookup
  wordMappingLookup: Map<string, string>;
  
  // Actions
  setTargetLanguage: (language: string) => Promise<void>;
  loadLanguages: () => Promise<void>;
  processImage: (imageUri: string) => Promise<void>;
  clearResult: () => void;
  getWordTranslation: (word: string) => string | undefined;
  loadSavedLanguage: () => Promise<void>;
}

export const useTranslationStore = create<TranslationState>((set, get) => ({
  // Initial state
  isProcessing: false,
  processingError: null,
  currentImageUri: null,
  currentResult: null,
  targetLanguage: DEFAULT_TARGET_LANGUAGE,
  availableLanguages: [],
  languagesLoaded: false,
  wordMappingLookup: new Map(),
  
  // Load saved target language from storage
  loadSavedLanguage: async () => {
    try {
      const savedLanguage = await AsyncStorage.getItem(STORAGE_KEYS.TARGET_LANGUAGE);
      if (savedLanguage) {
        set({ targetLanguage: savedLanguage });
      }
    } catch (error) {
      console.error('Failed to load saved language:', error);
    }
  },
  
  // Set target language and persist to storage
  setTargetLanguage: async (language: string) => {
    set({ targetLanguage: language });
    try {
      await AsyncStorage.setItem(STORAGE_KEYS.TARGET_LANGUAGE, language);
    } catch (error) {
      console.error('Failed to save language preference:', error);
    }
  },
  
  // Load available languages from API
  loadLanguages: async () => {
    if (get().languagesLoaded) {
      return;
    }
    
    try {
      const response = await apiService.getLanguages();
      set({ 
        availableLanguages: response.languages,
        languagesLoaded: true,
      });
    } catch (error) {
      console.error('Failed to load languages:', error);
      // Set some default languages as fallback
      set({
        availableLanguages: [
          { code: 'en', name: 'English', native_name: 'English' },
          { code: 'es', name: 'Spanish', native_name: 'Español' },
          { code: 'pt', name: 'Portuguese', native_name: 'Português' },
          { code: 'fr', name: 'French', native_name: 'Français' },
          { code: 'de', name: 'German', native_name: 'Deutsch' },
        ],
        languagesLoaded: true,
      });
    }
  },
  
  // Process image through OCR and translation
  processImage: async (imageUri: string) => {
    const { targetLanguage } = get();
    
    set({
      isProcessing: true,
      processingError: null,
      currentImageUri: imageUri,
      currentResult: null,
      wordMappingLookup: new Map(),
    });
    
    try {
      const result = await apiService.processImage(imageUri, targetLanguage);
      
      // Build word mapping lookup for quick access
      const wordMappingLookup = new Map<string, string>();
      result.word_mappings.forEach((mapping: WordMapping) => {
        // Store both lowercase and original case
        wordMappingLookup.set(mapping.original.toLowerCase(), mapping.translated);
        wordMappingLookup.set(mapping.original, mapping.translated);
      });
      
      set({
        currentResult: result,
        wordMappingLookup,
        isProcessing: false,
      });
    } catch (error) {
      const errorMessage = error instanceof Error 
        ? error.message 
        : 'An unexpected error occurred';
      
      set({
        processingError: errorMessage,
        isProcessing: false,
      });
    }
  },
  
  // Clear current result
  clearResult: () => {
    set({
      currentImageUri: null,
      currentResult: null,
      processingError: null,
      wordMappingLookup: new Map(),
    });
  },
  
  // Get translation for a specific word
  getWordTranslation: (word: string) => {
    const { wordMappingLookup } = get();
    // Try exact match first, then lowercase
    return wordMappingLookup.get(word) || wordMappingLookup.get(word.toLowerCase());
  },
}));

