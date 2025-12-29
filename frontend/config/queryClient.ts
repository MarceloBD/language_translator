/**
 * React Query (TanStack Query) configuration
 * 
 * Central configuration for server state management, caching, and data fetching
 */

import { QueryClient } from '@tanstack/react-query';
import NetInfo from '@react-native-community/netinfo';

export const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      // Cache configuration
      staleTime: 60 * 1000, // Data is fresh for 1 minute
      cacheTime: 5 * 60 * 1000, // Keep in cache for 5 minutes
      
      // Retry configuration
      retry: 3, // Retry failed requests 3 times
      retryDelay: (attemptIndex) => Math.min(1000 * 2 ** attemptIndex, 30000), // Exponential backoff
      
      // Refetch configuration
      refetchOnWindowFocus: true, // Refetch when app comes to foreground
      refetchOnReconnect: true, // Refetch when network reconnects
      refetchOnMount: true, // Refetch when component mounts
      
      // Network mode
      networkMode: 'offlineFirst', // Show cached data even when offline
      
      // Suspense
      suspense: false,
    },
    mutations: {
      // Retry mutations once on failure
      retry: 1,
      retryDelay: 1000,
      
      // Network mode
      networkMode: 'online', // Only run mutations when online
    },
  },
});

/**
 * Setup network status listener for React Query
 * Pauses queries when offline, resumes when online
 */
export const setupNetworkListener = () => {
  return NetInfo.addEventListener((state) => {
    const isOnline = state.isConnected && state.isInternetReachable !== false;
    
    // Update React Query's online status
    queryClient.setQueryData(['networkStatus'], {
      isOnline,
      type: state.type,
    });
    
    // Log network changes
    console.log('Network status changed:', {
      isOnline,
      type: state.type,
      isInternetReachable: state.isInternetReachable,
    });
  });
};

/**
 * Check if currently online
 */
export const checkIsOnline = async (): Promise<boolean> => {
  const state = await NetInfo.fetch();
  return state.isConnected === true && state.isInternetReachable !== false;
};

