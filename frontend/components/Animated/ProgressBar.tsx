/**
 * Animated progress bar
 */

import React, { useEffect } from 'react';
import { View, Text, StyleSheet } from 'react-native';
import Animated, {
  useSharedValue,
  useAnimatedStyle,
  withTiming,
} from 'react-native-reanimated';
import { useTheme } from '@/contexts/ThemeContext';

interface ProgressBarProps {
  progress: number; // 0-100
  message?: string;
  height?: number;
  showPercentage?: boolean;
}

export const ProgressBar = ({
  progress,
  message,
  height = 8,
  showPercentage = true,
}: ProgressBarProps) => {
  const { theme } = useTheme();
  const progressWidth = useSharedValue(0);

  useEffect(() => {
    progressWidth.value = withTiming(progress, { duration: 300 });
  }, [progress, progressWidth]);

  const animatedStyle = useAnimatedStyle(() => {
    return {
      width: `${progressWidth.value}%`,
    };
  });

  return (
    <View style={styles.container}>
      {message && (
        <Text style={[styles.message, { color: theme.colors.text }]}>
          {message}
        </Text>
      )}
      
      <View style={[styles.track, { height, backgroundColor: theme.colors.border }]}>
        <Animated.View
          style={[
            styles.fill,
            { backgroundColor: theme.colors.primary },
            animatedStyle,
          ]}
        />
      </View>
      
      {showPercentage && (
        <Text style={[styles.percentage, { color: theme.colors.textSecondary }]}>
          {Math.round(progress)}%
        </Text>
      )}
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    width: '100%',
    paddingVertical: 8,
  },
  message: {
    fontSize: 14,
    marginBottom: 8,
    textAlign: 'center',
  },
  track: {
    width: '100%',
    borderRadius: 4,
    overflow: 'hidden',
  },
  fill: {
    height: '100%',
    borderRadius: 4,
  },
  percentage: {
    fontSize: 12,
    marginTop: 4,
    textAlign: 'center',
  },
});

