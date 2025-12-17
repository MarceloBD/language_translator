/**
 * Subscription plan card component
 */

import React from 'react';
import { View, Text, StyleSheet, TouchableOpacity } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { COLORS, SPACING, FONT_SIZES, BORDER_RADIUS, SHADOWS } from '@/constants/theme';

interface PlanCardProps {
  tier: 'free' | 'basic' | 'pro';
  name: string;
  monthlyPages: number;
  priceDisplay: string;
  features: string[];
  isCurrentPlan: boolean;
  isPopular?: boolean;
  onSelect: () => void;
  isLoading?: boolean;
}

export function PlanCard({
  tier,
  name,
  monthlyPages,
  priceDisplay,
  features,
  isCurrentPlan,
  isPopular = false,
  onSelect,
  isLoading = false,
}: PlanCardProps): React.JSX.Element {
  const isFree = tier === 'free';
  
  return (
    <View style={[
      styles.container,
      isPopular && styles.containerPopular,
      isCurrentPlan && styles.containerCurrent,
    ]}>
      {isPopular && (
        <View style={styles.popularBadge}>
          <Text style={styles.popularText}>Most Popular</Text>
        </View>
      )}
      
      {isCurrentPlan && (
        <View style={styles.currentBadge}>
          <Ionicons name="checkmark-circle" size={14} color={COLORS.success} />
          <Text style={styles.currentText}>Current Plan</Text>
        </View>
      )}
      
      <Text style={styles.name}>{name}</Text>
      
      <View style={styles.priceContainer}>
        <Text style={styles.price}>{priceDisplay}</Text>
        {!isFree && <Text style={styles.pricePeriod}>/month</Text>}
      </View>
      
      <View style={styles.quotaContainer}>
        <Ionicons name="layers" size={18} color={COLORS.accent.main} />
        <Text style={styles.quota}>{monthlyPages} pages/month</Text>
      </View>
      
      <View style={styles.features}>
        {features.map((feature, index) => (
          <View key={index} style={styles.featureItem}>
            <Ionicons name="checkmark" size={16} color={COLORS.success} />
            <Text style={styles.featureText}>{feature}</Text>
          </View>
        ))}
      </View>
      
      <TouchableOpacity
        style={[
          styles.button,
          isCurrentPlan && styles.buttonDisabled,
          isFree && !isCurrentPlan && styles.buttonSecondary,
        ]}
        onPress={onSelect}
        disabled={isCurrentPlan || isLoading}
        activeOpacity={0.7}
      >
        <Text style={[
          styles.buttonText,
          isFree && !isCurrentPlan && styles.buttonTextSecondary,
        ]}>
          {isCurrentPlan 
            ? 'Current Plan' 
            : isFree 
            ? 'Downgrade' 
            : 'Select Plan'}
        </Text>
      </TouchableOpacity>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    backgroundColor: COLORS.background.secondary,
    borderRadius: BORDER_RADIUS.xl,
    padding: SPACING.lg,
    borderWidth: 1,
    borderColor: COLORS.border.light,
    ...SHADOWS.md,
  },
  containerPopular: {
    borderColor: COLORS.accent.main,
    borderWidth: 2,
  },
  containerCurrent: {
    borderColor: COLORS.success,
    borderWidth: 2,
  },
  popularBadge: {
    position: 'absolute',
    top: -12,
    alignSelf: 'center',
    backgroundColor: COLORS.accent.main,
    paddingVertical: SPACING.xs,
    paddingHorizontal: SPACING.md,
    borderRadius: BORDER_RADIUS.full,
  },
  popularText: {
    color: COLORS.text.primary,
    fontSize: FONT_SIZES.xs,
    fontWeight: '700',
  },
  currentBadge: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: SPACING.xs,
    marginBottom: SPACING.sm,
  },
  currentText: {
    color: COLORS.success,
    fontSize: FONT_SIZES.xs,
    fontWeight: '600',
  },
  name: {
    color: COLORS.text.primary,
    fontSize: FONT_SIZES.xl,
    fontWeight: '700',
    marginBottom: SPACING.sm,
  },
  priceContainer: {
    flexDirection: 'row',
    alignItems: 'baseline',
    marginBottom: SPACING.md,
  },
  price: {
    color: COLORS.text.primary,
    fontSize: FONT_SIZES.xxxl,
    fontWeight: '700',
  },
  pricePeriod: {
    color: COLORS.text.muted,
    fontSize: FONT_SIZES.sm,
    marginLeft: SPACING.xs,
  },
  quotaContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: SPACING.sm,
    marginBottom: SPACING.md,
    paddingVertical: SPACING.sm,
    paddingHorizontal: SPACING.md,
    backgroundColor: COLORS.background.tertiary,
    borderRadius: BORDER_RADIUS.md,
  },
  quota: {
    color: COLORS.accent.main,
    fontSize: FONT_SIZES.md,
    fontWeight: '600',
  },
  features: {
    gap: SPACING.sm,
    marginBottom: SPACING.lg,
  },
  featureItem: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: SPACING.sm,
  },
  featureText: {
    color: COLORS.text.secondary,
    fontSize: FONT_SIZES.sm,
    flex: 1,
  },
  button: {
    backgroundColor: COLORS.accent.main,
    paddingVertical: SPACING.md,
    borderRadius: BORDER_RADIUS.md,
    alignItems: 'center',
  },
  buttonDisabled: {
    backgroundColor: COLORS.background.tertiary,
  },
  buttonSecondary: {
    backgroundColor: 'transparent',
    borderWidth: 1,
    borderColor: COLORS.border.main,
  },
  buttonText: {
    color: COLORS.text.primary,
    fontSize: FONT_SIZES.md,
    fontWeight: '600',
  },
  buttonTextSecondary: {
    color: COLORS.text.secondary,
  },
});

