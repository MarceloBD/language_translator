/**
 * Component showing remaining credits and usage
 */

import React from 'react';
import { View, Text, StyleSheet, TouchableOpacity } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { useRouter } from 'expo-router';
import { COLORS, SPACING, FONT_SIZES, BORDER_RADIUS } from '@/constants/theme';

interface UsageIndicatorProps {
  totalAvailable: number;
  monthlyQuota: number;
  monthlyUsed: number;
  bonusCredits: number;
  tier: string;
  compact?: boolean;
}

export function UsageIndicator({
  totalAvailable,
  monthlyQuota,
  monthlyUsed,
  bonusCredits,
  tier,
  compact = false,
}: UsageIndicatorProps): React.JSX.Element {
  const router = useRouter();
  
  const monthlyRemaining = Math.max(0, monthlyQuota - monthlyUsed);
  const usagePercentage = monthlyQuota > 0 ? (monthlyUsed / monthlyQuota) * 100 : 0;
  
  const isLow = totalAvailable <= 3;
  const isEmpty = totalAvailable === 0;
  
  const statusColor = isEmpty 
    ? COLORS.error 
    : isLow 
    ? COLORS.warning 
    : COLORS.success;

  if (compact) {
    return (
      <TouchableOpacity 
        style={styles.compactContainer}
        onPress={() => router.push('/(tabs)/account')}
        activeOpacity={0.7}
      >
        <Ionicons 
          name={isEmpty ? 'alert-circle' : 'layers'} 
          size={16} 
          color={statusColor} 
        />
        <Text style={[styles.compactText, { color: statusColor }]}>
          {totalAvailable} pages
        </Text>
      </TouchableOpacity>
    );
  }

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <View style={styles.titleRow}>
          <Ionicons name="layers" size={20} color={COLORS.accent.main} />
          <Text style={styles.title}>Credits</Text>
        </View>
        <TouchableOpacity
          style={styles.upgradeButton}
          onPress={() => router.push('/subscription/plans')}
          activeOpacity={0.7}
        >
          <Text style={styles.upgradeText}>
            {tier === 'free' ? 'Upgrade' : 'Manage'}
          </Text>
          <Ionicons name="chevron-forward" size={14} color={COLORS.accent.main} />
        </TouchableOpacity>
      </View>

      {/* Progress bar */}
      <View style={styles.progressContainer}>
        <View style={styles.progressBar}>
          <View 
            style={[
              styles.progressFill, 
              { 
                width: `${Math.min(100, usagePercentage)}%`,
                backgroundColor: statusColor,
              }
            ]} 
          />
        </View>
        <Text style={styles.progressText}>
          {monthlyUsed} / {monthlyQuota} monthly
        </Text>
      </View>

      {/* Stats */}
      <View style={styles.stats}>
        <View style={styles.statItem}>
          <Text style={[styles.statValue, { color: statusColor }]}>
            {totalAvailable}
          </Text>
          <Text style={styles.statLabel}>Available</Text>
        </View>
        
        <View style={styles.statDivider} />
        
        <View style={styles.statItem}>
          <Text style={styles.statValue}>{monthlyRemaining}</Text>
          <Text style={styles.statLabel}>Monthly</Text>
        </View>
        
        <View style={styles.statDivider} />
        
        <View style={styles.statItem}>
          <Text style={styles.statValue}>{bonusCredits}</Text>
          <Text style={styles.statLabel}>Bonus</Text>
        </View>
      </View>

      {isEmpty && (
        <TouchableOpacity
          style={styles.warningBanner}
          onPress={() => router.push('/subscription/plans')}
          activeOpacity={0.7}
        >
          <Ionicons name="alert-circle" size={18} color={COLORS.error} />
          <Text style={styles.warningText}>
            No credits remaining. Upgrade to continue.
          </Text>
        </TouchableOpacity>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    backgroundColor: COLORS.background.secondary,
    borderRadius: BORDER_RADIUS.lg,
    padding: SPACING.md,
    gap: SPACING.md,
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  titleRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: SPACING.sm,
  },
  title: {
    color: COLORS.text.primary,
    fontSize: FONT_SIZES.md,
    fontWeight: '600',
  },
  upgradeButton: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 2,
  },
  upgradeText: {
    color: COLORS.accent.main,
    fontSize: FONT_SIZES.sm,
    fontWeight: '500',
  },
  progressContainer: {
    gap: SPACING.xs,
  },
  progressBar: {
    height: 6,
    backgroundColor: COLORS.background.tertiary,
    borderRadius: BORDER_RADIUS.full,
    overflow: 'hidden',
  },
  progressFill: {
    height: '100%',
    borderRadius: BORDER_RADIUS.full,
  },
  progressText: {
    color: COLORS.text.muted,
    fontSize: FONT_SIZES.xs,
    textAlign: 'right',
  },
  stats: {
    flexDirection: 'row',
    justifyContent: 'space-around',
    alignItems: 'center',
  },
  statItem: {
    alignItems: 'center',
    flex: 1,
  },
  statValue: {
    color: COLORS.text.primary,
    fontSize: FONT_SIZES.xl,
    fontWeight: '700',
  },
  statLabel: {
    color: COLORS.text.muted,
    fontSize: FONT_SIZES.xs,
    marginTop: 2,
  },
  statDivider: {
    width: 1,
    height: 30,
    backgroundColor: COLORS.border.light,
  },
  warningBanner: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: SPACING.sm,
    backgroundColor: COLORS.error + '20',
    padding: SPACING.sm,
    borderRadius: BORDER_RADIUS.md,
  },
  warningText: {
    color: COLORS.error,
    fontSize: FONT_SIZES.sm,
    flex: 1,
  },
  compactContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: SPACING.xs,
    backgroundColor: COLORS.background.secondary,
    paddingVertical: SPACING.xs,
    paddingHorizontal: SPACING.sm,
    borderRadius: BORDER_RADIUS.md,
  },
  compactText: {
    fontSize: FONT_SIZES.sm,
    fontWeight: '500',
  },
});

