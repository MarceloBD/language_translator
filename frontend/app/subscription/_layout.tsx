/**
 * Subscription screens layout
 */

import React from 'react';
import { Stack } from 'expo-router';
import { COLORS } from '@/constants/theme';

export default function SubscriptionLayout(): React.JSX.Element {
  return (
    <Stack
      screenOptions={{
        headerStyle: {
          backgroundColor: COLORS.background.primary,
        },
        headerTintColor: COLORS.text.primary,
        contentStyle: {
          backgroundColor: COLORS.background.primary,
        },
      }}
    >
      <Stack.Screen name="plans" />
      <Stack.Screen name="success" />
    </Stack>
  );
}

