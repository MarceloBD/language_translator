/**
 * Secure WebSocket service for real-time OCR progress updates
 * Fixes security issue: Token no longer passed in URL
 */

import { WS_BASE_URL } from '@/constants/config';
import { getAccessToken } from './auth';
import { validateWebSocketMessage, generateClientId, secureLog } from '@/utils/security';

export interface ProgressUpdate {
  type: 'progress' | 'complete' | 'error' | 'connected' | 'auth_required';
  progress?: number;
  message?: string;
  result?: any;
  error?: string;
  client_id?: string;
}

export type ProgressCallback = (update: ProgressUpdate) => void;

export class SecureWebSocketManager {
  private ws: WebSocket | null = null;
  private clientId: string | null = null;
  private callbacks: Set<ProgressCallback> = new Set();
  private reconnectAttempts = 0;
  private maxReconnectAttempts = 5;
  private reconnectDelay = 1000;
  private isAuthenticated = false;

  /**
   * Connect to WebSocket server
   * SECURITY FIX: No longer passes token in URL
   */
  async connect(clientId: string): Promise<void> {
    this.clientId = clientId;
    
    try {
      // Connect without token in URL
      const wsUrl = `${WS_BASE_URL}/api/v1/ws/ocr`;
      this.ws = new WebSocket(wsUrl);

      this.ws.onopen = async () => {
        secureLog('log', 'WebSocket connected');
        this.reconnectAttempts = 0;
        
        // Authenticate after connection using message
        await this.authenticate();
      };

      this.ws.onmessage = (event) => {
        try {
          const data: ProgressUpdate = JSON.parse(event.data);
          
          // Validate message structure
          if (!validateWebSocketMessage(data)) {
            secureLog('warn', 'Invalid WebSocket message received');
            return;
          }
          
          // Handle authentication required
          if (data.type === 'auth_required') {
            this.authenticate();
            return;
          }
          
          this.notifyCallbacks(data);
        } catch (error) {
          secureLog('error', 'Failed to parse WebSocket message', error);
        }
      };

      this.ws.onerror = (error) => {
        secureLog('error', 'WebSocket error', error);
      };

      this.ws.onclose = () => {
        secureLog('log', 'WebSocket disconnected');
        this.isAuthenticated = false;
        this.handleReconnect();
      };
    } catch (error) {
      secureLog('error', 'WebSocket connection failed', error);
      throw error;
    }
  }

  /**
   * Authenticate WebSocket connection via message
   * SECURITY FIX: Sends token in WebSocket message, not URL
   */
  private async authenticate(): Promise<void> {
    try {
      const token = await getAccessToken();
      if (!token) {
        throw new Error('No authentication token available');
      }

      // Send auth message
      this.send({
        type: 'auth',
        token,
        client_id: this.clientId,
      });

      this.isAuthenticated = true;
    } catch (error) {
      secureLog('error', 'WebSocket authentication failed', error);
      this.disconnect();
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
    this.isAuthenticated = false;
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
    } else {
      secureLog('warn', 'WebSocket not ready, message not sent');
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
        secureLog('error', 'Error in WebSocket callback', error);
      }
    });
  }

  /**
   * Handle reconnection with exponential backoff
   */
  private handleReconnect(): void {
    if (this.reconnectAttempts >= this.maxReconnectAttempts) {
      secureLog('error', 'Max reconnection attempts reached');
      return;
    }

    const delay = this.reconnectDelay * Math.pow(2, this.reconnectAttempts);
    this.reconnectAttempts++;

    secureLog('log', `Reconnecting in ${delay}ms (attempt ${this.reconnectAttempts})`);

    setTimeout(() => {
      if (this.clientId) {
        this.connect(this.clientId);
      }
    }, delay);
  }

  /**
   * Check if connected and authenticated
   */
  isConnected(): boolean {
    return this.ws !== null && 
           this.ws.readyState === WebSocket.OPEN && 
           this.isAuthenticated;
  }
}

// Singleton instance
export const secureWebSocketManager = new SecureWebSocketManager();

