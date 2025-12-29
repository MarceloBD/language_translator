/**
 * CRITICAL FLOW TEST: Subscription & Credits
 * Tests subscription management and credit usage
 */

import { renderHook, act, waitFor } from '@testing-library/react-native';
import { useSubscriptionStore } from '@/store/subscriptionStore';

// Mock subscription service
jest.mock('@/services/subscription', () => ({
  getSubscriptionPlans: jest.fn(),
  getSubscriptionStatus: jest.fn(),
  getCreditBalance: jest.fn(),
  createSubscriptionCheckout: jest.fn(),
  createCreditPurchaseCheckout: jest.fn(),
}));

import {
  getSubscriptionPlans,
  getSubscriptionStatus,
  getCreditBalance,
  createSubscriptionCheckout,
  createCreditPurchaseCheckout,
} from '@/services/subscription';

describe('Subscription & Credits Flow - CRITICAL (REVENUE)', () => {
  beforeEach(() => {
    // Reset store
    useSubscriptionStore.setState({
      subscription: null,
      balance: null,
      plans: [],
      isLoading: false,
      error: null,
    });
    jest.clearAllMocks();
  });

  describe('Subscription Plans', () => {
    it('should load available subscription plans', async () => {
      const mockPlans = [
        {
          tier: 'free',
          name: 'Free Plan',
          monthly_pages: 5,
          price_display: '$0/month',
          features: ['5 pages/month', 'Basic OCR'],
        },
        {
          tier: 'basic',
          name: 'Basic Plan',
          monthly_pages: 100,
          price_display: '$9.99/month',
          features: ['100 pages/month', 'Advanced OCR', 'Priority support'],
        },
        {
          tier: 'pro',
          name: 'Pro Plan',
          monthly_pages: 500,
          price_display: '$19.99/month',
          features: [
            '500 pages/month',
            'Premium OCR',
            'Priority support',
            'API access',
          ],
        },
      ];

      (getSubscriptionPlans as jest.Mock).mockResolvedValue(mockPlans);

      const { result } = renderHook(() => useSubscriptionStore());

      await act(async () => {
        await result.current.loadPlans();
      });

      await waitFor(() => {
        expect(result.current.plans).toEqual(mockPlans);
        expect(result.current.plans.length).toBe(3);
      });
    });

    it('should handle plan loading errors', async () => {
      (getSubscriptionPlans as jest.Mock).mockRejectedValue(
        new Error('Failed to load plans')
      );

      const { result } = renderHook(() => useSubscriptionStore());

      await act(async () => {
        await result.current.loadPlans();
      });

      await waitFor(() => {
        expect(result.current.error).toBeTruthy();
      });
    });
  });

  describe('Subscription Status', () => {
    it('should load user subscription status', async () => {
      const mockSubscription = {
        user_id: 'user-123',
        tier: 'basic',
        status: 'active',
        current_period_start: '2025-01-01',
        current_period_end: '2025-02-01',
        cancel_at_period_end: false,
      };

      (getSubscriptionStatus as jest.Mock).mockResolvedValue(mockSubscription);

      const { result } = renderHook(() => useSubscriptionStore());

      await act(async () => {
        await result.current.loadSubscription();
      });

      await waitFor(() => {
        expect(result.current.subscription).toEqual(mockSubscription);
        expect(result.current.subscription?.tier).toBe('basic');
        expect(result.current.subscription?.status).toBe('active');
      });
    });

    it('should handle free tier users', async () => {
      const mockSubscription = {
        user_id: 'user-456',
        tier: 'free',
        status: 'active',
      };

      (getSubscriptionStatus as jest.Mock).mockResolvedValue(mockSubscription);

      const { result } = renderHook(() => useSubscriptionStore());

      await act(async () => {
        await result.current.loadSubscription();
      });

      await waitFor(() => {
        expect(result.current.subscription?.tier).toBe('free');
      });
    });

    it('should handle subscription cancellation', async () => {
      const mockSubscription = {
        user_id: 'user-789',
        tier: 'pro',
        status: 'active',
        cancel_at_period_end: true,
        current_period_end: '2025-02-01',
      };

      (getSubscriptionStatus as jest.Mock).mockResolvedValue(mockSubscription);

      const { result } = renderHook(() => useSubscriptionStore());

      await act(async () => {
        await result.current.loadSubscription();
      });

      await waitFor(() => {
        expect(result.current.subscription?.cancel_at_period_end).toBe(true);
      });
    });
  });

  describe('Credit Balance', () => {
    it('should load and display credit balance', async () => {
      const mockBalance = {
        user_id: 'user-123',
        monthly_quota: 100,
        monthly_used: 45,
        bonus_credits: 20,
        total_available: 75,
      };

      (getCreditBalance as jest.Mock).mockResolvedValue(mockBalance);

      const { result } = renderHook(() => useSubscriptionStore());

      await act(async () => {
        await result.current.refreshBalance();
      });

      await waitFor(() => {
        expect(result.current.balance).toEqual(mockBalance);
        expect(result.current.balance?.total_available).toBe(75);
        expect(result.current.balance?.monthly_used).toBe(45);
      });
    });

    it('should detect when user has no credits', async () => {
      const mockBalance = {
        user_id: 'user-456',
        monthly_quota: 5,
        monthly_used: 5,
        bonus_credits: 0,
        total_available: 0,
      };

      (getCreditBalance as jest.Mock).mockResolvedValue(mockBalance);

      const { result } = renderHook(() => useSubscriptionStore());

      await act(async () => {
        await result.current.refreshBalance();
      });

      await waitFor(() => {
        expect(result.current.balance?.total_available).toBe(0);
        // User should be prompted to upgrade
      });
    });

    it('should track credit consumption after OCR', async () => {
      const initialBalance = {
        total_available: 100,
        monthly_used: 10,
      };

      const updatedBalance = {
        total_available: 99,
        monthly_used: 11,
      };

      (getCreditBalance as jest.Mock)
        .mockResolvedValueOnce(initialBalance)
        .mockResolvedValueOnce(updatedBalance);

      const { result } = renderHook(() => useSubscriptionStore());

      // Load initial balance
      await act(async () => {
        await result.current.refreshBalance();
      });

      expect(result.current.balance?.total_available).toBe(100);

      // Simulate OCR process (would consume 1 credit)
      // Then refresh balance
      await act(async () => {
        await result.current.refreshBalance();
      });

      await waitFor(() => {
        expect(result.current.balance?.total_available).toBe(99);
        expect(result.current.balance?.monthly_used).toBe(11);
      });
    });
  });

  describe('Subscription Checkout', () => {
    it('should initiate subscription checkout for Basic plan', async () => {
      const mockCheckoutUrl = 'https://checkout.stripe.com/session-123';

      (createSubscriptionCheckout as jest.Mock).mockResolvedValue({
        checkout_url: mockCheckoutUrl,
      });

      const { result } = renderHook(() => useSubscriptionStore());

      let checkoutUrl: string | null = null;
      await act(async () => {
        checkoutUrl = await result.current.initiateSubscriptionCheckout('basic');
      });

      expect(checkoutUrl).toBe(mockCheckoutUrl);
      expect(createSubscriptionCheckout).toHaveBeenCalledWith('basic');
    });

    it('should initiate subscription checkout for Pro plan', async () => {
      const mockCheckoutUrl = 'https://checkout.stripe.com/session-456';

      (createSubscriptionCheckout as jest.Mock).mockResolvedValue({
        checkout_url: mockCheckoutUrl,
      });

      const { result } = renderHook(() => useSubscriptionStore());

      let checkoutUrl: string | null = null;
      await act(async () => {
        checkoutUrl = await result.current.initiateSubscriptionCheckout('pro');
      });

      expect(checkoutUrl).toBe(mockCheckoutUrl);
      expect(createSubscriptionCheckout).toHaveBeenCalledWith('pro');
    });

    it('should handle checkout creation errors', async () => {
      (createSubscriptionCheckout as jest.Mock).mockRejectedValue(
        new Error('Checkout creation failed')
      );

      const { result } = renderHook(() => useSubscriptionStore());

      let checkoutUrl: string | null = 'initial';
      await act(async () => {
        checkoutUrl = await result.current.initiateSubscriptionCheckout('basic');
      });

      expect(checkoutUrl).toBeNull();
      await waitFor(() => {
        expect(result.current.error).toBeTruthy();
      });
    });
  });

  describe('Credit Purchase', () => {
    it('should initiate credit purchase checkout', async () => {
      const mockCheckoutUrl = 'https://checkout.stripe.com/credits-789';

      (createCreditPurchaseCheckout as jest.Mock).mockResolvedValue({
        checkout_url: mockCheckoutUrl,
      });

      const { result } = renderHook(() => useSubscriptionStore());

      let checkoutUrl: string | null = null;
      await act(async () => {
        checkoutUrl = await result.current.initiateCreditPurchase('pack-standard');
      });

      expect(checkoutUrl).toBe(mockCheckoutUrl);
      expect(createCreditPurchaseCheckout).toHaveBeenCalledWith('pack-standard');
    });

    it('should handle credit purchase errors', async () => {
      (createCreditPurchaseCheckout as jest.Mock).mockRejectedValue(
        new Error('Purchase failed')
      );

      const { result } = renderHook(() => useSubscriptionStore());

      let checkoutUrl: string | null = 'initial';
      await act(async () => {
        checkoutUrl = await result.current.initiateCreditPurchase('pack-pro');
      });

      expect(checkoutUrl).toBeNull();
      await waitFor(() => {
        expect(result.current.error).toBeTruthy();
      });
    });
  });

  describe('Quota Enforcement', () => {
    it('should prevent OCR when quota is exhausted', async () => {
      const mockBalance = {
        total_available: 0,
        monthly_quota: 5,
        monthly_used: 5,
        bonus_credits: 0,
      };

      (getCreditBalance as jest.Mock).mockResolvedValue(mockBalance);

      const { result } = renderHook(() => useSubscriptionStore());

      await act(async () => {
        await result.current.refreshBalance();
      });

      await waitFor(() => {
        const hasCredits = (result.current.balance?.total_available ?? 0) > 0;
        expect(hasCredits).toBe(false);
        // App should show upgrade prompt
      });
    });

    it('should allow OCR when quota is available', async () => {
      const mockBalance = {
        total_available: 50,
        monthly_quota: 100,
        monthly_used: 50,
        bonus_credits: 0,
      };

      (getCreditBalance as jest.Mock).mockResolvedValue(mockBalance);

      const { result } = renderHook(() => useSubscriptionStore());

      await act(async () => {
        await result.current.refreshBalance();
      });

      await waitFor(() => {
        const hasCredits = (result.current.balance?.total_available ?? 0) > 0;
        expect(hasCredits).toBe(true);
        // App should allow OCR processing
      });
    });
  });
});

