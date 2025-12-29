/**
 * React hook for WebSocket real-time progress updates
 */

import { useState, useEffect, useCallback } from 'react';
import { webSocketManager, type ProgressUpdate } from '@/services/websocket';

export const useWebSocket = (clientId: string | null) => {
  const [progress, setProgress] = useState(0);
  const [message, setMessage] = useState('');
  const [isConnected, setIsConnected] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<any>(null);

  useEffect(() => {
    if (!clientId) return;

    // Connect to WebSocket
    webSocketManager.connect(clientId).catch((err) => {
      setError(err.message);
    });

    // Subscribe to updates
    const unsubscribe = webSocketManager.subscribe((update: ProgressUpdate) => {
      switch (update.type) {
        case 'connected':
          setIsConnected(true);
          break;
        
        case 'progress':
          setProgress(update.progress || 0);
          setMessage(update.message || '');
          break;
        
        case 'complete':
          setProgress(100);
          setMessage('Complete!');
          setResult(update.result);
          break;
        
        case 'error':
          setError(update.error || 'An error occurred');
          break;
      }
    });

    // Cleanup
    return () => {
      unsubscribe();
      webSocketManager.disconnect();
    };
  }, [clientId]);

  const reset = useCallback(() => {
    setProgress(0);
    setMessage('');
    setError(null);
    setResult(null);
  }, []);

  return {
    progress,
    message,
    isConnected,
    error,
    result,
    reset,
  };
};

