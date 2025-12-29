/**
 * Session Expiry Warning component
 * Shows warning when session is about to expire
 */

import React, { useEffect, useState } from 'react';
import { View, Text, StyleSheet, TouchableOpacity, Modal } from 'react-native';
import { useTheme } from '@/contexts/ThemeContext';
import { useAuthStore } from '@/store/authStore';
import { getSessionExpiryMinutes, isSessionExpiringSoon } from '@/utils/security';

export const SessionExpiryWarning = () => {
  const { theme } = useTheme();
  const { session, refreshSession } = useAuthStore();
  const [showWarning, setShowWarning] = useState(false);
  const [minutesRemaining, setMinutesRemaining] = useState(0);

  useEffect(() => {
    if (!session?.expires_at) return;

    // Check every minute
    const interval = setInterval(() => {
      const expiresAt = session.expires_at;
      if (!expiresAt) return;

      const minutes = getSessionExpiryMinutes(expiresAt);
      setMinutesRemaining(minutes);

      // Show warning if expiring soon
      if (isSessionExpiringSoon(expiresAt)) {
        setShowWarning(true);
      }
    }, 60000); // Check every minute

    // Initial check
    const minutes = getSessionExpiryMinutes(session.expires_at);
    setMinutesRemaining(minutes);
    if (isSessionExpiringSoon(session.expires_at)) {
      setShowWarning(true);
    }

    return () => clearInterval(interval);
  }, [session]);

  const handleRefresh = async () => {
    await refreshSession();
    setShowWarning(false);
  };

  const handleDismiss = () => {
    setShowWarning(false);
  };

  if (!showWarning) return null;

  return (
    <Modal transparent visible={showWarning} animationType="fade">
      <View style={styles.overlay}>
        <View style={[styles.container, { backgroundColor: theme.colors.card }]}>
          <Text style={[styles.title, { color: theme.colors.text }]}>
            ⏰ Session Expiring Soon
          </Text>
          
          <Text style={[styles.message, { color: theme.colors.textSecondary }]}>
            Your session will expire in {minutesRemaining} minute{minutesRemaining !== 1 ? 's' : ''}.
            {'\n\n'}
            Would you like to extend your session?
          </Text>

          <View style={styles.buttons}>
            <TouchableOpacity
              style={[styles.button, styles.secondaryButton, { borderColor: theme.colors.border }]}
              onPress={handleDismiss}
            >
              <Text style={[styles.buttonText, { color: theme.colors.textSecondary }]}>
                Dismiss
              </Text>
            </TouchableOpacity>

            <TouchableOpacity
              style={[styles.button, styles.primaryButton, { backgroundColor: theme.colors.primary }]}
              onPress={handleRefresh}
            >
              <Text style={[styles.buttonText, styles.primaryButtonText]}>
                Extend Session
              </Text>
            </TouchableOpacity>
          </View>
        </View>
      </View>
    </Modal>
  );
};

const styles = StyleSheet.create({
  overlay: {
    flex: 1,
    backgroundColor: 'rgba(0, 0, 0, 0.5)',
    justifyContent: 'center',
    alignItems: 'center',
    padding: 20,
  },
  container: {
    borderRadius: 16,
    padding: 24,
    maxWidth: 400,
    width: '100%',
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.3,
    shadowRadius: 8,
    elevation: 8,
  },
  title: {
    fontSize: 20,
    fontWeight: 'bold',
    marginBottom: 12,
    textAlign: 'center',
  },
  message: {
    fontSize: 16,
    lineHeight: 22,
    textAlign: 'center',
    marginBottom: 24,
  },
  buttons: {
    flexDirection: 'row',
    gap: 12,
  },
  button: {
    flex: 1,
    paddingVertical: 12,
    paddingHorizontal: 16,
    borderRadius: 8,
    alignItems: 'center',
  },
  secondaryButton: {
    borderWidth: 1,
  },
  primaryButton: {},
  buttonText: {
    fontSize: 16,
    fontWeight: '600',
  },
  primaryButtonText: {
    color: '#FFF',
  },
});

