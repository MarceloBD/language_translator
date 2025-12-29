/**
 * Optimized Image component with caching and lazy loading
 * Uses expo-image for superior performance
 */

import React, { memo } from 'react';
import { Image, ImageProps } from 'expo-image';
import { StyleSheet, View, ActivityIndicator } from 'react-native';
import { shallowEqual } from '@/utils/performance';

interface OptimizedImageProps extends Omit<ImageProps, 'source'> {
  source: string | { uri: string };
  placeholder?: string;
  showLoading?: boolean;
  priority?: 'low' | 'normal' | 'high';
}

const OptimizedImageComponent = ({
  source,
  placeholder,
  showLoading = true,
  priority = 'normal',
  style,
  ...props
}: OptimizedImageProps) => {
  const sourceUri = typeof source === 'string' ? source : source.uri;

  return (
    <Image
      source={{ uri: sourceUri }}
      placeholder={placeholder}
      style={style}
      // PERFORMANCE: Optimal caching strategy
      cachePolicy="memory-disk"
      priority={priority}
      contentFit="cover"
      transition={200}
      // Show loading indicator
      {...(showLoading && {
        placeholderContentFit: 'cover',
      })}
      {...props}
    />
  );
};

// PERFORMANCE: Memoize component to prevent unnecessary re-renders
export const OptimizedImage = memo(OptimizedImageComponent, shallowEqual);

const styles = StyleSheet.create({
  loadingContainer: {
    ...StyleSheet.absoluteFillObject,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: '#f0f0f0',
  },
});

