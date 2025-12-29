/**
 * Home screen - Image capture and translation (authenticated)
 * PERFORMANCE OPTIMIZED: Memoized callbacks, optimized renders
 */

import React, { useEffect, useCallback, useMemo } from 'react';
import {
  View,
  Text,
  ScrollView,
  StyleSheet,
  SafeAreaView,
} from 'react-native';
import { useRouter } from 'expo-router';
import { Ionicons } from '@expo/vector-icons';
import { COLORS, SPACING, FONT_SIZES, BORDER_RADIUS } from '@/constants/theme';
import { useImagePicker } from '@/hooks';
import { useTranslationStore, useSubscriptionStore } from '@/store';
import {
  ImagePickerButtons,
  LanguageSelector,
  ImagePreview,
  LoadingOverlay,
  ErrorView,
  UsageIndicator,
} from '@/components';
import { usePerformanceMonitor } from '@/hooks/usePerformanceMonitor';

export default function HomeScreen(): React.JSX.Element {
  // PERFORMANCE: Monitor component performance
  usePerformanceMonitor('HomeScreen', __DEV__);

  const router = useRouter();
  
  const {
    selectedImageUri,
    isLoading: isPickerLoading,
    pickFromCamera,
    pickFromGallery,
    clearImage,
  } = useImagePicker();

  const {
    isProcessing,
    processingError,
    currentResult,
    processImage,
    clearResult,
  } = useTranslationStore();

  const {
    subscription,
    balance,
    refreshBalance,
  } = useSubscriptionStore();

  // Navigate to results when processing completes
  useEffect(() => {
    if (currentResult && !isProcessing) {
      router.push('/results');
    }
  }, [currentResult, isProcessing, router]);

  // Refresh balance after processing
  useEffect(() => {
    if (currentResult) {
      refreshBalance();
    }
  }, [currentResult, refreshBalance]);

  const handleProcess = useCallback(() => {
    if (selectedImageUri) {
      processImage(selectedImageUri);
    }
  }, [selectedImageUri, processImage]);

  const handleClearImage = useCallback(() => {
    clearImage();
    clearResult();
  }, [clearImage, clearResult]);

  const handleRetry = useCallback(() => {
    clearResult();
  }, [clearResult]);

  // PERFORMANCE: Memoize hasNoCredits check
  const hasNoCredits = useMemo(
    () => (balance?.total_available ?? 0) === 0,
    [balance?.total_available]
  );

  // Show error view if there's an error
  if (processingError) {
    return (
      <SafeAreaView style={styles.container}>
        <ErrorView
          message={processingError}
          onRetry={handleRetry}
          onDismiss={handleClearImage}
        />
      </SafeAreaView>
    );
  }

  return (
    <SafeAreaView style={styles.container}>
      <LoadingOverlay visible={isProcessing} message="Extracting and translating text..." />
      
      <ScrollView
        style={styles.scrollView}
        contentContainerStyle={styles.scrollContent}
        showsVerticalScrollIndicator={false}
      >
        {/* Usage Indicator */}
        {balance && subscription && (
          <View style={styles.usageSection}>
            <UsageIndicator
              totalAvailable={balance.total_available}
              monthlyQuota={balance.monthly_quota}
              monthlyUsed={balance.monthly_used}
              bonusCredits={balance.bonus_credits}
              tier={subscription.tier}
            />
          </View>
        )}

        {/* Header Section */}
        <View style={styles.header}>
          <View style={styles.iconContainer}>
            <Ionicons name="scan" size={40} color={COLORS.accent.main} />
          </View>
          <Text style={styles.title}>Translate Image</Text>
          <Text style={styles.subtitle}>
            Take a photo or select an image to extract and translate text
          </Text>
        </View>

        {/* Language Selector */}
        <LanguageSelector />

        {/* Image Selection or Preview */}
        {selectedImageUri ? (
          <ImagePreview
            imageUri={selectedImageUri}
            onRemove={handleClearImage}
            onProcess={handleProcess}
            isProcessing={isProcessing}
          />
        ) : (
          <View style={styles.pickerSection}>
            <ImagePickerButtons
              onCameraPress={pickFromCamera}
              onGalleryPress={pickFromGallery}
              isLoading={isPickerLoading}
              disabled={isProcessing || hasNoCredits}
            />
            
            {hasNoCredits && (
              <Text style={styles.noCreditsWarning}>
                You have no credits remaining. Please upgrade your plan to continue.
              </Text>
            )}
          </View>
        )}
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: COLORS.background.primary,
  },
  scrollView: {
    flex: 1,
  },
  scrollContent: {
    paddingBottom: SPACING.xxl,
  },
  usageSection: {
    paddingHorizontal: SPACING.md,
    paddingTop: SPACING.md,
  },
  header: {
    alignItems: 'center',
    paddingVertical: SPACING.lg,
    paddingHorizontal: SPACING.lg,
  },
  iconContainer: {
    width: 70,
    height: 70,
    borderRadius: BORDER_RADIUS.full,
    backgroundColor: COLORS.background.secondary,
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: SPACING.md,
  },
  title: {
    color: COLORS.text.primary,
    fontSize: FONT_SIZES.xl,
    fontWeight: '700',
    textAlign: 'center',
    marginBottom: SPACING.xs,
  },
  subtitle: {
    color: COLORS.text.secondary,
    fontSize: FONT_SIZES.sm,
    textAlign: 'center',
    lineHeight: 20,
  },
  pickerSection: {
    marginTop: SPACING.md,
  },
  noCreditsWarning: {
    color: COLORS.error,
    fontSize: FONT_SIZES.sm,
    textAlign: 'center',
    marginTop: SPACING.md,
    paddingHorizontal: SPACING.lg,
  },
});

