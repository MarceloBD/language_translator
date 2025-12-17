/**
 * Payment success screen
 */

import React, { useEffect } from 'react';
import { View, Text, StyleSheet, TouchableOpacity } from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useRouter, Stack, useLocalSearchParams } from 'expo-router';
import { Ionicons } from '@expo/vector-icons';
import { COLORS, SPACING, FONT_SIZES, BORDER_RADIUS } from '@/constants/theme';
import { useSubscriptionStore } from '@/store';

export default function SuccessScreen(): React.JSX.Element {
  const router = useRouter();
  const params = useLocalSearchParams();
  const { loadSubscription } = useSubscriptionStore();

  // Refresh subscription data on success
  useEffect(() => {
    loadSubscription();
  }, [loadSubscription]);

  const handleContinue = () => {
    router.replace('/(tabs)/home');
  };

  return (
    <>
      <Stack.Screen
        options={{
          title: 'Success',
          headerShown: true,
          headerStyle: { backgroundColor: COLORS.background.primary },
          headerTintColor: COLORS.text.primary,
          headerBackVisible: false,
        }}
      />
      <SafeAreaView style={styles.container} edges={['bottom']}>
        <View style={styles.content}>
          <View style={styles.iconContainer}>
            <Ionicons name="checkmark-circle" size={80} color={COLORS.success} />
          </View>
          
          <Text style={styles.title}>Payment Successful!</Text>
          <Text style={styles.subtitle}>
            Your account has been updated. You can now enjoy your new plan benefits.
          </Text>

          <View style={styles.infoBox}>
            <Ionicons name="information-circle" size={20} color={COLORS.accent.main} />
            <Text style={styles.infoText}>
              Your credits have been added to your account and are ready to use.
            </Text>
          </View>

          <TouchableOpacity
            style={styles.button}
            onPress={handleContinue}
            activeOpacity={0.7}
          >
            <Text style={styles.buttonText}>Start Translating</Text>
            <Ionicons name="arrow-forward" size={20} color={COLORS.text.primary} />
          </TouchableOpacity>
        </View>
      </SafeAreaView>
    </>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: COLORS.background.primary,
  },
  content: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    padding: SPACING.xl,
  },
  iconContainer: {
    marginBottom: SPACING.lg,
  },
  title: {
    color: COLORS.text.primary,
    fontSize: FONT_SIZES.xxl,
    fontWeight: '700',
    textAlign: 'center',
    marginBottom: SPACING.sm,
  },
  subtitle: {
    color: COLORS.text.secondary,
    fontSize: FONT_SIZES.md,
    textAlign: 'center',
    lineHeight: 24,
    marginBottom: SPACING.xl,
  },
  infoBox: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    backgroundColor: COLORS.background.secondary,
    padding: SPACING.md,
    borderRadius: BORDER_RADIUS.lg,
    gap: SPACING.sm,
    marginBottom: SPACING.xl,
  },
  infoText: {
    color: COLORS.text.secondary,
    fontSize: FONT_SIZES.sm,
    flex: 1,
    lineHeight: 20,
  },
  button: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    gap: SPACING.sm,
    backgroundColor: COLORS.accent.main,
    paddingVertical: SPACING.md,
    paddingHorizontal: SPACING.xl,
    borderRadius: BORDER_RADIUS.lg,
  },
  buttonText: {
    color: COLORS.text.primary,
    fontSize: FONT_SIZES.md,
    fontWeight: '600',
  },
});

