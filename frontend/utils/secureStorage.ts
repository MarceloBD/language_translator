/**
 * Secure storage wrapper using expo-secure-store for sensitive data
 * Falls back to AsyncStorage for non-sensitive data
 */

import * as SecureStore from 'expo-secure-store';
import AsyncStorage from '@react-native-async-storage/async-storage';

/**
 * Save sensitive data securely (encrypted)
 */
export const saveSecure = async (key: string, value: string): Promise<void> => {
  try {
    await SecureStore.setItemAsync(key, value);
  } catch (error) {
    console.error('Secure storage save failed:', error);
    throw new Error('Failed to save secure data');
  }
};

/**
 * Get sensitive data securely
 */
export const getSecure = async (key: string): Promise<string | null> => {
  try {
    return await SecureStore.getItemAsync(key);
  } catch (error) {
    console.error('Secure storage get failed:', error);
    return null;
  }
};

/**
 * Delete sensitive data
 */
export const deleteSecure = async (key: string): Promise<void> => {
  try {
    await SecureStore.deleteItemAsync(key);
  } catch (error) {
    console.error('Secure storage delete failed:', error);
  }
};

/**
 * Save non-sensitive data to AsyncStorage
 */
export const saveNonSecure = async (key: string, value: string): Promise<void> => {
  try {
    await AsyncStorage.setItem(key, value);
  } catch (error) {
    console.error('AsyncStorage save failed:', error);
    throw new Error('Failed to save data');
  }
};

/**
 * Get non-sensitive data from AsyncStorage
 */
export const getNonSecure = async (key: string): Promise<string | null> => {
  try {
    return await AsyncStorage.getItem(key);
  } catch (error) {
    console.error('AsyncStorage get failed:', error);
    return null;
  }
};

/**
 * Delete non-sensitive data
 */
export const deleteNonSecure = async (key: string): Promise<void> => {
  try {
    await AsyncStorage.removeItem(key);
  } catch (error) {
    console.error('AsyncStorage delete failed:', error);
  }
};

/**
 * Secure storage keys (should use SecureStore)
 */
export const SecureKeys = {
  AUTH_TOKEN: '@secure/auth_token',
  REFRESH_TOKEN: '@secure/refresh_token',
  USER_CREDENTIALS: '@secure/user_credentials',
  BIOMETRIC_TOKEN: '@secure/biometric_token',
} as const;

/**
 * Non-secure storage keys (can use AsyncStorage)
 */
export const StorageKeys = {
  THEME: '@app/theme',
  LANGUAGE: '@app/language',
  ONBOARDING_SEEN: '@app/onboarding_seen',
  ANALYTICS_EVENTS: '@app/analytics_events',
  OFFLINE_QUEUE: '@app/offline_queue',
  SETTINGS: '@app/settings',
} as const;

