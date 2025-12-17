/**
 * API response and request type definitions
 */

export interface LayoutBlock {
  block_type: 'title' | 'paragraph' | 'list';
  content: string;
  translated_content: string | null;
}

export interface WordMapping {
  original: string;
  translated: string;
  position: number;
}

export interface ProcessImageResponse {
  success: boolean;
  original_text: string;
  cleaned_text: string;
  translated_text: string;
  source_language: string;
  target_language: string;
  layout_blocks: LayoutBlock[];
  word_mappings: WordMapping[];
  ocr_quality: number;
  translation_confidence: number;
  html_output: string;
  pages_used?: number;
  remaining_credits?: number;
}

export interface ErrorResponse {
  success: false;
  error: string;
  detail?: string | Record<string, unknown>;
}

export interface LanguageInfo {
  code: string;
  name: string;
  native_name: string;
}

export interface LanguagesResponse {
  languages: LanguageInfo[];
}

export interface HealthResponse {
  status: string;
  tesseract_available: boolean;
  openai_configured: boolean;
  supabase_connected?: boolean;
  stripe_configured?: boolean;
}
