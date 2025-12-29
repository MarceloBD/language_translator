/**
 * Swipeable row component for lists
 * Supports swipe-to-delete and swipe-to-share actions
 */

import React, { ReactNode } from 'react';
import { View, Text, StyleSheet, TouchableOpacity } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import Swipeable from 'react-native-gesture-handler/Swipeable';
import { useTheme } from '@/contexts/ThemeContext';
import * as Haptics from 'expo-haptics';

interface SwipeableRowProps {
  children: ReactNode;
  onDelete?: () => void;
  onShare?: () => void;
  onFavorite?: () => void;
}

export const SwipeableRow = ({ children, onDelete, onShare, onFavorite }: SwipeableRowProps) => {
  const { theme } = useTheme();

  const renderLeftActions = () => {
    if (!onShare && !onFavorite) return null;

    return (
      <View style={styles.leftActions}>
        {onShare && (
          <TouchableOpacity
            style={[styles.actionButton, styles.shareButton]}
            onPress={() => {
              Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Medium);
              onShare();
            }}
          >
            <Ionicons name="share-outline" size={24} color="#FFF" />
            <Text style={styles.actionText}>Share</Text>
          </TouchableOpacity>
        )}
        
        {onFavorite && (
          <TouchableOpacity
            style={[styles.actionButton, styles.favoriteButton]}
            onPress={() => {
              Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Medium);
              onFavorite();
            }}
          >
            <Ionicons name="star-outline" size={24} color="#FFF" />
            <Text style={styles.actionText}>Favorite</Text>
          </TouchableOpacity>
        )}
      </View>
    );
  };

  const renderRightActions = () => {
    if (!onDelete) return null;

    return (
      <TouchableOpacity
        style={[styles.deleteButton]}
        onPress={() => {
          Haptics.notificationAsync(Haptics.NotificationFeedbackType.Warning);
          onDelete();
        }}
      >
        <Ionicons name="trash-outline" size={24} color="#FFF" />
        <Text style={styles.actionText}>Delete</Text>
      </TouchableOpacity>
    );
  };

  return (
    <Swipeable
      renderLeftActions={renderLeftActions}
      renderRightActions={renderRightActions}
      overshootLeft={false}
      overshootRight={false}
    >
      {children}
    </Swipeable>
  );
};

const styles = StyleSheet.create({
  leftActions: {
    flexDirection: 'row',
  },
  actionButton: {
    justifyContent: 'center',
    alignItems: 'center',
    width: 80,
    height: '100%',
  },
  shareButton: {
    backgroundColor: '#007AFF',
  },
  favoriteButton: {
    backgroundColor: '#FF9500',
  },
  deleteButton: {
    backgroundColor: '#FF3B30',
    justifyContent: 'center',
    alignItems: 'center',
    width: 80,
    height: '100%',
  },
  actionText: {
    color: '#FFF',
    fontSize: 12,
    marginTop: 4,
    fontWeight: '600',
  },
});

