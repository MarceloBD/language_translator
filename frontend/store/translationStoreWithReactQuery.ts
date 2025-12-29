/**
 * Translation store integrated with React Query
 * Combines Zustand for local state + React Query for server state
 */

import { create } from 'zustand';
import AsyncStorage from '@react-native-async-storage/async-storage';
import { STORAGE_KEYS, DEFAULT_TARGET_LANGUAGE } from '@/constants/config';
import type { ProcessImageResponse, WordMapping } from '@/types/api';

interface TranslationState {
  // Local state (managed by Zustand)
  currentImageUri: string | null;
  targetLanguage: string;
  wordMappingLookup: Map<string, string>;
  
  // Actions
  setCurrentImageUri: (uri: string | null) => void;
  setTargetLanguage: (language: string) => Promise<void>;
  buildWordMappingLookup: (mappings: WordMapping[]) => void;
  getWordTranslation: (word: string) => string | undefined;
  loadSavedLanguage: () => Promise<void>;
  clearResult: () => void;
}

export const useTranslationStore = create<TranslationState>((set, get) => ({
  // Initial state
  currentImageUri: null,
  targetLanguage: DEFAULT_TARGET_LANGUAGE,
  wordMappingLookup: new Map(),
  
  // Set current image URI
  setCurrentImageUri: (uri: string | null) => {
    set({ currentImageUri: uri });
  },
  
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
  
  // Set target language and persist to storage
  setTargetLanguage: async (language: string) => {
    set({ targetLanguage: language });
    try {
      await AsyncStorage.setItem(STORAGE_KEYS.TARGET_LANGUAGE, language);
    } catch (error) {
      if (__DEV__) {
        console.error('Failed to save language preference:', error);
      }
    }
  },
  
  // Build word mapping lookup from OCR result
  buildWordMappingLookup: (mappings: WordMapping[]) => {
    const wordMappingLookup = new Map<string, string>();
    const mappingsLength = mappings.length;
    
    for (let i = 0; i < mappingsLength; i++) {
      const mapping = mappings[i];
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
    
    set({ wordMappingLookup });
  },
  
  // Get translation for a specific word (O(1) lookup)
  getWordTranslation: (word: string) => {
    const { wordMappingLookup } = get();
    // Try exact match first, then lowercase
    return wordMappingLookup.get(word) || wordMappingLookup.get(word.toLowerCase());
  },
  
  // Clear current result
  clearResult: () => {
    set({
      currentImageUri: null,
      wordMappingLookup: new Map(),
    });
  },
}));

