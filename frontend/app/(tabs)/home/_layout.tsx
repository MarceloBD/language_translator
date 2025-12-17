/**
 * Home tab layout
 */

import React from 'react';
import { Stack } from 'expo-router';
import { COLORS } from '@/constants/theme';

export default function HomeLayout(): React.JSX.Element {
  return (
    <Stack
      screenOptions={{
        headerShown: false,
        contentStyle: {
          backgroundColor: COLORS.background.primary,
        },
      }}
    >
      <Stack.Screen name="index" />
    </Stack>
  );
}

