/**
 * OAuth sign-in buttons for Google and Apple
 */

import React from 'react';
import {
  TouchableOpacity,
  Text,
  StyleSheet,
  ActivityIndicator,
  View,
  Platform,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { COLORS, SPACING, FONT_SIZES, BORDER_RADIUS, SHADOWS } from '@/constants/theme';

interface AuthButtonProps {
  provider: 'google' | 'apple';
  onPress: () => void;
  isLoading?: boolean;
  disabled?: boolean;
}

export function AuthButton({
  provider,
  onPress,
  isLoading = false,
  disabled = false,
}: AuthButtonProps): React.JSX.Element {
  const isDisabled = isLoading || disabled;
  
  const config = {
    google: {
      icon: 'logo-google' as const,
      label: 'Continue with Google',
      backgroundColor: '#ffffff',
      textColor: '#1f1f1f',
      iconColor: '#4285F4',
    },
    apple: {
      icon: 'logo-apple' as const,
      label: 'Continue with Apple',
      backgroundColor: '#000000',
      textColor: '#ffffff',
      iconColor: '#ffffff',
    },
  };
  
  const { icon, label, backgroundColor, textColor, iconColor } = config[provider];
  
  // Hide Apple sign-in on Android (not supported)
  if (provider === 'apple' && Platform.OS === 'android') {
    return <View />;
  }

  return (
    <TouchableOpacity
      style={[
        styles.button,
        { backgroundColor },
        isDisabled && styles.buttonDisabled,
      ]}
      onPress={onPress}
      disabled={isDisabled}
      activeOpacity={0.7}
    >
      {isLoading ? (
        <ActivityIndicator color={textColor} size="small" />
      ) : (
        <>
          <Ionicons name={icon} size={20} color={iconColor} />
          <Text style={[styles.buttonText, { color: textColor }]}>
            {label}
          </Text>
        </>
      )}
    </TouchableOpacity>
  );
}

const styles = StyleSheet.create({
  button: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    paddingVertical: SPACING.md,
    paddingHorizontal: SPACING.lg,
    borderRadius: BORDER_RADIUS.lg,
    gap: SPACING.sm,
    ...SHADOWS.md,
  },
  buttonDisabled: {
    opacity: 0.5,
  },
  buttonText: {
    fontSize: FONT_SIZES.md,
    fontWeight: '600',
  },
});

