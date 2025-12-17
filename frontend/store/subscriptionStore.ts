/**
 * Subscription state management using Zustand
 */

import { create } from 'zustand';
import {
  getSubscription,
  getPlans,
  getCreditBalance,
  getCreditPacks,
  getUsageStats,
  createSubscriptionCheckout,
  createCreditPurchaseCheckout,
  SubscriptionInfo,
  CreditBalance,
  SubscriptionPlan,
  CreditPack,
  UsageStats,
} from '@/services/subscription';

interface SubscriptionState {
  // State
  subscription: SubscriptionInfo | null;
  balance: CreditBalance | null;
  plans: SubscriptionPlan[];
  creditPacks: CreditPack[];
  usageStats: UsageStats | null;
  isLoading: boolean;
  error: string | null;
  
  // Computed
  hasCredits: boolean;
  isFreeTier: boolean;
  
  // Actions
  loadSubscription: () => Promise<void>;
  loadPlans: () => Promise<void>;
  loadCreditPacks: () => Promise<void>;
  loadUsageStats: () => Promise<void>;
  refreshBalance: () => Promise<void>;
  initiateSubscriptionCheckout: (tier: 'basic' | 'pro') => Promise<string | null>;
  initiateCreditPurchase: (packId: string) => Promise<string | null>;
  clearError: () => void;
}

export const useSubscriptionStore = create<SubscriptionState>((set, get) => ({
  // Initial state
  subscription: null,
  balance: null,
  plans: [],
  creditPacks: [],
  usageStats: null,
  isLoading: false,
  error: null,
  
  // Computed getters
  get hasCredits() {
    const { balance } = get();
    return (balance?.total_available ?? 0) > 0;
  },
  
  get isFreeTier() {
    const { subscription } = get();
    return subscription?.tier === 'free';
  },
  
  // Load subscription and balance
  loadSubscription: async () => {
    set({ isLoading: true, error: null });
    
    try {
      const data = await getSubscription();
      set({
        subscription: data.subscription,
        balance: data.balance,
        isLoading: false,
      });
    } catch (error) {
      const message = error instanceof Error ? error.message : 'Failed to load subscription';
      set({ error: message, isLoading: false });
    }
  },
  
  // Load available plans
  loadPlans: async () => {
    try {
      const plans = await getPlans();
      set({ plans });
    } catch (error) {
      console.error('Failed to load plans:', error);
    }
  },
  
  // Load credit packs
  loadCreditPacks: async () => {
    try {
      const packs = await getCreditPacks();
      set({ creditPacks: packs });
    } catch (error) {
      console.error('Failed to load credit packs:', error);
    }
  },
  
  // Load usage stats
  loadUsageStats: async () => {
    try {
      const stats = await getUsageStats();
      set({ usageStats: stats });
    } catch (error) {
      console.error('Failed to load usage stats:', error);
    }
  },
  
  // Refresh just the balance
  refreshBalance: async () => {
    try {
      const balance = await getCreditBalance();
      set({ balance });
    } catch (error) {
      console.error('Failed to refresh balance:', error);
    }
  },
  
  // Start subscription checkout
  initiateSubscriptionCheckout: async (tier: 'basic' | 'pro') => {
    set({ isLoading: true, error: null });
    
    try {
      const result = await createSubscriptionCheckout(tier);
      set({ isLoading: false });
      return result.checkout_url;
    } catch (error) {
      const message = error instanceof Error ? error.message : 'Failed to start checkout';
      set({ error: message, isLoading: false });
      return null;
    }
  },
  
  // Start credit purchase checkout
  initiateCreditPurchase: async (packId: string) => {
    set({ isLoading: true, error: null });
    
    try {
      const result = await createCreditPurchaseCheckout(packId);
      set({ isLoading: false });
      return result.checkout_url;
    } catch (error) {
      const message = error instanceof Error ? error.message : 'Failed to start checkout';
      set({ error: message, isLoading: false });
      return null;
    }
  },
  
  // Clear error
  clearError: () => {
    set({ error: null });
  },
}));

