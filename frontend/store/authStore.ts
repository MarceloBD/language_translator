/**
 * Authentication state management using Zustand
 */

import { create } from 'zustand';
import { Session, User } from '@supabase/supabase-js';
import {
  signInWithGoogle,
  signInWithApple,
  signOut as authSignOut,
  getSession,
  getCurrentUser,
  refreshSession,
} from '@/services/auth';
import { supabase } from '@/services/supabase';

interface AuthState {
  // State
  user: User | null;
  session: Session | null;
  isLoading: boolean;
  isAuthenticated: boolean;
  error: string | null;
  
  // Actions
  initialize: () => Promise<void>;
  signInWithGoogle: () => Promise<boolean>;
  signInWithApple: () => Promise<boolean>;
  signOut: () => Promise<void>;
  clearError: () => void;
  refreshSession: () => Promise<void>;
}

export const useAuthStore = create<AuthState>((set, get) => ({
  // Initial state
  user: null,
  session: null,
  isLoading: true,
  isAuthenticated: false,
  error: null,
  
  // Initialize auth state
  initialize: async () => {
    set({ isLoading: true, error: null });
    
    try {
      // Get existing session
      const session = await getSession();
      const user = await getCurrentUser();
      
      set({
        session,
        user,
        isAuthenticated: !!session && !!user,
        isLoading: false,
      });
      
      // Set up auth state listener
      supabase.auth.onAuthStateChange((event, newSession) => {
        // SECURITY FIX: No sensitive logging in production
        if (__DEV__) {
          console.log('Auth state changed:', event);
        }
        
        if (event === 'SIGNED_IN' && newSession) {
          set({
            session: newSession,
            user: newSession.user,
            isAuthenticated: true,
          });
        } else if (event === 'SIGNED_OUT') {
          set({
            session: null,
            user: null,
            isAuthenticated: false,
          });
        } else if (event === 'TOKEN_REFRESHED' && newSession) {
          set({
            session: newSession,
          });
        }
      });
    } catch (error) {
      // SECURITY FIX: Sanitized error logging
      if (__DEV__) {
        console.error('Auth initialization failed:', error);
      }
      set({
        isLoading: false,
        error: 'Failed to initialize authentication',
      });
    }
  },
  
  // Sign in with Google
  signInWithGoogle: async () => {
    set({ isLoading: true, error: null });
    
    const result = await signInWithGoogle();
    
    if (result.success) {
      set({
        user: result.user || null,
        session: result.session || null,
        isAuthenticated: true,
        isLoading: false,
      });
      return true;
    }
    
    set({
      error: result.error || 'Sign in failed',
      isLoading: false,
    });
    return false;
  },
  
  // Sign in with Apple
  signInWithApple: async () => {
    set({ isLoading: true, error: null });
    
    const result = await signInWithApple();
    
    if (result.success) {
      set({
        user: result.user || null,
        session: result.session || null,
        isAuthenticated: true,
        isLoading: false,
      });
      return true;
    }
    
    set({
      error: result.error || 'Sign in failed',
      isLoading: false,
    });
    return false;
  },
  
  // Sign out
  signOut: async () => {
    set({ isLoading: true, error: null });
    
    const result = await authSignOut();
    
    if (result.success) {
      set({
        user: null,
        session: null,
        isAuthenticated: false,
        isLoading: false,
      });
    } else {
      set({
        error: result.error || 'Sign out failed',
        isLoading: false,
      });
    }
  },
  
  // Clear error
  clearError: () => {
    set({ error: null });
  },
  
  // Refresh session
  refreshSession: async () => {
    const newSession = await refreshSession();
    if (newSession) {
      set({ session: newSession });
    }
  },
}));

