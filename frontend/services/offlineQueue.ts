/**
 * Offline queue manager for handling requests when offline
 */

import AsyncStorage from '@react-native-async-storage/async-storage';
import NetInfo from '@react-native-community/netinfo';
import { apiService } from './api';
import * as Haptics from 'expo-haptics';

const QUEUE_STORAGE_KEY = '@ocr_offline_queue';

export interface QueuedRequest {
  id: string;
  imageUri: string;
  targetLanguage: string;
  timestamp: number;
  retryCount: number;
}

export class OfflineQueueManager {
  private queue: QueuedRequest[] = [];
  private isProcessing = false;
  private listeners: Set<(queue: QueuedRequest[]) => void> = new Set();

  constructor() {
    this.loadQueue();
    this.setupNetworkListener();
  }

  /**
   * Load queue from storage
   */
  private async loadQueue(): Promise<void> {
    try {
      const stored = await AsyncStorage.getItem(QUEUE_STORAGE_KEY);
      if (stored) {
        this.queue = JSON.parse(stored);
        this.notifyListeners();
      }
    } catch (error) {
      console.error('Failed to load offline queue:', error);
    }
  }

  /**
   * Save queue to storage
   */
  private async saveQueue(): Promise<void> {
    try {
      await AsyncStorage.setItem(QUEUE_STORAGE_KEY, JSON.stringify(this.queue));
      this.notifyListeners();
    } catch (error) {
      console.error('Failed to save offline queue:', error);
    }
  }

  /**
   * Add request to queue
   */
  async addToQueue(imageUri: string, targetLanguage: string): Promise<string> {
    const request: QueuedRequest = {
      id: `ocr_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
      imageUri,
      targetLanguage,
      timestamp: Date.now(),
      retryCount: 0,
    };

    this.queue.push(request);
    await this.saveQueue();

    // Vibrate to confirm
    await Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success);

    return request.id;
  }

  /**
   * Remove request from queue
   */
  async removeFromQueue(id: string): Promise<void> {
    this.queue = this.queue.filter((req) => req.id !== id);
    await this.saveQueue();
  }

  /**
   * Get queue
   */
  getQueue(): QueuedRequest[] {
    return [...this.queue];
  }

  /**
   * Subscribe to queue changes
   */
  subscribe(callback: (queue: QueuedRequest[]) => void): () => void {
    this.listeners.add(callback);
    
    // Send current queue immediately
    callback(this.getQueue());
    
    // Return unsubscribe function
    return () => {
      this.listeners.delete(callback);
    };
  }

  /**
   * Notify listeners of queue changes
   */
  private notifyListeners(): void {
    const currentQueue = this.getQueue();
    this.listeners.forEach((callback) => {
      try {
        callback(currentQueue);
      } catch (error) {
        console.error('Error in queue listener:', error);
      }
    });
  }

  /**
   * Setup network listener to process queue when online
   */
  private setupNetworkListener(): void {
    NetInfo.addEventListener((state) => {
      const isOnline = state.isConnected && state.isInternetReachable !== false;
      
      if (isOnline && this.queue.length > 0 && !this.isProcessing) {
        console.log('Network available, processing queue...');
        this.processQueue();
      }
    });
  }

  /**
   * Process all queued requests
   */
  async processQueue(): Promise<void> {
    if (this.isProcessing || this.queue.length === 0) {
      return;
    }

    this.isProcessing = true;

    try {
      // Check if online
      const netInfo = await NetInfo.fetch();
      if (!netInfo.isConnected || netInfo.isInternetReachable === false) {
        console.log('Still offline, cannot process queue');
        this.isProcessing = false;
        return;
      }

      // Process each request
      const requests = [...this.queue];
      
      for (const request of requests) {
        try {
          console.log(`Processing queued request: ${request.id}`);
          
          // Process the OCR request
          await apiService.processImage(request.imageUri, request.targetLanguage);
          
          // Remove from queue on success
          await this.removeFromQueue(request.id);
          
          // Vibrate to confirm
          await Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success);
          
        } catch (error) {
          console.error(`Failed to process request ${request.id}:`, error);
          
          // Increment retry count
          request.retryCount++;
          
          // Remove if too many retries (max 3)
          if (request.retryCount >= 3) {
            console.log(`Max retries reached for ${request.id}, removing from queue`);
            await this.removeFromQueue(request.id);
          } else {
            await this.saveQueue();
          }
        }
      }
    } finally {
      this.isProcessing = false;
    }
  }

  /**
   * Clear entire queue
   */
  async clearQueue(): Promise<void> {
    this.queue = [];
    await this.saveQueue();
  }
}

// Singleton instance
export const offlineQueueManager = new OfflineQueueManager();

