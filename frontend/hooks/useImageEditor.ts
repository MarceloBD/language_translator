/**
 * Hook for image editing (crop, rotate, resize)
 */

import { useState } from 'react';
import * as ImageManipulator from 'expo-image-manipulator';
import * as Haptics from 'expo-haptics';

export const useImageEditor = () => {
  const [isProcessing, setIsProcessing] = useState(false);

  /**
   * Crop image
   */
  const cropImage = async (
    uri: string,
    cropArea: { originX: number; originY: number; width: number; height: number }
  ): Promise<string | null> => {
    try {
      setIsProcessing(true);
      
      const result = await ImageManipulator.manipulateAsync(
        uri,
        [{ crop: cropArea }],
        { compress: 0.9, format: ImageManipulator.SaveFormat.JPEG }
      );

      await Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success);
      return result.uri;
    } catch (error) {
      console.error('Error cropping image:', error);
      await Haptics.notificationAsync(Haptics.NotificationFeedbackType.Error);
      return null;
    } finally {
      setIsProcessing(false);
    }
  };

  /**
   * Rotate image
   */
  const rotateImage = async (uri: string, degrees: 90 | 180 | 270): Promise<string | null> => {
    try {
      setIsProcessing(true);
      
      const result = await ImageManipulator.manipulateAsync(
        uri,
        [{ rotate: degrees }],
        { compress: 0.9, format: ImageManipulator.SaveFormat.JPEG }
      );

      await Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success);
      return result.uri;
    } catch (error) {
      console.error('Error rotating image:', error);
      await Haptics.notificationAsync(Haptics.NotificationFeedbackType.Error);
      return null;
    } finally {
      setIsProcessing(false);
    }
  };

  /**
   * Resize image
   */
  const resizeImage = async (
    uri: string,
    width?: number,
    height?: number
  ): Promise<string | null> => {
    try {
      setIsProcessing(true);
      
      const result = await ImageManipulator.manipulateAsync(
        uri,
        [{ resize: { width, height } }],
        { compress: 0.9, format: ImageManipulator.SaveFormat.JPEG }
      );

      await Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success);
      return result.uri;
    } catch (error) {
      console.error('Error resizing image:', error);
      await Haptics.notificationAsync(Haptics.NotificationFeedbackType.Error);
      return null;
    } finally {
      setIsProcessing(false);
    }
  };

  /**
   * Flip image
   */
  const flipImage = async (uri: string, direction: 'horizontal' | 'vertical'): Promise<string | null> => {
    try {
      setIsProcessing(true);
      
      const flip = direction === 'horizontal'
        ? ImageManipulator.FlipType.Horizontal
        : ImageManipulator.FlipType.Vertical;
      
      const result = await ImageManipulator.manipulateAsync(
        uri,
        [{ flip }],
        { compress: 0.9, format: ImageManipulator.SaveFormat.JPEG }
      );

      await Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success);
      return result.uri;
    } catch (error) {
      console.error('Error flipping image:', error);
      await Haptics.notificationAsync(Haptics.NotificationFeedbackType.Error);
      return null;
    } finally {
      setIsProcessing(false);
    }
  };

  /**
   * Auto-enhance image (resize to optimal size for OCR)
   */
  const autoEnhanceForOCR = async (uri: string): Promise<string | null> => {
    try {
      setIsProcessing(true);
      
      // Resize to max 1920x1080 for optimal OCR
      const result = await ImageManipulator.manipulateAsync(
        uri,
        [{ resize: { width: 1920 } }],
        { compress: 0.85, format: ImageManipulator.SaveFormat.JPEG }
      );

      await Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success);
      return result.uri;
    } catch (error) {
      console.error('Error enhancing image:', error);
      await Haptics.notificationAsync(Haptics.NotificationFeedbackType.Error);
      return null;
    } finally {
      setIsProcessing(false);
    }
  };

  return {
    isProcessing,
    cropImage,
    rotateImage,
    resizeImage,
    flipImage,
    autoEnhanceForOCR,
  };
};

