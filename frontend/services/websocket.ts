/**
 * WebSocket service for real-time OCR progress updates
 */

import { WS_BASE_URL } from '@/constants/config';
import { getAccessToken } from './auth';

export interface ProgressUpdate {
  type: 'progress' | 'complete' | 'error' | 'connected';
  progress?: number;
  message?: string;
  result?: any;
  error?: string;
  client_id?: string;
}

export type ProgressCallback = (update: ProgressUpdate) => void;

export class WebSocketManager {
  private ws: WebSocket | null = null;
  private clientId: string | null = null;
  private callbacks: Set<ProgressCallback> = new Set();
  private reconnectAttempts = 0;
  private maxReconnectAttempts = 5;
  private reconnectDelay = 1000;

  /**
   * Connect to WebSocket server
   */
  async connect(clientId: string): Promise<void> {
    this.clientId = clientId;
    
    try {
      const token = await getAccessToken();
      if (!token) {
        throw new Error('No authentication token available');
      }

      const wsUrl = `${WS_BASE_URL}/api/v1/ws/ocr?token=${token}`;
      this.ws = new WebSocket(wsUrl);

      this.ws.onopen = () => {
        console.log('WebSocket connected');
        this.reconnectAttempts = 0;
        
        // Send client ID
        this.send({ client_id: clientId });
      };

      this.ws.onmessage = (event) => {
        try {
          const data: ProgressUpdate = JSON.parse(event.data);
          this.notifyCallbacks(data);
        } catch (error) {
          console.error('Failed to parse WebSocket message:', error);
        }
      };

      this.ws.onerror = (error) => {
        console.error('WebSocket error:', error);
      };

      this.ws.onclose = () => {
        console.log('WebSocket disconnected');
        this.handleReconnect();
      };
    } catch (error) {
      console.error('WebSocket connection failed:', error);
      throw error;
    }
  }

  /**
   * Disconnect from WebSocket server
   */
  disconnect(): void {
    if (this.ws) {
      this.ws.close();
      this.ws = null;
    }
    this.callbacks.clear();
    this.reconnectAttempts = 0;
  }

  /**
   * Subscribe to progress updates
   */
  subscribe(callback: ProgressCallback): () => void {
    this.callbacks.add(callback);
    
    // Return unsubscribe function
    return () => {
      this.callbacks.delete(callback);
    };
  }

  /**
   * Send message to server
   */
  private send(data: any): void {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify(data));
    }
  }

  /**
   * Notify all callbacks of update
   */
  private notifyCallbacks(update: ProgressUpdate): void {
    this.callbacks.forEach((callback) => {
      try {
        callback(update);
      } catch (error) {
        console.error('Error in WebSocket callback:', error);
      }
    });
  }

  /**
   * Handle reconnection with exponential backoff
   */
  private handleReconnect(): void {
    if (this.reconnectAttempts >= this.maxReconnectAttempts) {
      console.error('Max reconnection attempts reached');
      return;
    }

    const delay = this.reconnectDelay * Math.pow(2, this.reconnectAttempts);
    this.reconnectAttempts++;

    console.log(`Reconnecting in ${delay}ms (attempt ${this.reconnectAttempts})`);

    setTimeout(() => {
      if (this.clientId) {
        this.connect(this.clientId);
      }
    }, delay);
  }

  /**
   * Check if connected
   */
  isConnected(): boolean {
    return this.ws !== null && this.ws.readyState === WebSocket.OPEN;
  }
}

// Singleton instance
export const webSocketManager = new WebSocketManager();

