/**
 * Hook for easy haptic feedback
 */

import * as Haptics from 'expo-haptics';

export const useHaptics = () => {
  const success = async () => {
    await Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success);
  };

  const error = async () => {
    await Haptics.notificationAsync(Haptics.NotificationFeedbackType.Error);
  };

  const warning = async () => {
    await Haptics.notificationAsync(Haptics.NotificationFeedbackType.Warning);
  };

  const light = async () => {
    await Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Light);
  };

  const medium = async () => {
    await Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Medium);
  };

  const heavy = async () => {
    await Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Heavy);
  };

  const selection = async () => {
    await Haptics.selectionAsync();
  };

  return {
    success,
    error,
    warning,
    light,
    medium,
    heavy,
    selection,
  };
};

