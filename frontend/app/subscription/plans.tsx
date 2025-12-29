/**
 * Subscription plans screen
 * PERFORMANCE OPTIMIZED: Memoized callbacks, optimized renders
 */

import React, { useEffect, useState, useCallback, useMemo } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  ActivityIndicator,
  Alert,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useRouter, Stack } from 'expo-router';
import * as WebBrowser from 'expo-web-browser';
import { COLORS, SPACING, FONT_SIZES } from '@/constants/theme';
import { useSubscriptionStore } from '@/store';
import { PlanCard } from '@/components';
import { getCreditPacks, CreditPack } from '@/services/subscription';

export default function PlansScreen(): React.JSX.Element {
  const router = useRouter();
  const {
    subscription,
    plans,
    loadPlans,
    initiateSubscriptionCheckout,
    initiateCreditPurchase,
    isLoading,
    error,
  } = useSubscriptionStore();

  const [creditPacks, setCreditPacks] = useState<CreditPack[]>([]);

  // PERFORMANCE: Memoize loadCreditPacks
  const loadCreditPacks = useCallback(async () => {
    try {
      const packs = await getCreditPacks();
      setCreditPacks(packs);
    } catch (error) {
      if (__DEV__) {
        console.error('Failed to load credit packs:', error);
      }
    }
  }, []);

  useEffect(() => {
    loadPlans();
    loadCreditPacks();
  }, [loadPlans, loadCreditPacks]);

  // PERFORMANCE: Memoize callbacks
  const handleSelectPlan = useCallback(async (tier: 'free' | 'basic' | 'pro') => {
    if (tier === 'free') {
      Alert.alert(
        'Downgrade to Free',
        'To downgrade to the free plan, please cancel your subscription from the billing portal.',
        [{ text: 'OK' }]
      );
      return;
    }

    const checkoutUrl = await initiateSubscriptionCheckout(tier);
    if (checkoutUrl) {
      await WebBrowser.openBrowserAsync(checkoutUrl);
      // Refresh after returning
      router.back();
    }
  }, [initiateSubscriptionCheckout, router]);

  const handleBuyCredits = useCallback(async (packId: string) => {
    const checkoutUrl = await initiateCreditPurchase(packId);
    if (checkoutUrl) {
      await WebBrowser.openBrowserAsync(checkoutUrl);
      // Refresh after returning
      router.back();
    }
  }, [initiateCreditPurchase, router]);

  useEffect(() => {
    if (error) {
      Alert.alert('Error', error);
    }
  }, [error]);

  return (
    <>
      <Stack.Screen
        options={{
          title: 'Plans & Pricing',
          headerShown: true,
          headerStyle: { backgroundColor: COLORS.background.primary },
          headerTintColor: COLORS.text.primary,
        }}
      />
      <SafeAreaView style={styles.container} edges={['bottom']}>
        <ScrollView
          contentContainerStyle={styles.content}
          showsVerticalScrollIndicator={false}
        >
          <Text style={styles.title}>Choose Your Plan</Text>
          <Text style={styles.subtitle}>
            Select the plan that best fits your needs
          </Text>

          {isLoading && !plans.length ? (
            <ActivityIndicator size="large" color={COLORS.accent.main} />
          ) : (
            <View style={styles.plansContainer}>
              {plans.map((plan) => (
                <PlanCard
                  key={plan.tier}
                  tier={plan.tier}
                  name={plan.name}
                  monthlyPages={plan.monthly_pages}
                  priceDisplay={plan.price_display}
                  features={plan.features}
                  isCurrentPlan={subscription?.tier === plan.tier}
                  isPopular={plan.tier === 'basic'}
                  onSelect={() => handleSelectPlan(plan.tier)}
                  isLoading={isLoading}
                />
              ))}
            </View>
          )}

          {/* Credit Packs Section */}
          <View style={styles.creditPacksSection}>
            <Text style={styles.sectionTitle}>Need More Credits?</Text>
            <Text style={styles.sectionSubtitle}>
              Buy additional pages without changing your plan
            </Text>

            <View style={styles.creditPacksGrid}>
              {creditPacks.map((pack) => (
                <View key={pack.pack_id} style={styles.creditPackCard}>
                  <Text style={styles.creditPackName}>{pack.name}</Text>
                  <Text style={styles.creditPackPages}>{pack.pages} pages</Text>
                  <Text style={styles.creditPackPrice}>{pack.price_display}</Text>
                  <View
                    style={styles.creditPackButton}
                    onTouchEnd={() => handleBuyCredits(pack.pack_id)}
                  >
                    <Text style={styles.creditPackButtonText}>Purchase</Text>
                  </View>
                </View>
              ))}
            </View>
          </View>
        </ScrollView>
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
    padding: SPACING.md,
    paddingBottom: SPACING.xxl,
  },
  title: {
    color: COLORS.text.primary,
    fontSize: FONT_SIZES.xxl,
    fontWeight: '700',
    textAlign: 'center',
    marginBottom: SPACING.xs,
  },
  subtitle: {
    color: COLORS.text.secondary,
    fontSize: FONT_SIZES.md,
    textAlign: 'center',
    marginBottom: SPACING.xl,
  },
  plansContainer: {
    gap: SPACING.md,
  },
  creditPacksSection: {
    marginTop: SPACING.xxl,
  },
  sectionTitle: {
    color: COLORS.text.primary,
    fontSize: FONT_SIZES.lg,
    fontWeight: '700',
    textAlign: 'center',
    marginBottom: SPACING.xs,
  },
  sectionSubtitle: {
    color: COLORS.text.secondary,
    fontSize: FONT_SIZES.sm,
    textAlign: 'center',
    marginBottom: SPACING.lg,
  },
  creditPacksGrid: {
    flexDirection: 'row',
    gap: SPACING.md,
  },
  creditPackCard: {
    flex: 1,
    backgroundColor: COLORS.background.secondary,
    borderRadius: 16,
    padding: SPACING.md,
    alignItems: 'center',
  },
  creditPackName: {
    color: COLORS.text.primary,
    fontSize: FONT_SIZES.md,
    fontWeight: '600',
    marginBottom: SPACING.xs,
  },
  creditPackPages: {
    color: COLORS.accent.main,
    fontSize: FONT_SIZES.xl,
    fontWeight: '700',
    marginBottom: SPACING.xs,
  },
  creditPackPrice: {
    color: COLORS.text.secondary,
    fontSize: FONT_SIZES.md,
    marginBottom: SPACING.md,
  },
  creditPackButton: {
    backgroundColor: COLORS.accent.main,
    paddingVertical: SPACING.sm,
    paddingHorizontal: SPACING.lg,
    borderRadius: 8,
  },
  creditPackButtonText: {
    color: COLORS.text.primary,
    fontSize: FONT_SIZES.sm,
    fontWeight: '600',
  },
});

