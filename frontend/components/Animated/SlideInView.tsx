/**
 * Animated SlideIn component using Reanimated
 */

import React, { useEffect } from 'react';
import { ViewProps } from 'react-native';
import Animated, {
  useSharedValue,
  useAnimatedStyle,
  withSpring,
} from 'react-native-reanimated';

interface SlideInViewProps extends ViewProps {
  children: React.ReactNode;
  direction?: 'left' | 'right' | 'up' | 'down';
  duration?: number;
  delay?: number;
}

export const SlideInView = ({
  children,
  direction = 'up',
  duration = 500,
  delay = 0,
  style,
  ...props
}: SlideInViewProps) => {
  const translateX = useSharedValue(direction === 'left' ? -100 : direction === 'right' ? 100 : 0);
  const translateY = useSharedValue(direction === 'up' ? 100 : direction === 'down' ? -100 : 0);
  const opacity = useSharedValue(0);

  useEffect(() => {
    const timer = setTimeout(() => {
      translateX.value = withSpring(0, { damping: 15, stiffness: 90 });
      translateY.value = withSpring(0, { damping: 15, stiffness: 90 });
      opacity.value = withSpring(1);
    }, delay);

    return () => clearTimeout(timer);
  }, [delay, translateX, translateY, opacity]);

  const animatedStyle = useAnimatedStyle(() => {
    return {
      transform: [
        { translateX: translateX.value },
        { translateY: translateY.value },
      ],
      opacity: opacity.value,
    };
  });

  return (
    <Animated.View style={[style, animatedStyle]} {...props}>
      {children}
    </Animated.View>
  );
};

