/**
 * Account screen - Profile and settings
 * PERFORMANCE OPTIMIZED: Memoized callbacks, optimized image
 */

import React, { useEffect, useState, useCallback, useMemo } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  TouchableOpacity,
  Alert,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useRouter } from 'expo-router';
import { Ionicons } from '@expo/vector-icons';
import * as WebBrowser from 'expo-web-browser';
import { COLORS, SPACING, FONT_SIZES, BORDER_RADIUS, SHADOWS } from '@/constants/theme';
import { useAuthStore, useSubscriptionStore } from '@/store';
import { UsageIndicator } from '@/components';
import { OptimizedImage } from '@/components/OptimizedImage';
import { getCustomerPortal, getUsageStats, UsageStats } from '@/services/subscription';

export default function AccountScreen(): React.JSX.Element {
  const router = useRouter();
  const { user, signOut } = useAuthStore();
  const { subscription, balance, loadSubscription } = useSubscriptionStore();
  const [usageStats, setUsageStats] = useState<UsageStats | null>(null);

  // PERFORMANCE: Memoize loadUsageStats
  const loadUsageStats = useCallback(async () => {
    try {
      const stats = await getUsageStats();
      setUsageStats(stats);
    } catch (error) {
      if (__DEV__) {
        console.error('Failed to load usage stats:', error);
      }
    }
  }, []);

  useEffect(() => {
    loadSubscription();
    loadUsageStats();
  }, [loadSubscription, loadUsageStats]);

  // PERFORMANCE: Memoize callbacks
  const handleManageSubscription = useCallback(async () => {
    try {
      const { portal_url } = await getCustomerPortal();
      await WebBrowser.openBrowserAsync(portal_url);
      // Refresh subscription data after returning
      loadSubscription();
    } catch (error) {
      Alert.alert('Error', 'Failed to open subscription management');
    }
  }, [loadSubscription]);

  const handleSignOut = useCallback(() => {
    Alert.alert(
      'Sign Out',
      'Are you sure you want to sign out?',
      [
        { text: 'Cancel', style: 'cancel' },
        {
          text: 'Sign Out',
          style: 'destructive',
          onPress: async () => {
            await signOut();
            router.replace('/(auth)/login');
          },
        },
      ]
    );
  }, [router, signOut]);

  // PERFORMANCE: Memoize tier display name
  const getTierDisplayName = useMemo(() => (tier: string): string => {
    const names: Record<string, string> = {
      free: 'Free Plan',
      basic: 'Basic Plan',
      pro: 'Pro Plan',
    };
    return names[tier] || tier;
  }, []);

  return (
    <SafeAreaView style={styles.container} edges={['bottom']}>
      <ScrollView
        contentContainerStyle={styles.content}
        showsVerticalScrollIndicator={false}
      >
        {/* Profile Section */}
        <View style={styles.profileSection}>
          {user?.user_metadata?.avatar_url ? (
            <OptimizedImage
              source={user.user_metadata.avatar_url}
              style={styles.avatar}
              priority="high"
            />
          ) : (
            <View style={styles.avatarPlaceholder}>
              <Ionicons name="person" size={40} color={COLORS.text.muted} />
            </View>
          )}
          <Text style={styles.userName}>
            {user?.user_metadata?.full_name || user?.email || 'User'}
          </Text>
          <Text style={styles.userEmail}>{user?.email}</Text>
          
          {subscription && (
            <View style={styles.tierBadge}>
              <Text style={styles.tierText}>
                {getTierDisplayName(subscription.tier)}
              </Text>
            </View>
          )}
        </View>

        {/* Usage Indicator */}
        {balance && subscription && (
          <View style={styles.section}>
            <UsageIndicator
              totalAvailable={balance.total_available}
              monthlyQuota={balance.monthly_quota}
              monthlyUsed={balance.monthly_used}
              bonusCredits={balance.bonus_credits}
              tier={subscription.tier}
            />
          </View>
        )}

        {/* Stats */}
        {usageStats && (
          <View style={styles.section}>
            <Text style={styles.sectionTitle}>Statistics</Text>
            <View style={styles.statsGrid}>
              <View style={styles.statCard}>
                <Text style={styles.statValue}>{usageStats.total_translations}</Text>
                <Text style={styles.statLabel}>Total Translations</Text>
              </View>
              <View style={styles.statCard}>
                <Text style={styles.statValue}>{usageStats.total_pages_lifetime}</Text>
                <Text style={styles.statLabel}>Pages Processed</Text>
              </View>
            </View>
          </View>
        )}

        {/* Menu Items */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Subscription</Text>
          
          <MenuItem
            icon="rocket"
            title="Upgrade Plan"
            subtitle="Get more pages and features"
            onPress={() => router.push('/subscription/plans')}
          />
          
          {subscription?.tier !== 'free' && (
            <MenuItem
              icon="card"
              title="Manage Billing"
              subtitle="View invoices and payment methods"
              onPress={handleManageSubscription}
            />
          )}
          
          <MenuItem
            icon="layers"
            title="Buy More Credits"
            subtitle="Get additional pages as needed"
            onPress={() => router.push('/subscription/plans')}
          />
        </View>

        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Support</Text>
          
          <MenuItem
            icon="help-circle"
            title="Help Center"
            onPress={() => WebBrowser.openBrowserAsync('https://help.example.com')}
          />
          
          <MenuItem
            icon="mail"
            title="Contact Support"
            onPress={() => WebBrowser.openBrowserAsync('mailto:support@example.com')}
          />
          
          <MenuItem
            icon="document-text"
            title="Terms of Service"
            onPress={() => WebBrowser.openBrowserAsync('https://example.com/terms')}
          />
          
          <MenuItem
            icon="shield-checkmark"
            title="Privacy Policy"
            onPress={() => WebBrowser.openBrowserAsync('https://example.com/privacy')}
          />
        </View>

        {/* Sign Out */}
        <TouchableOpacity
          style={styles.signOutButton}
          onPress={handleSignOut}
          activeOpacity={0.7}
        >
          <Ionicons name="log-out" size={20} color={COLORS.error} />
          <Text style={styles.signOutText}>Sign Out</Text>
        </TouchableOpacity>

        {/* Version */}
        <Text style={styles.version}>Version 2.0.0</Text>
      </ScrollView>
    </SafeAreaView>
  );
}

interface MenuItemProps {
  icon: keyof typeof Ionicons.glyphMap;
  title: string;
  subtitle?: string;
  onPress: () => void;
}

function MenuItem({ icon, title, subtitle, onPress }: MenuItemProps): React.JSX.Element {
  return (
    <TouchableOpacity
      style={styles.menuItem}
      onPress={onPress}
      activeOpacity={0.7}
    >
      <View style={styles.menuIconContainer}>
        <Ionicons name={icon} size={20} color={COLORS.accent.main} />
      </View>
      <View style={styles.menuContent}>
        <Text style={styles.menuTitle}>{title}</Text>
        {subtitle && <Text style={styles.menuSubtitle}>{subtitle}</Text>}
      </View>
      <Ionicons name="chevron-forward" size={20} color={COLORS.text.muted} />
    </TouchableOpacity>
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
  profileSection: {
    alignItems: 'center',
    paddingVertical: SPACING.lg,
    marginBottom: SPACING.md,
  },
  avatar: {
    width: 80,
    height: 80,
    borderRadius: 40,
    marginBottom: SPACING.md,
  },
  avatarPlaceholder: {
    width: 80,
    height: 80,
    borderRadius: 40,
    backgroundColor: COLORS.background.secondary,
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: SPACING.md,
  },
  userName: {
    color: COLORS.text.primary,
    fontSize: FONT_SIZES.xl,
    fontWeight: '700',
    marginBottom: SPACING.xs,
  },
  userEmail: {
    color: COLORS.text.secondary,
    fontSize: FONT_SIZES.sm,
    marginBottom: SPACING.sm,
  },
  tierBadge: {
    backgroundColor: COLORS.accent.main + '20',
    paddingVertical: SPACING.xs,
    paddingHorizontal: SPACING.md,
    borderRadius: BORDER_RADIUS.full,
  },
  tierText: {
    color: COLORS.accent.main,
    fontSize: FONT_SIZES.sm,
    fontWeight: '600',
  },
  section: {
    marginBottom: SPACING.lg,
  },
  sectionTitle: {
    color: COLORS.text.secondary,
    fontSize: FONT_SIZES.sm,
    fontWeight: '600',
    textTransform: 'uppercase',
    letterSpacing: 1,
    marginBottom: SPACING.sm,
    marginLeft: SPACING.sm,
  },
  statsGrid: {
    flexDirection: 'row',
    gap: SPACING.sm,
  },
  statCard: {
    flex: 1,
    backgroundColor: COLORS.background.secondary,
    padding: SPACING.md,
    borderRadius: BORDER_RADIUS.lg,
    alignItems: 'center',
  },
  statValue: {
    color: COLORS.text.primary,
    fontSize: FONT_SIZES.xxl,
    fontWeight: '700',
  },
  statLabel: {
    color: COLORS.text.muted,
    fontSize: FONT_SIZES.xs,
    marginTop: SPACING.xs,
  },
  menuItem: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: COLORS.background.secondary,
    padding: SPACING.md,
    borderRadius: BORDER_RADIUS.lg,
    marginBottom: SPACING.sm,
  },
  menuIconContainer: {
    width: 36,
    height: 36,
    borderRadius: BORDER_RADIUS.md,
    backgroundColor: COLORS.background.tertiary,
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: SPACING.md,
  },
  menuContent: {
    flex: 1,
  },
  menuTitle: {
    color: COLORS.text.primary,
    fontSize: FONT_SIZES.md,
    fontWeight: '500',
  },
  menuSubtitle: {
    color: COLORS.text.muted,
    fontSize: FONT_SIZES.xs,
    marginTop: 2,
  },
  signOutButton: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    gap: SPACING.sm,
    paddingVertical: SPACING.md,
    marginTop: SPACING.md,
  },
  signOutText: {
    color: COLORS.error,
    fontSize: FONT_SIZES.md,
    fontWeight: '600',
  },
  version: {
    color: COLORS.text.muted,
    fontSize: FONT_SIZES.xs,
    textAlign: 'center',
    marginTop: SPACING.md,
  },
});

