/**
 * Optimized Translation state management using Zustand
 * PERFORMANCE: Debounced storage, memoized lookups, batched updates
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
import { debounce } from '@/utils/performance';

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
  
  // Word mapping for quick lookup (memoized)
  wordMappingLookup: Map<string, string>;
  
  // Actions
  setTargetLanguage: (language: string) => Promise<void>;
  loadLanguages: () => Promise<void>;
  processImage: (imageUri: string) => Promise<void>;
  clearResult: () => void;
  getWordTranslation: (word: string) => string | undefined;
  loadSavedLanguage: () => Promise<void>;
}

// PERFORMANCE: Debounced AsyncStorage save
const debouncedStorageSave = debounce(
  async (key: string, value: string) => {
    try {
      await AsyncStorage.setItem(key, value);
    } catch (error) {
      if (__DEV__) {
        console.error('Failed to save to storage:', error);
      }
    }
  },
  500
);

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
      if (__DEV__) {
        console.error('Failed to load saved language:', error);
      }
    }
  },
  
  // PERFORMANCE: Debounced storage save
  setTargetLanguage: async (language: string) => {
    set({ targetLanguage: language });
    // Debounce storage save to avoid excessive I/O
    debouncedStorageSave(STORAGE_KEYS.TARGET_LANGUAGE, language);
  },
  
  // Load available languages from API (with caching)
  loadLanguages: async () => {
    // PERFORMANCE: Avoid redundant API calls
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
      if (__DEV__) {
        console.error('Failed to load languages:', error);
      }
      // Set fallback languages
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
    
    // Batch state updates
    set({
      isProcessing: true,
      processingError: null,
      currentImageUri: imageUri,
      currentResult: null,
      wordMappingLookup: new Map(),
    });
    
    try {
      const result = await apiService.processImage(imageUri, targetLanguage);
      
      // PERFORMANCE: Pre-compute word mapping lookup
      // Build both lowercase and original case mappings at once
      const wordMappingLookup = new Map<string, string>();
      const mappingsLength = result.word_mappings.length;
      
      for (let i = 0; i < mappingsLength; i++) {
        const mapping = result.word_mappings[i];
        const original = mapping.original;
        const translated = mapping.translated;
        
        // Store original case
        wordMappingLookup.set(original, translated);
        
        // Store lowercase for case-insensitive lookup
        const lowerOriginal = original.toLowerCase();
        if (!wordMappingLookup.has(lowerOriginal)) {
          wordMappingLookup.set(lowerOriginal, translated);
        }
      }
      
      // Single state update with all data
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
    // Batch all clear operations
    set({
      currentImageUri: null,
      currentResult: null,
      processingError: null,
      wordMappingLookup: new Map(),
    });
  },
  
  // PERFORMANCE: O(1) lookup with memoized Map
  getWordTranslation: (word: string) => {
    const { wordMappingLookup } = get();
    
    // Try exact match first (fastest)
    const exactMatch = wordMappingLookup.get(word);
    if (exactMatch) return exactMatch;
    
    // Try lowercase match
    return wordMappingLookup.get(word.toLowerCase());
  },
}));

