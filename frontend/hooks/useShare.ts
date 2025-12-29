/**
 * Hook for sharing functionality
 */

import { useState } from 'react';
import * as Sharing from 'expo-sharing';
import * as FileSystem from 'expo-file-system';
import { Platform } from 'react-native';
import * as Clipboard from 'expo-clipboard';
import * as Haptics from 'expo-haptics';

export const useShare = () => {
  const [isSharing, setIsSharing] = useState(false);

  /**
   * Check if sharing is available
   */
  const isAvailable = async (): Promise<boolean> => {
    return await Sharing.isAvailableAsync();
  };

  /**
   * Share text content
   */
  const shareText = async (text: string, title?: string): Promise<boolean> => {
    try {
      setIsSharing(true);

      // Create a temporary text file
      const fileUri = `${FileSystem.cacheDirectory}translation.txt`;
      await FileSystem.writeAsStringAsync(fileUri, text);

      // Share the file
      await Sharing.shareAsync(fileUri, {
        dialogTitle: title || 'Share Translation',
        mimeType: 'text/plain',
      });

      await Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success);
      return true;
    } catch (error) {
      console.error('Error sharing text:', error);
      await Haptics.notificationAsync(Haptics.NotificationFeedbackType.Error);
      return false;
    } finally {
      setIsSharing(false);
    }
  };

  /**
   * Share image file
   */
  const shareImage = async (imageUri: string, title?: string): Promise<boolean> => {
    try {
      setIsSharing(true);

      const available = await isAvailable();
      if (!available) {
        console.log('Sharing is not available on this device');
        return false;
      }

      await Sharing.shareAsync(imageUri, {
        dialogTitle: title || 'Share Image',
        mimeType: 'image/jpeg',
      });

      await Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success);
      return true;
    } catch (error) {
      console.error('Error sharing image:', error);
      await Haptics.notificationAsync(Haptics.NotificationFeedbackType.Error);
      return false;
    } finally {
      setIsSharing(false);
    }
  };

  /**
   * Copy text to clipboard
   */
  const copyToClipboard = async (text: string): Promise<boolean> => {
    try {
      await Clipboard.setStringAsync(text);
      await Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success);
      return true;
    } catch (error) {
      console.error('Error copying to clipboard:', error);
      await Haptics.notificationAsync(Haptics.NotificationFeedbackType.Error);
      return false;
    }
  };

  /**
   * Share translation result (original + translated)
   */
  const shareTranslation = async (
    originalText: string,
    translatedText: string,
    sourceLanguage: string,
    targetLanguage: string
  ): Promise<boolean> => {
    const content = `
📝 OCR Translation

Original (${sourceLanguage}):
${originalText}

Translation (${targetLanguage}):
${translatedText}

---
Translated with OCR Translation App
`.trim();

    return await shareText(content, 'Share Translation');
  };

  return {
    isSharing,
    isAvailable,
    shareText,
    shareImage,
    copyToClipboard,
    shareTranslation,
  };
};

