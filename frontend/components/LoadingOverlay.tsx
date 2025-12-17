/**
 * Full-screen loading overlay with animated indicator
 */

import React, { useEffect, useRef } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ActivityIndicator,
  Animated,
  Easing,
} from 'react-native';
import { COLORS, SPACING, FONT_SIZES } from '@/constants/theme';

interface LoadingOverlayProps {
  message?: string;
  visible: boolean;
}

export function LoadingOverlay({
  message = 'Processing image...',
  visible,
}: LoadingOverlayProps): React.JSX.Element | null {
  const fadeAnimation = useRef(new Animated.Value(0)).current;
  const pulseAnimation = useRef(new Animated.Value(1)).current;

  useEffect(() => {
    if (visible) {
      Animated.timing(fadeAnimation, {
        toValue: 1,
        duration: 200,
        useNativeDriver: true,
      }).start();

      // Pulse animation for the indicator
      Animated.loop(
        Animated.sequence([
          Animated.timing(pulseAnimation, {
            toValue: 1.1,
            duration: 800,
            easing: Easing.inOut(Easing.ease),
            useNativeDriver: true,
          }),
          Animated.timing(pulseAnimation, {
            toValue: 1,
            duration: 800,
            easing: Easing.inOut(Easing.ease),
            useNativeDriver: true,
          }),
        ])
      ).start();
    } else {
      Animated.timing(fadeAnimation, {
        toValue: 0,
        duration: 200,
        useNativeDriver: true,
      }).start();
    }
  }, [visible, fadeAnimation, pulseAnimation]);

  if (!visible) {
    return null;
  }

  return (
    <Animated.View style={[styles.overlay, { opacity: fadeAnimation }]}>
      <View style={styles.content}>
        <Animated.View style={{ transform: [{ scale: pulseAnimation }] }}>
          <ActivityIndicator size="large" color={COLORS.accent.main} />
        </Animated.View>
        <Text style={styles.message}>{message}</Text>
        <Text style={styles.subMessage}>
          This may take a moment depending on the image
        </Text>
      </View>
    </Animated.View>
  );
}

const styles = StyleSheet.create({
  overlay: {
    ...StyleSheet.absoluteFillObject,
    backgroundColor: COLORS.background.overlay,
    justifyContent: 'center',
    alignItems: 'center',
    zIndex: 1000,
  },
  content: {
    alignItems: 'center',
    gap: SPACING.lg,
    padding: SPACING.xl,
    backgroundColor: COLORS.background.secondary,
    borderRadius: 20,
    maxWidth: 280,
  },
  message: {
    color: COLORS.text.primary,
    fontSize: FONT_SIZES.lg,
    fontWeight: '600',
    textAlign: 'center',
  },
  subMessage: {
    color: COLORS.text.secondary,
    fontSize: FONT_SIZES.sm,
    textAlign: 'center',
  },
});

