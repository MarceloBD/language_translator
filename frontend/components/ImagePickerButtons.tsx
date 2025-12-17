/**
 * Component with buttons for selecting images from camera or gallery
 */

import React from 'react';
import {
  View,
  TouchableOpacity,
  Text,
  StyleSheet,
  ActivityIndicator,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { COLORS, SPACING, FONT_SIZES, BORDER_RADIUS, SHADOWS } from '@/constants/theme';

interface ImagePickerButtonsProps {
  onCameraPress: () => void;
  onGalleryPress: () => void;
  isLoading?: boolean;
  disabled?: boolean;
}

export function ImagePickerButtons({
  onCameraPress,
  onGalleryPress,
  isLoading = false,
  disabled = false,
}: ImagePickerButtonsProps): React.JSX.Element {
  const isDisabled = isLoading || disabled;

  return (
    <View style={styles.container}>
      <TouchableOpacity
        style={[styles.button, styles.cameraButton, isDisabled && styles.buttonDisabled]}
        onPress={onCameraPress}
        disabled={isDisabled}
        activeOpacity={0.7}
      >
        {isLoading ? (
          <ActivityIndicator color={COLORS.text.primary} size="small" />
        ) : (
          <>
            <Ionicons name="camera" size={28} color={COLORS.text.primary} />
            <Text style={styles.buttonText}>Take Photo</Text>
          </>
        )}
      </TouchableOpacity>

      <TouchableOpacity
        style={[styles.button, styles.galleryButton, isDisabled && styles.buttonDisabled]}
        onPress={onGalleryPress}
        disabled={isDisabled}
        activeOpacity={0.7}
      >
        {isLoading ? (
          <ActivityIndicator color={COLORS.text.primary} size="small" />
        ) : (
          <>
            <Ionicons name="images" size={28} color={COLORS.text.primary} />
            <Text style={styles.buttonText}>Choose from Gallery</Text>
          </>
        )}
      </TouchableOpacity>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flexDirection: 'row',
    gap: SPACING.md,
    paddingHorizontal: SPACING.md,
  },
  button: {
    flex: 1,
    flexDirection: 'column',
    alignItems: 'center',
    justifyContent: 'center',
    paddingVertical: SPACING.lg,
    paddingHorizontal: SPACING.md,
    borderRadius: BORDER_RADIUS.lg,
    gap: SPACING.sm,
    ...SHADOWS.md,
  },
  cameraButton: {
    backgroundColor: COLORS.accent.main,
  },
  galleryButton: {
    backgroundColor: COLORS.secondary.main,
  },
  buttonDisabled: {
    opacity: 0.5,
  },
  buttonText: {
    color: COLORS.text.primary,
    fontSize: FONT_SIZES.sm,
    fontWeight: '600',
    textAlign: 'center',
  },
});

