/**
 * Component for displaying selected image preview
 * PERFORMANCE OPTIMIZED: Uses memoization and OptimizedImage
 */

import React, { memo } from 'react';
import {
  View,
  TouchableOpacity,
  Text,
  StyleSheet,
  Dimensions,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { COLORS, SPACING, FONT_SIZES, BORDER_RADIUS, SHADOWS } from '@/constants/theme';
import { OptimizedImage } from './OptimizedImage';
import { shallowEqual } from '@/utils/performance';

interface ImagePreviewProps {
  imageUri: string;
  onRemove: () => void;
  onProcess: () => void;
  isProcessing?: boolean;
}

const { width: screenWidth } = Dimensions.get('window');
const imageWidth = screenWidth - SPACING.md * 2;
const imageHeight = imageWidth * 0.75;

const ImagePreviewComponent = ({
  imageUri,
  onRemove,
  onProcess,
  isProcessing = false,
}: ImagePreviewProps): React.JSX.Element => {
  return (
    <View style={styles.container}>
      <View style={styles.imageContainer}>
        <OptimizedImage
          source={imageUri}
          style={styles.image}
          priority="high"
        />
        
        {!isProcessing && (
          <TouchableOpacity
            style={styles.removeButton}
            onPress={onRemove}
            activeOpacity={0.7}
          >
            <Ionicons name="close-circle" size={32} color={COLORS.error} />
          </TouchableOpacity>
        )}
      </View>

      <TouchableOpacity
        style={[styles.processButton, isProcessing && styles.processButtonDisabled]}
        onPress={onProcess}
        disabled={isProcessing}
        activeOpacity={0.7}
      >
        {isProcessing ? (
          <>
            <Ionicons name="hourglass" size={24} color={COLORS.text.primary} />
            <Text style={styles.processButtonText}>Processing...</Text>
          </>
        ) : (
          <>
            <Ionicons name="scan" size={24} color={COLORS.text.primary} />
            <Text style={styles.processButtonText}>Extract & Translate Text</Text>
          </>
        )}
      </TouchableOpacity>
    </View>
  );
};

// PERFORMANCE: Memoize component
export const ImagePreview = memo(ImagePreviewComponent, shallowEqual);

const styles = StyleSheet.create({
  container: {
    paddingHorizontal: SPACING.md,
    gap: SPACING.md,
  },
  imageContainer: {
    position: 'relative',
    borderRadius: BORDER_RADIUS.lg,
    overflow: 'hidden',
    ...SHADOWS.lg,
  },
  image: {
    width: imageWidth,
    height: imageHeight,
    backgroundColor: COLORS.background.secondary,
  },
  removeButton: {
    position: 'absolute',
    top: SPACING.sm,
    right: SPACING.sm,
    backgroundColor: COLORS.background.overlay,
    borderRadius: BORDER_RADIUS.full,
  },
  processButton: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: COLORS.accent.main,
    paddingVertical: SPACING.md,
    paddingHorizontal: SPACING.lg,
    borderRadius: BORDER_RADIUS.lg,
    gap: SPACING.sm,
    ...SHADOWS.md,
  },
  processButtonDisabled: {
    backgroundColor: COLORS.primary[600],
    opacity: 0.7,
  },
  processButtonText: {
    color: COLORS.text.primary,
    fontSize: FONT_SIZES.lg,
    fontWeight: '600',
  },
});

