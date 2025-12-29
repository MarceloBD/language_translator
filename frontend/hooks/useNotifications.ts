/**
 * React hook for push notifications
 */

import { useState, useEffect } from 'react';
import { notificationService } from '@/services/notifications';
import * as Notifications from 'expo-notifications';

export const useNotifications = () => {
  const [token, setToken] = useState<string | null>(null);
  const [isRegistered, setIsRegistered] = useState(false);
  const [notification, setNotification] = useState<Notifications.Notification | null>(null);

  useEffect(() => {
    // Register for push notifications
    registerForPushNotifications();

    // Add listeners
    const receivedSubscription = notificationService.addNotificationReceivedListener(
      (notification) => {
        setNotification(notification);
      }
    );

    const responseSubscription = notificationService.addNotificationResponseListener(
      (response) => {
        // Handle notification tap
        console.log('Notification tapped:', response);
        
        // You can navigate based on notification data
        const { type } = response.notification.request.content.data;
        
        // Example: Navigate to different screens based on type
        if (type === 'ocr_complete') {
          // Navigate to results
        } else if (type === 'low_credits') {
          // Navigate to subscription plans
        }
      }
    );

    // Cleanup
    return () => {
      receivedSubscription.remove();
      responseSubscription.remove();
    };
  }, []);

  const registerForPushNotifications = async () => {
    const pushToken = await notificationService.registerForPushNotifications();
    
    if (pushToken) {
      setToken(pushToken);
      setIsRegistered(true);
    }
  };

  const scheduleNotification = async (
    title: string,
    body: string,
    data?: Record<string, any>,
    triggerSeconds?: number
  ) => {
    return await notificationService.scheduleLocalNotification(title, body, data, triggerSeconds);
  };

  const cancelNotification = async (id: string) => {
    await notificationService.cancelNotification(id);
  };

  const setBadgeCount = async (count: number) => {
    await notificationService.setBadgeCount(count);
  };

  const clearBadge = async () => {
    await notificationService.clearBadge();
  };

  return {
    token,
    isRegistered,
    notification,
    scheduleNotification,
    cancelNotification,
    setBadgeCount,
    clearBadge,
  };
};

