/**
 * React Query hooks for subscription management
 * Handles plans, status, and credit balance
 */

import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import {
  getSubscriptionPlans,
  getSubscriptionStatus,
  getCreditBalance,
  createSubscriptionCheckout,
  createCreditPurchaseCheckout,
  type SubscriptionPlan,
  type SubscriptionStatus,
  type CreditBalance,
} from '@/services/subscription';
import { logger } from '@/utils/logger';
import { ErrorCategory } from '@/services/errorMonitoring';

// Query keys
export const SUBSCRIPTION_QUERY_KEYS = {
  plans: ['subscription', 'plans'] as const,
  status: ['subscription', 'status'] as const,
  balance: ['subscription', 'balance'] as const,
};

/**
 * Fetch subscription plans
 */
export const useSubscriptionPlans = () => {
  return useQuery({
    queryKey: SUBSCRIPTION_QUERY_KEYS.plans,
    queryFn: getSubscriptionPlans,
    staleTime: 1000 * 60 * 60, // 1 hour - plans don't change often
    cacheTime: 1000 * 60 * 60 * 24, // 24 hours
    retry: 2,
  });
};

/**
 * Fetch subscription status
 */
export const useSubscriptionStatus = () => {
  return useQuery({
    queryKey: SUBSCRIPTION_QUERY_KEYS.status,
    queryFn: getSubscriptionStatus,
    staleTime: 1000 * 60 * 5, // 5 minutes
    cacheTime: 1000 * 60 * 30, // 30 minutes
    retry: 2,
  });
};

/**
 * Fetch credit balance
 */
export const useCreditBalance = () => {
  return useQuery({
    queryKey: SUBSCRIPTION_QUERY_KEYS.balance,
    queryFn: getCreditBalance,
    staleTime: 1000 * 60, // 1 minute - balance changes frequently
    cacheTime: 1000 * 60 * 10, // 10 minutes
    retry: 2,
    refetchOnWindowFocus: true, // Refetch when app comes to foreground
  });
};

/**
 * Create subscription checkout
 */
export const useSubscriptionCheckout = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (tier: 'basic' | 'pro') => createSubscriptionCheckout(tier),
    onSuccess: () => {
      logger.action('subscription_checkout_created');
      // Invalidate subscription queries after checkout
      queryClient.invalidateQueries({ queryKey: SUBSCRIPTION_QUERY_KEYS.status });
    },
    onError: (error: Error) => {
      logger.error('Subscription checkout failed', error, ErrorCategory.PAYMENT);
    },
  });
};

/**
 * Create credit purchase checkout
 */
export const useCreditPurchaseCheckout = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (packId: string) => createCreditPurchaseCheckout(packId),
    onSuccess: () => {
      logger.action('credit_purchase_checkout_created');
      // Invalidate balance after purchase
      queryClient.invalidateQueries({ queryKey: SUBSCRIPTION_QUERY_KEYS.balance });
    },
    onError: (error: Error) => {
      logger.error('Credit purchase failed', error, ErrorCategory.PAYMENT);
    },
  });
};

/**
 * Hook to check if user has credits
 */
export const useHasCredits = () => {
  const { data: balance, isLoading } = useCreditBalance();
  
  return {
    hasCredits: (balance?.total_available ?? 0) > 0,
    isLoading,
    balance,
  };
};

/**
 * Manually refresh balance (e.g., after OCR processing)
 */
export const useRefreshBalance = () => {
  const queryClient = useQueryClient();
  
  return () => {
    queryClient.invalidateQueries({ queryKey: SUBSCRIPTION_QUERY_KEYS.balance });
  };
};

