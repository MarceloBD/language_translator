/**
 * Subscription and credits API service
 */

import { apiService } from './api';

export interface SubscriptionPlan {
  tier: 'free' | 'basic' | 'pro';
  name: string;
  monthly_pages: number;
  price_cents: number;
  price_display: string;
  features: string[];
}

export interface CreditPack {
  pack_id: string;
  name: string;
  pages: number;
  price_cents: number;
  price_display: string;
}

export interface CreditBalance {
  monthly_quota: number;
  monthly_used: number;
  monthly_remaining: number;
  bonus_credits: number;
  total_available: number;
  monthly_reset_at: string | null;
}

export interface SubscriptionInfo {
  tier: 'free' | 'basic' | 'pro';
  status: 'active' | 'canceled' | 'past_due' | 'trialing';
  stripe_customer_id: string | null;
  current_period_start: string | null;
  current_period_end: string | null;
  cancel_at_period_end: boolean;
}

export interface SubscriptionResponse {
  subscription: SubscriptionInfo;
  balance: CreditBalance;
}

export interface UsageRecord {
  record_id: string;
  pages_used: number;
  source_language: string | null;
  target_language: string | null;
  ocr_quality: number | null;
  translation_confidence: number | null;
  original_text_preview: string | null;
  translated_text_preview: string | null;
  created_at: string;
}

export interface UsageStats {
  total_pages_this_month: number;
  total_pages_lifetime: number;
  total_translations: number;
  most_used_target_language: string | null;
  average_ocr_quality: number | null;
}

export interface CreditTransaction {
  transaction_id: string;
  transaction_type: 'subscription_quota' | 'credit_purchase' | 'usage' | 'refund' | 'bonus';
  pages: number;
  amount_cents: number | null;
  description: string;
  created_at: string;
}

/**
 * Get current subscription and balance
 */
export async function getSubscription(): Promise<SubscriptionResponse> {
  const response = await apiService.get<SubscriptionResponse>('/api/subscription');
  return response;
}

/**
 * Get available subscription plans
 */
export async function getPlans(): Promise<SubscriptionPlan[]> {
  const response = await apiService.get<{ plans: SubscriptionPlan[] }>('/api/subscription/plans');
  return response.plans;
}

/**
 * Create checkout session for subscription
 */
export async function createSubscriptionCheckout(tier: 'basic' | 'pro'): Promise<{ checkout_url: string; session_id: string }> {
  const response = await apiService.post<{ checkout_url: string; session_id: string }>(
    '/api/subscription/checkout',
    { plan: tier }
  );
  return response;
}

/**
 * Get customer portal URL
 */
export async function getCustomerPortal(): Promise<{ portal_url: string }> {
  const response = await apiService.post<{ portal_url: string }>('/api/subscription/portal');
  return response;
}

/**
 * Cancel subscription
 */
export async function cancelSubscription(immediately: boolean = false): Promise<void> {
  await apiService.post('/api/subscription/cancel', null, {
    params: { immediately }
  });
}

/**
 * Get credit balance
 */
export async function getCreditBalance(): Promise<CreditBalance> {
  const response = await apiService.get<CreditBalance>('/api/credits/balance');
  return response;
}

/**
 * Get available credit packs
 */
export async function getCreditPacks(): Promise<CreditPack[]> {
  const response = await apiService.get<{ packs: CreditPack[] }>('/api/credits/packs');
  return response.packs;
}

/**
 * Create checkout session for credit purchase
 */
export async function createCreditPurchaseCheckout(packId: string): Promise<{ checkout_url: string; session_id: string }> {
  const response = await apiService.post<{ checkout_url: string; session_id: string }>(
    '/api/credits/purchase',
    { credit_pack: packId }
  );
  return response;
}

/**
 * Get transaction history
 */
export async function getTransactionHistory(limit: number = 50, offset: number = 0): Promise<{
  transactions: CreditTransaction[];
  total_count: number;
}> {
  const response = await apiService.get<{
    transactions: CreditTransaction[];
    total_count: number;
  }>('/api/credits/history', {
    params: { limit, offset }
  });
  return response;
}

/**
 * Get usage history
 */
export async function getUsageHistory(limit: number = 50, offset: number = 0): Promise<{
  records: UsageRecord[];
  total_count: number;
}> {
  const response = await apiService.get<{
    records: UsageRecord[];
    total_count: number;
  }>('/api/usage/history', {
    params: { limit, offset }
  });
  return response;
}

/**
 * Get usage statistics
 */
export async function getUsageStats(): Promise<UsageStats> {
  const response = await apiService.get<UsageStats>('/api/usage/stats');
  return response;
}

