export * from './api';

/**
 * Application state types
 */

export interface TranslationResult {
  id: string;
  imageUri: string;
  originalText: string;
  cleanedText: string;
  translatedText: string;
  sourceLanguage: string;
  targetLanguage: string;
  wordMappings: Map<string, string>;
  ocrQuality: number;
  translationConfidence: number;
  timestamp: Date;
}

export interface AppSettings {
  defaultTargetLanguage: string;
  autoDetectSourceLanguage: boolean;
  compressImages: boolean;
  saveHistory: boolean;
}

