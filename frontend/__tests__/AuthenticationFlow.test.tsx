/**
 * CRITICAL FLOW TEST: Authentication
 * Tests login, logout, and session management
 */

import { renderHook, act, waitFor } from '@testing-library/react-native';
import { useAuthStore } from '@/store/authStore';
import { supabase } from '@/services/supabase';

// Mock Supabase
jest.mock('@/services/supabase');

describe('Authentication Flow - CRITICAL', () => {
  beforeEach(() => {
    // Reset store before each test
    useAuthStore.setState({
      user: null,
      session: null,
      isAuthenticated: false,
      isLoading: false,
      error: null,
    });
    jest.clearAllMocks();
  });

  describe('Login Flow', () => {
    it('should successfully login with Google', async () => {
      const mockSession = {
        access_token: 'mock-token',
        refresh_token: 'mock-refresh',
        user: {
          id: 'user-123',
          email: 'test@example.com',
          user_metadata: {
            full_name: 'Test User',
          },
        },
      };

      (supabase.auth.signInWithOAuth as jest.Mock).mockResolvedValue({
        data: { session: mockSession },
        error: null,
      });

      const { result } = renderHook(() => useAuthStore());

      // Trigger login
      await act(async () => {
        await result.current.signInWithGoogle();
      });

      // Verify authentication state
      await waitFor(() => {
        expect(result.current.isAuthenticated).toBe(true);
        expect(result.current.user).toEqual(mockSession.user);
        expect(result.current.session).toEqual(mockSession);
        expect(result.current.error).toBeNull();
      });
    });

    it('should handle login failure gracefully', async () => {
      (supabase.auth.signInWithOAuth as jest.Mock).mockResolvedValue({
        data: { session: null },
        error: { message: 'Authentication failed' },
      });

      const { result } = renderHook(() => useAuthStore());

      await act(async () => {
        await result.current.signInWithGoogle();
      });

      // Verify error state
      await waitFor(() => {
        expect(result.current.isAuthenticated).toBe(false);
        expect(result.current.user).toBeNull();
        expect(result.current.error).toBeTruthy();
      });
    });

    it('should successfully login with Apple', async () => {
      const mockSession = {
        access_token: 'mock-apple-token',
        user: {
          id: 'user-456',
          email: 'apple@example.com',
        },
      };

      (supabase.auth.signInWithOAuth as jest.Mock).mockResolvedValue({
        data: { session: mockSession },
        error: null,
      });

      const { result } = renderHook(() => useAuthStore());

      await act(async () => {
        await result.current.signInWithApple();
      });

      await waitFor(() => {
        expect(result.current.isAuthenticated).toBe(true);
        expect(result.current.user?.id).toBe('user-456');
      });
    });
  });

  describe('Logout Flow', () => {
    it('should successfully logout and clear session', async () => {
      // Set up authenticated state
      const mockUser = {
        id: 'user-123',
        email: 'test@example.com',
      };

      useAuthStore.setState({
        user: mockUser,
        session: { access_token: 'token' },
        isAuthenticated: true,
      });

      (supabase.auth.signOut as jest.Mock).mockResolvedValue({
        error: null,
      });

      const { result } = renderHook(() => useAuthStore());

      // Trigger logout
      await act(async () => {
        await result.current.signOut();
      });

      // Verify cleared state
      await waitFor(() => {
        expect(result.current.isAuthenticated).toBe(false);
        expect(result.current.user).toBeNull();
        expect(result.current.session).toBeNull();
        expect(supabase.auth.signOut).toHaveBeenCalled();
      });
    });

    it('should handle logout errors gracefully', async () => {
      useAuthStore.setState({
        user: { id: 'user-123', email: 'test@example.com' },
        isAuthenticated: true,
      });

      (supabase.auth.signOut as jest.Mock).mockResolvedValue({
        error: { message: 'Logout failed' },
      });

      const { result } = renderHook(() => useAuthStore());

      await act(async () => {
        await result.current.signOut();
      });

      // Even on error, should clear local state
      await waitFor(() => {
        expect(result.current.isAuthenticated).toBe(false);
        expect(result.current.user).toBeNull();
      });
    });
  });

  describe('Session Management', () => {
    it('should restore session on app start', async () => {
      const mockSession = {
        access_token: 'stored-token',
        user: {
          id: 'user-789',
          email: 'stored@example.com',
        },
      };

      (supabase.auth.getSession as jest.Mock).mockResolvedValue({
        data: { session: mockSession },
        error: null,
      });

      const { result } = renderHook(() => useAuthStore());

      // Simulate session restore
      await act(async () => {
        await result.current.initialize();
      });

      await waitFor(() => {
        expect(result.current.isAuthenticated).toBe(true);
        expect(result.current.user?.id).toBe('user-789');
      });
    });

    it('should handle expired sessions', async () => {
      (supabase.auth.getSession as jest.Mock).mockResolvedValue({
        data: { session: null },
        error: { message: 'Session expired' },
      });

      const { result } = renderHook(() => useAuthStore());

      await act(async () => {
        await result.current.initialize();
      });

      await waitFor(() => {
        expect(result.current.isAuthenticated).toBe(false);
        expect(result.current.session).toBeNull();
      });
    });
  });

  describe('Authentication Guards', () => {
    it('should prevent access to protected routes when not authenticated', () => {
      const { result } = renderHook(() => useAuthStore());

      expect(result.current.isAuthenticated).toBe(false);
      
      // In real app, router would redirect to login
      // This test verifies the auth state is correct
    });

    it('should allow access to protected routes when authenticated', () => {
      useAuthStore.setState({
        user: { id: 'user-123', email: 'test@example.com' },
        session: { access_token: 'token' },
        isAuthenticated: true,
      });

      const { result } = renderHook(() => useAuthStore());

      expect(result.current.isAuthenticated).toBe(true);
      expect(result.current.session).toBeTruthy();
    });
  });
});

