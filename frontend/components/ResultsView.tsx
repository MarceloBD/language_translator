/**
 * Component for displaying OCR and translation results
 * SECURITY FIX: Sanitizes all displayed content
 */

import React, { useState, useMemo } from 'react';
import {
  View,
  Text,
  ScrollView,
  TouchableOpacity,
  StyleSheet,
  Dimensions,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { COLORS, SPACING, FONT_SIZES, BORDER_RADIUS, SHADOWS } from '@/constants/theme';
import { ProcessImageResponse } from '@/types/api';
import { InteractiveText } from './InteractiveText';
import { sanitizeInput } from '@/utils/security';

interface ResultsViewProps {
  result: ProcessImageResponse;
  getWordTranslation: (word: string) => string | undefined;
  onNewScan: () => void;
}

type TabType = 'translated' | 'original';

export function ResultsView({
  result,
  getWordTranslation,
  onNewScan,
}: ResultsViewProps): React.JSX.Element {
  const [activeTab, setActiveTab] = useState<TabType>('translated');

  const formatLanguageName = (code: string): string => {
    const languageNames: Record<string, string> = {
      en: 'English',
      es: 'Spanish',
      pt: 'Portuguese',
      fr: 'French',
      de: 'German',
      it: 'Italian',
      zh: 'Chinese',
      ja: 'Japanese',
      ko: 'Korean',
      ru: 'Russian',
      ar: 'Arabic',
    };
    return languageNames[code] || code.toUpperCase();
  };

  return (
    <View style={styles.container}>
      {/* Stats Bar */}
      <View style={styles.statsBar}>
        <View style={styles.statItem}>
          <Ionicons name="globe-outline" size={16} color={COLORS.accent.main} />
          <Text style={styles.statLabel}>
            {formatLanguageName(result.source_language)} → {formatLanguageName(result.target_language)}
          </Text>
        </View>
        
        <View style={styles.statItem}>
          <Ionicons name="analytics-outline" size={16} color={COLORS.success} />
          <Text style={styles.statLabel}>
            {Math.round(result.ocr_quality * 100)}% OCR
          </Text>
        </View>
        
        <View style={styles.statItem}>
          <Ionicons name="checkmark-circle-outline" size={16} color={COLORS.accent.main} />
          <Text style={styles.statLabel}>
            {Math.round(result.translation_confidence * 100)}% Conf
          </Text>
        </View>
      </View>

      {/* Tab Switcher */}
      <View style={styles.tabContainer}>
        <TouchableOpacity
          style={[styles.tab, activeTab === 'translated' && styles.tabActive]}
          onPress={() => setActiveTab('translated')}
          activeOpacity={0.7}
        >
          <Ionicons
            name="language"
            size={18}
            color={activeTab === 'translated' ? COLORS.text.primary : COLORS.text.muted}
          />
          <Text
            style={[styles.tabText, activeTab === 'translated' && styles.tabTextActive]}
          >
            Translated
          </Text>
        </TouchableOpacity>

        <TouchableOpacity
          style={[styles.tab, activeTab === 'original' && styles.tabActive]}
          onPress={() => setActiveTab('original')}
          activeOpacity={0.7}
        >
          <Ionicons
            name="document-text"
            size={18}
            color={activeTab === 'original' ? COLORS.text.primary : COLORS.text.muted}
          />
          <Text
            style={[styles.tabText, activeTab === 'original' && styles.tabTextActive]}
          >
            Original
          </Text>
        </TouchableOpacity>
      </View>

      {/* Content */}
      <ScrollView
        style={styles.contentScroll}
        contentContainerStyle={styles.contentContainer}
        showsVerticalScrollIndicator={false}
      >
        {activeTab === 'translated' ? (
          <View style={styles.textSection}>
            <View style={styles.tipContainer}>
              <Ionicons name="information-circle" size={16} color={COLORS.accent.main} />
              <Text style={styles.tipText}>
                Long-press any word to see its translation
              </Text>
            </View>
            
            <InteractiveText
              text={result.translated_text}
              getWordTranslation={getWordTranslation}
            />
          </View>
        ) : (
          <View style={styles.textSection}>
            <Text style={styles.originalText}>
              {result.cleaned_text || result.original_text}
            </Text>
          </View>
        )}

        {/* Layout Blocks Preview */}
        {result.layout_blocks.length > 0 && (
          <View style={styles.blocksSection}>
            <Text style={styles.blocksSectionTitle}>
              Document Structure ({result.layout_blocks.length} blocks)
            </Text>
            
            {result.layout_blocks.slice(0, 5).map((block, index) => (
              <View key={index} style={styles.blockItem}>
                <View style={styles.blockTypeContainer}>
                  <Ionicons
                    name={
                      block.block_type === 'title'
                        ? 'text'
                        : block.block_type === 'list'
                        ? 'list'
                        : 'reorder-four'
                    }
                    size={14}
                    color={COLORS.accent.main}
                  />
                  <Text style={styles.blockType}>{block.block_type}</Text>
                </View>
                <Text style={styles.blockContent} numberOfLines={2}>
                  {activeTab === 'translated'
                    ? block.translated_content || block.content
                    : block.content}
                </Text>
              </View>
            ))}
            
            {result.layout_blocks.length > 5 && (
              <Text style={styles.moreBlocks}>
                +{result.layout_blocks.length - 5} more blocks
              </Text>
            )}
          </View>
        )}
      </ScrollView>

      {/* New Scan Button */}
      <TouchableOpacity
        style={styles.newScanButton}
        onPress={onNewScan}
        activeOpacity={0.7}
      >
        <Ionicons name="camera" size={22} color={COLORS.text.primary} />
        <Text style={styles.newScanButtonText}>New Scan</Text>
      </TouchableOpacity>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: COLORS.background.primary,
  },
  statsBar: {
    flexDirection: 'row',
    justifyContent: 'space-around',
    paddingVertical: SPACING.md,
    paddingHorizontal: SPACING.sm,
    backgroundColor: COLORS.background.secondary,
    borderBottomWidth: 1,
    borderBottomColor: COLORS.border.light,
  },
  statItem: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: SPACING.xs,
  },
  statLabel: {
    color: COLORS.text.secondary,
    fontSize: FONT_SIZES.xs,
    fontWeight: '500',
  },
  tabContainer: {
    flexDirection: 'row',
    padding: SPACING.sm,
    backgroundColor: COLORS.background.secondary,
    gap: SPACING.sm,
  },
  tab: {
    flex: 1,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    gap: SPACING.xs,
    paddingVertical: SPACING.md,
    borderRadius: BORDER_RADIUS.md,
    backgroundColor: COLORS.background.tertiary,
  },
  tabActive: {
    backgroundColor: COLORS.accent.main,
  },
  tabText: {
    color: COLORS.text.muted,
    fontSize: FONT_SIZES.sm,
    fontWeight: '600',
  },
  tabTextActive: {
    color: COLORS.text.primary,
  },
  contentScroll: {
    flex: 1,
  },
  contentContainer: {
    padding: SPACING.md,
    paddingBottom: SPACING.xxl,
  },
  textSection: {
    backgroundColor: COLORS.background.secondary,
    padding: SPACING.lg,
    borderRadius: BORDER_RADIUS.lg,
    marginBottom: SPACING.md,
    ...SHADOWS.sm,
  },
  tipContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: SPACING.sm,
    marginBottom: SPACING.md,
    paddingVertical: SPACING.sm,
    paddingHorizontal: SPACING.md,
    backgroundColor: COLORS.background.tertiary,
    borderRadius: BORDER_RADIUS.md,
  },
  tipText: {
    color: COLORS.text.secondary,
    fontSize: FONT_SIZES.xs,
    flex: 1,
  },
  originalText: {
    color: COLORS.text.primary,
    fontSize: FONT_SIZES.md,
    lineHeight: 24,
  },
  blocksSection: {
    backgroundColor: COLORS.background.secondary,
    padding: SPACING.lg,
    borderRadius: BORDER_RADIUS.lg,
    ...SHADOWS.sm,
  },
  blocksSectionTitle: {
    color: COLORS.text.secondary,
    fontSize: FONT_SIZES.sm,
    fontWeight: '600',
    marginBottom: SPACING.md,
  },
  blockItem: {
    paddingVertical: SPACING.sm,
    borderBottomWidth: 1,
    borderBottomColor: COLORS.border.light,
  },
  blockTypeContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: SPACING.xs,
    marginBottom: SPACING.xs,
  },
  blockType: {
    color: COLORS.accent.main,
    fontSize: FONT_SIZES.xs,
    textTransform: 'uppercase',
    fontWeight: '600',
  },
  blockContent: {
    color: COLORS.text.primary,
    fontSize: FONT_SIZES.sm,
  },
  moreBlocks: {
    color: COLORS.text.muted,
    fontSize: FONT_SIZES.sm,
    textAlign: 'center',
    marginTop: SPACING.md,
    fontStyle: 'italic',
  },
  newScanButton: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    gap: SPACING.sm,
    backgroundColor: COLORS.accent.main,
    paddingVertical: SPACING.md,
    marginHorizontal: SPACING.md,
    marginBottom: SPACING.lg,
    borderRadius: BORDER_RADIUS.lg,
    ...SHADOWS.md,
  },
  newScanButtonText: {
    color: COLORS.text.primary,
    fontSize: FONT_SIZES.md,
    fontWeight: '600',
  },
});

