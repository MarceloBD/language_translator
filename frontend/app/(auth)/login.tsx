/**
 * Login screen with OAuth options
 */

import React, { useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  SafeAreaView,
  Image,
  Alert,
} from 'react-native';
import { useRouter } from 'expo-router';
import { Ionicons } from '@expo/vector-icons';
import { COLORS, SPACING, FONT_SIZES, BORDER_RADIUS } from '@/constants/theme';
import { useAuthStore } from '@/store/authStore';
import { AuthButton } from '@/components/AuthButton';

export default function LoginScreen(): React.JSX.Element {
  const router = useRouter();
  
  const {
    isAuthenticated,
    isLoading,
    error,
    signInWithGoogle,
    signInWithApple,
    clearError,
  } = useAuthStore();

  // Redirect if already authenticated
  useEffect(() => {
    if (isAuthenticated) {
      router.replace('/(tabs)/home');
    }
  }, [isAuthenticated, router]);

  // Show error alert
  useEffect(() => {
    if (error) {
      Alert.alert('Sign In Failed', error, [
        { text: 'OK', onPress: clearError }
      ]);
    }
  }, [error, clearError]);

  const handleGoogleSignIn = async () => {
    await signInWithGoogle();
  };

  const handleAppleSignIn = async () => {
    await signInWithApple();
  };

  return (
    <SafeAreaView style={styles.container}>
      <View style={styles.content}>
        {/* Logo and Title */}
        <View style={styles.header}>
          <View style={styles.logoContainer}>
            <Ionicons name="scan" size={64} color={COLORS.accent.main} />
          </View>
          <Text style={styles.title}>OCR Translation</Text>
          <Text style={styles.subtitle}>
            Extract and translate text from images with AI-powered accuracy
          </Text>
        </View>

        {/* Features */}
        <View style={styles.features}>
          <FeatureItem icon="camera" text="Take photos or upload images" />
          <FeatureItem icon="language" text="Translate to 30+ languages" />
          <FeatureItem icon="finger-print" text="Tap words for definitions" />
        </View>

        {/* Auth Buttons */}
        <View style={styles.authSection}>
          <AuthButton
            provider="google"
            onPress={handleGoogleSignIn}
            isLoading={isLoading}
          />
          
          <AuthButton
            provider="apple"
            onPress={handleAppleSignIn}
            isLoading={isLoading}
          />
        </View>

        {/* Terms */}
        <Text style={styles.terms}>
          By continuing, you agree to our{' '}
          <Text style={styles.link}>Terms of Service</Text>
          {' '}and{' '}
          <Text style={styles.link}>Privacy Policy</Text>
        </Text>
      </View>
    </SafeAreaView>
  );
}

interface FeatureItemProps {
  icon: keyof typeof Ionicons.glyphMap;
  text: string;
}

function FeatureItem({ icon, text }: FeatureItemProps): React.JSX.Element {
  return (
    <View style={styles.featureItem}>
      <View style={styles.featureIcon}>
        <Ionicons name={icon} size={20} color={COLORS.accent.main} />
      </View>
      <Text style={styles.featureText}>{text}</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: COLORS.background.primary,
  },
  content: {
    flex: 1,
    paddingHorizontal: SPACING.lg,
    justifyContent: 'center',
  },
  header: {
    alignItems: 'center',
    marginBottom: SPACING.xl,
  },
  logoContainer: {
    width: 120,
    height: 120,
    borderRadius: BORDER_RADIUS.full,
    backgroundColor: COLORS.background.secondary,
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: SPACING.lg,
  },
  title: {
    color: COLORS.text.primary,
    fontSize: FONT_SIZES.xxxl,
    fontWeight: '700',
    marginBottom: SPACING.sm,
  },
  subtitle: {
    color: COLORS.text.secondary,
    fontSize: FONT_SIZES.md,
    textAlign: 'center',
    lineHeight: 24,
    paddingHorizontal: SPACING.lg,
  },
  features: {
    marginBottom: SPACING.xl,
    gap: SPACING.md,
  },
  featureItem: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: SPACING.md,
    paddingHorizontal: SPACING.md,
  },
  featureIcon: {
    width: 40,
    height: 40,
    borderRadius: BORDER_RADIUS.md,
    backgroundColor: COLORS.background.secondary,
    justifyContent: 'center',
    alignItems: 'center',
  },
  featureText: {
    color: COLORS.text.primary,
    fontSize: FONT_SIZES.md,
    flex: 1,
  },
  authSection: {
    gap: SPACING.md,
    marginBottom: SPACING.xl,
  },
  terms: {
    color: COLORS.text.muted,
    fontSize: FONT_SIZES.xs,
    textAlign: 'center',
    lineHeight: 18,
  },
  link: {
    color: COLORS.accent.main,
    textDecorationLine: 'underline',
  },
});

