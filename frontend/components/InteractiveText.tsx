/**
 * Interactive text component with long-press word translation
 * SECURITY FIX: Sanitizes text to prevent XSS
 */

import React, { useState, useCallback, useMemo } from 'react';
import {
  View,
  Text,
  TouchableOpacity,
  Modal,
  StyleSheet,
  Pressable,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { COLORS, SPACING, FONT_SIZES, BORDER_RADIUS, SHADOWS } from '@/constants/theme';
import { sanitizeInput } from '@/utils/security';

interface InteractiveTextProps {
  text: string;
  getWordTranslation: (word: string) => string | undefined;
  textStyle?: object;
}

interface WordTooltipProps {
  visible: boolean;
  word: string;
  translation: string | undefined;
  onClose: () => void;
}

function WordTooltip({ visible, word, translation, onClose }: WordTooltipProps): React.JSX.Element | null {
  if (!visible) {
    return null;
  }

  return (
    <Modal
      visible={visible}
      transparent
      animationType="fade"
      onRequestClose={onClose}
    >
      <Pressable style={styles.tooltipOverlay} onPress={onClose}>
        <View style={styles.tooltipContainer}>
          <View style={styles.tooltipContent}>
            <View style={styles.tooltipHeader}>
              <Ionicons name="language" size={20} color={COLORS.accent.main} />
              <Text style={styles.tooltipTitle}>Word Translation</Text>
            </View>
            
            <View style={styles.wordSection}>
              <Text style={styles.wordLabel}>Original:</Text>
              <Text style={styles.wordOriginal}>{word}</Text>
            </View>
            
            <View style={styles.arrowContainer}>
              <Ionicons name="arrow-down" size={20} color={COLORS.accent.main} />
            </View>
            
            <View style={styles.wordSection}>
              <Text style={styles.wordLabel}>Translated:</Text>
              <Text style={styles.wordTranslated}>
                {translation || 'Translation not available'}
              </Text>
            </View>
          </View>
          
          <TouchableOpacity style={styles.closeButton} onPress={onClose}>
            <Text style={styles.closeButtonText}>Close</Text>
          </TouchableOpacity>
        </View>
      </Pressable>
    </Modal>
  );
}

export function InteractiveText({
  text,
  getWordTranslation,
  textStyle,
}: InteractiveTextProps): React.JSX.Element {
  const [selectedWord, setSelectedWord] = useState<string | null>(null);
  const [tooltipVisible, setTooltipVisible] = useState(false);

  // SECURITY FIX: Sanitize text to prevent XSS
  const sanitizedText = useMemo(() => sanitizeInput(text), [text]);

  const handleWordLongPress = useCallback((word: string) => {
    // Clean the word of punctuation
    const cleanedWord = word.replace(/[^\w]/g, '');
    if (cleanedWord) {
      setSelectedWord(cleanedWord);
      setTooltipVisible(true);
    }
  }, []);

  const handleCloseTooltip = useCallback(() => {
    setTooltipVisible(false);
    setSelectedWord(null);
  }, []);

  // Split text into words while preserving spaces and punctuation
  const renderInteractiveText = () => {
    const words = sanitizedText.split(/(\s+)/);
    
    return words.map((word, index) => {
      // If it's whitespace, render it as-is
      if (/^\s+$/.test(word)) {
        return <Text key={index}>{word}</Text>;
      }

      // Check if this word has a translation available
      const cleanedWord = word.replace(/[^\w]/g, '');
      const hasTranslation = cleanedWord && getWordTranslation(cleanedWord);

      return (
        <TouchableOpacity
          key={index}
          onLongPress={() => handleWordLongPress(word)}
          delayLongPress={300}
          activeOpacity={0.7}
        >
          <Text
            style={[
              styles.word,
              textStyle,
              hasTranslation && styles.wordWithTranslation,
            ]}
          >
            {word}
          </Text>
        </TouchableOpacity>
      );
    });
  };

  return (
    <View style={styles.container}>
      <Text style={styles.textContainer}>
        {renderInteractiveText()}
      </Text>
      
      <WordTooltip
        visible={tooltipVisible}
        word={selectedWord || ''}
        translation={selectedWord ? getWordTranslation(selectedWord) : undefined}
        onClose={handleCloseTooltip}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
  },
  textContainer: {
    flexDirection: 'row',
    flexWrap: 'wrap',
  },
  word: {
    color: COLORS.text.primary,
    fontSize: FONT_SIZES.md,
    lineHeight: 24,
  },
  wordWithTranslation: {
    textDecorationLine: 'underline',
    textDecorationStyle: 'dotted',
    textDecorationColor: COLORS.accent.main,
  },
  tooltipOverlay: {
    flex: 1,
    backgroundColor: COLORS.background.overlay,
    justifyContent: 'center',
    alignItems: 'center',
    padding: SPACING.lg,
  },
  tooltipContainer: {
    backgroundColor: COLORS.background.secondary,
    borderRadius: BORDER_RADIUS.xl,
    padding: SPACING.lg,
    width: '100%',
    maxWidth: 320,
    ...SHADOWS.lg,
  },
  tooltipContent: {
    gap: SPACING.md,
  },
  tooltipHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: SPACING.sm,
    marginBottom: SPACING.sm,
  },
  tooltipTitle: {
    color: COLORS.text.primary,
    fontSize: FONT_SIZES.lg,
    fontWeight: '700',
  },
  wordSection: {
    backgroundColor: COLORS.background.tertiary,
    padding: SPACING.md,
    borderRadius: BORDER_RADIUS.md,
  },
  wordLabel: {
    color: COLORS.text.secondary,
    fontSize: FONT_SIZES.xs,
    marginBottom: SPACING.xs,
    textTransform: 'uppercase',
    letterSpacing: 1,
  },
  wordOriginal: {
    color: COLORS.text.primary,
    fontSize: FONT_SIZES.xl,
    fontWeight: '600',
  },
  wordTranslated: {
    color: COLORS.accent.light,
    fontSize: FONT_SIZES.xl,
    fontWeight: '600',
  },
  arrowContainer: {
    alignItems: 'center',
  },
  closeButton: {
    backgroundColor: COLORS.accent.main,
    paddingVertical: SPACING.md,
    borderRadius: BORDER_RADIUS.md,
    marginTop: SPACING.lg,
    alignItems: 'center',
  },
  closeButtonText: {
    color: COLORS.text.primary,
    fontSize: FONT_SIZES.md,
    fontWeight: '600',
  },
});

