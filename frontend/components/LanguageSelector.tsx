/**
 * Language selector dropdown component
 * PERFORMANCE OPTIMIZED: Memoized renders, optimized FlatList
 */

import React, { useState, useEffect, useCallback, useMemo, memo } from 'react';
import {
  View,
  Text,
  TouchableOpacity,
  Modal,
  FlatList,
  StyleSheet,
  SafeAreaView,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { COLORS, SPACING, FONT_SIZES, BORDER_RADIUS, SHADOWS } from '@/constants/theme';
import { useTranslationStore } from '@/store';
import { LanguageInfo } from '@/types/api';
import { shallowEqual } from '@/utils/performance';

const LanguageSelectorComponent = (): React.JSX.Element => {
  const [isModalVisible, setIsModalVisible] = useState(false);
  
  const {
    targetLanguage,
    availableLanguages,
    languagesLoaded,
    setTargetLanguage,
    loadLanguages,
    loadSavedLanguage,
  } = useTranslationStore();

  // Load languages and saved preference on mount
  useEffect(() => {
    loadLanguages();
    loadSavedLanguage();
  }, [loadLanguages, loadSavedLanguage]);

  // PERFORMANCE: Memoize selected language lookup
  const selectedLanguage = useMemo(
    () => availableLanguages.find((language) => language.code === targetLanguage),
    [availableLanguages, targetLanguage]
  );

  // PERFORMANCE: Memoize callbacks
  const handleLanguageSelect = useCallback((language: LanguageInfo) => {
    setTargetLanguage(language.code);
    setIsModalVisible(false);
  }, [setTargetLanguage]);

  const handleModalOpen = useCallback(() => setIsModalVisible(true), []);
  const handleModalClose = useCallback(() => setIsModalVisible(false), []);

  // PERFORMANCE: Memoize render function
  const renderLanguageItem = useCallback(({ item }: { item: LanguageInfo }) => {
    const isSelected = item.code === targetLanguage;
    
    return (
      <TouchableOpacity
        style={[styles.languageItem, isSelected && styles.languageItemSelected]}
        onPress={() => handleLanguageSelect(item)}
        activeOpacity={0.7}
      >
        <View style={styles.languageInfo}>
          <Text style={[styles.languageName, isSelected && styles.languageNameSelected]}>
            {item.name}
          </Text>
          <Text style={[styles.languageNative, isSelected && styles.languageNativeSelected]}>
            {item.native_name}
          </Text>
        </View>
        {isSelected && (
          <Ionicons name="checkmark-circle" size={24} color={COLORS.accent.main} />
        )}
      </TouchableOpacity>
    );
  }, [targetLanguage, handleLanguageSelect]);

  // PERFORMANCE: Memoize key extractor
  const keyExtractor = useCallback((item: LanguageInfo) => item.code, []);

  // PERFORMANCE: Memoize separator
  const ItemSeparator = useCallback(() => <View style={styles.separator} />, []);

  return (
    <View style={styles.container}>
      <Text style={styles.label}>Translate to</Text>
      
      <TouchableOpacity
        style={styles.selector}
        onPress={handleModalOpen}
        activeOpacity={0.7}
      >
        <View style={styles.selectedLanguage}>
          <Ionicons name="language" size={20} color={COLORS.accent.main} />
          <Text style={styles.selectedText}>
            {selectedLanguage?.name || 'Select Language'}
          </Text>
        </View>
        <Ionicons name="chevron-down" size={20} color={COLORS.text.secondary} />
      </TouchableOpacity>

      <Modal
        visible={isModalVisible}
        animationType="slide"
        presentationStyle="pageSheet"
        onRequestClose={handleModalClose}
      >
        <SafeAreaView style={styles.modalContainer}>
          <View style={styles.modalHeader}>
            <Text style={styles.modalTitle}>Select Language</Text>
            <TouchableOpacity
              onPress={handleModalClose}
              hitSlop={{ top: 10, bottom: 10, left: 10, right: 10 }}
            >
              <Ionicons name="close" size={28} color={COLORS.text.primary} />
            </TouchableOpacity>
          </View>
          
          <FlatList
            data={availableLanguages}
            renderItem={renderLanguageItem}
            keyExtractor={keyExtractor}
            contentContainerStyle={styles.listContent}
            ItemSeparatorComponent={ItemSeparator}
            showsVerticalScrollIndicator={false}
            // PERFORMANCE: Optimized FlatList props
            removeClippedSubviews={true}
            maxToRenderPerBatch={20}
            updateCellsBatchingPeriod={50}
            initialNumToRender={15}
            windowSize={10}
          />
        </SafeAreaView>
      </Modal>
    </View>
  );
};

// PERFORMANCE: Memoize component
export const LanguageSelector = memo(LanguageSelectorComponent);

const styles = StyleSheet.create({
  container: {
    paddingHorizontal: SPACING.md,
    marginBottom: SPACING.md,
  },
  label: {
    color: COLORS.text.secondary,
    fontSize: FONT_SIZES.sm,
    marginBottom: SPACING.xs,
    fontWeight: '500',
  },
  selector: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    backgroundColor: COLORS.background.secondary,
    paddingVertical: SPACING.md,
    paddingHorizontal: SPACING.md,
    borderRadius: BORDER_RADIUS.lg,
    borderWidth: 1,
    borderColor: COLORS.border.light,
  },
  selectedLanguage: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: SPACING.sm,
  },
  selectedText: {
    color: COLORS.text.primary,
    fontSize: FONT_SIZES.md,
    fontWeight: '500',
  },
  modalContainer: {
    flex: 1,
    backgroundColor: COLORS.background.primary,
  },
  modalHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    paddingHorizontal: SPACING.lg,
    paddingVertical: SPACING.md,
    borderBottomWidth: 1,
    borderBottomColor: COLORS.border.light,
  },
  modalTitle: {
    color: COLORS.text.primary,
    fontSize: FONT_SIZES.xl,
    fontWeight: '700',
  },
  listContent: {
    paddingVertical: SPACING.md,
  },
  languageItem: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    paddingVertical: SPACING.md,
    paddingHorizontal: SPACING.lg,
  },
  languageItemSelected: {
    backgroundColor: COLORS.background.secondary,
  },
  languageInfo: {
    flex: 1,
  },
  languageName: {
    color: COLORS.text.primary,
    fontSize: FONT_SIZES.md,
    fontWeight: '500',
  },
  languageNameSelected: {
    color: COLORS.accent.main,
  },
  languageNative: {
    color: COLORS.text.secondary,
    fontSize: FONT_SIZES.sm,
    marginTop: 2,
  },
  languageNativeSelected: {
    color: COLORS.accent.light,
  },
  separator: {
    height: 1,
    backgroundColor: COLORS.border.light,
    marginHorizontal: SPACING.lg,
  },
});

