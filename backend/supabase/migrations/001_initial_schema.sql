-- OCR Translation System Database Schema
-- Run this migration in Supabase SQL Editor

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ============================================
-- USERS TABLE (extends Supabase auth.users)
-- ============================================

CREATE TABLE IF NOT EXISTS public.users (
    id UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
    email TEXT NOT NULL,
    full_name TEXT,
    avatar_url TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Index for email lookups
CREATE INDEX IF NOT EXISTS idx_users_email ON public.users(email);

-- ============================================
-- SUBSCRIPTIONS TABLE
-- ============================================

CREATE TYPE subscription_tier AS ENUM ('free', 'basic', 'pro');
CREATE TYPE subscription_status AS ENUM ('active', 'canceled', 'past_due', 'trialing');

CREATE TABLE IF NOT EXISTS public.subscriptions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES public.users(id) ON DELETE CASCADE,
    stripe_customer_id TEXT,
    stripe_subscription_id TEXT,
    tier subscription_tier NOT NULL DEFAULT 'free',
    status subscription_status NOT NULL DEFAULT 'active',
    current_period_start TIMESTAMPTZ,
    current_period_end TIMESTAMPTZ,
    cancel_at_period_end BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    
    CONSTRAINT unique_user_subscription UNIQUE(user_id)
);

-- Indexes for common queries
CREATE INDEX IF NOT EXISTS idx_subscriptions_user_id ON public.subscriptions(user_id);
CREATE INDEX IF NOT EXISTS idx_subscriptions_stripe_customer ON public.subscriptions(stripe_customer_id);
CREATE INDEX IF NOT EXISTS idx_subscriptions_stripe_subscription ON public.subscriptions(stripe_subscription_id);

-- ============================================
-- CREDIT BALANCES TABLE
-- ============================================

CREATE TABLE IF NOT EXISTS public.credit_balances (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES public.users(id) ON DELETE CASCADE,
    monthly_quota INTEGER NOT NULL DEFAULT 5,
    monthly_used INTEGER NOT NULL DEFAULT 0,
    monthly_reset_at TIMESTAMPTZ NOT NULL DEFAULT (DATE_TRUNC('month', NOW()) + INTERVAL '1 month'),
    bonus_credits INTEGER NOT NULL DEFAULT 0,
    total_lifetime_pages INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    
    CONSTRAINT unique_user_balance UNIQUE(user_id)
);

-- Index for user lookups
CREATE INDEX IF NOT EXISTS idx_credit_balances_user_id ON public.credit_balances(user_id);

-- ============================================
-- CREDIT TRANSACTIONS TABLE
-- ============================================

CREATE TYPE transaction_type AS ENUM ('subscription_quota', 'credit_purchase', 'usage', 'refund', 'bonus');

CREATE TABLE IF NOT EXISTS public.credit_transactions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES public.users(id) ON DELETE CASCADE,
    transaction_type transaction_type NOT NULL,
    pages INTEGER NOT NULL,
    amount_cents INTEGER,
    stripe_payment_intent_id TEXT,
    description TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Indexes for transaction queries
CREATE INDEX IF NOT EXISTS idx_credit_transactions_user_id ON public.credit_transactions(user_id);
CREATE INDEX IF NOT EXISTS idx_credit_transactions_created_at ON public.credit_transactions(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_credit_transactions_stripe_payment ON public.credit_transactions(stripe_payment_intent_id);

-- ============================================
-- USAGE RECORDS TABLE
-- ============================================

CREATE TABLE IF NOT EXISTS public.usage_records (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES public.users(id) ON DELETE CASCADE,
    pages_used INTEGER NOT NULL DEFAULT 1,
    source_language TEXT,
    target_language TEXT,
    ocr_quality DECIMAL(3, 2),
    translation_confidence DECIMAL(3, 2),
    original_text_preview TEXT,
    translated_text_preview TEXT,
    character_count INTEGER,
    processing_time_ms INTEGER,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Indexes for usage queries
CREATE INDEX IF NOT EXISTS idx_usage_records_user_id ON public.usage_records(user_id);
CREATE INDEX IF NOT EXISTS idx_usage_records_created_at ON public.usage_records(created_at DESC);

-- ============================================
-- FUNCTIONS
-- ============================================

-- Function to automatically create user profile on signup
CREATE OR REPLACE FUNCTION public.handle_new_user()
RETURNS TRIGGER AS $$
BEGIN
    -- Create user profile
    INSERT INTO public.users (id, email, full_name, avatar_url)
    VALUES (
        NEW.id,
        NEW.email,
        COALESCE(NEW.raw_user_meta_data->>'full_name', NEW.raw_user_meta_data->>'name'),
        NEW.raw_user_meta_data->>'avatar_url'
    );
    
    -- Create free subscription
    INSERT INTO public.subscriptions (user_id, tier, status)
    VALUES (NEW.id, 'free', 'active');
    
    -- Create credit balance with free tier quota
    INSERT INTO public.credit_balances (user_id, monthly_quota, monthly_used, bonus_credits)
    VALUES (NEW.id, 5, 0, 0);
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Trigger for new user signup
DROP TRIGGER IF EXISTS on_auth_user_created ON auth.users;
CREATE TRIGGER on_auth_user_created
    AFTER INSERT ON auth.users
    FOR EACH ROW EXECUTE FUNCTION public.handle_new_user();

-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION public.update_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Apply updated_at triggers
CREATE TRIGGER update_users_updated_at
    BEFORE UPDATE ON public.users
    FOR EACH ROW EXECUTE FUNCTION public.update_updated_at();

CREATE TRIGGER update_subscriptions_updated_at
    BEFORE UPDATE ON public.subscriptions
    FOR EACH ROW EXECUTE FUNCTION public.update_updated_at();

CREATE TRIGGER update_credit_balances_updated_at
    BEFORE UPDATE ON public.credit_balances
    FOR EACH ROW EXECUTE FUNCTION public.update_updated_at();

-- Function to reset monthly usage (call via cron job)
CREATE OR REPLACE FUNCTION public.reset_monthly_usage()
RETURNS void AS $$
BEGIN
    UPDATE public.credit_balances
    SET 
        monthly_used = 0,
        monthly_reset_at = DATE_TRUNC('month', NOW()) + INTERVAL '1 month',
        updated_at = NOW()
    WHERE monthly_reset_at <= NOW();
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Function to check if user has available credits
CREATE OR REPLACE FUNCTION public.check_user_credits(p_user_id UUID)
RETURNS TABLE (
    has_credits BOOLEAN,
    remaining_monthly INTEGER,
    bonus_credits INTEGER,
    total_available INTEGER
) AS $$
DECLARE
    v_balance public.credit_balances%ROWTYPE;
BEGIN
    SELECT * INTO v_balance FROM public.credit_balances WHERE user_id = p_user_id;
    
    IF NOT FOUND THEN
        RETURN QUERY SELECT FALSE, 0, 0, 0;
        RETURN;
    END IF;
    
    RETURN QUERY SELECT 
        (v_balance.monthly_quota - v_balance.monthly_used + v_balance.bonus_credits) > 0,
        GREATEST(0, v_balance.monthly_quota - v_balance.monthly_used),
        v_balance.bonus_credits,
        GREATEST(0, v_balance.monthly_quota - v_balance.monthly_used) + v_balance.bonus_credits;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Function to consume credits
CREATE OR REPLACE FUNCTION public.consume_credits(
    p_user_id UUID,
    p_pages INTEGER DEFAULT 1
)
RETURNS BOOLEAN AS $$
DECLARE
    v_balance public.credit_balances%ROWTYPE;
    v_remaining_monthly INTEGER;
    v_to_deduct_monthly INTEGER;
    v_to_deduct_bonus INTEGER;
BEGIN
    SELECT * INTO v_balance FROM public.credit_balances WHERE user_id = p_user_id FOR UPDATE;
    
    IF NOT FOUND THEN
        RETURN FALSE;
    END IF;
    
    -- Calculate remaining monthly credits
    v_remaining_monthly := GREATEST(0, v_balance.monthly_quota - v_balance.monthly_used);
    
    -- Check if enough credits available
    IF (v_remaining_monthly + v_balance.bonus_credits) < p_pages THEN
        RETURN FALSE;
    END IF;
    
    -- Deduct from monthly first, then bonus
    v_to_deduct_monthly := LEAST(p_pages, v_remaining_monthly);
    v_to_deduct_bonus := p_pages - v_to_deduct_monthly;
    
    -- Update balance
    UPDATE public.credit_balances
    SET 
        monthly_used = monthly_used + v_to_deduct_monthly,
        bonus_credits = bonus_credits - v_to_deduct_bonus,
        total_lifetime_pages = total_lifetime_pages + p_pages,
        updated_at = NOW()
    WHERE user_id = p_user_id;
    
    -- Record transaction
    INSERT INTO public.credit_transactions (user_id, transaction_type, pages, description)
    VALUES (p_user_id, 'usage', -p_pages, 'Translation usage');
    
    RETURN TRUE;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- ============================================
-- ROW LEVEL SECURITY POLICIES
-- ============================================

-- Enable RLS on all tables
ALTER TABLE public.users ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.subscriptions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.credit_balances ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.credit_transactions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.usage_records ENABLE ROW LEVEL SECURITY;

-- Users policies
CREATE POLICY "Users can view own profile"
    ON public.users FOR SELECT
    USING (auth.uid() = id);

CREATE POLICY "Users can update own profile"
    ON public.users FOR UPDATE
    USING (auth.uid() = id);

-- Subscriptions policies
CREATE POLICY "Users can view own subscription"
    ON public.subscriptions FOR SELECT
    USING (auth.uid() = user_id);

-- Credit balances policies
CREATE POLICY "Users can view own balance"
    ON public.credit_balances FOR SELECT
    USING (auth.uid() = user_id);

-- Credit transactions policies
CREATE POLICY "Users can view own transactions"
    ON public.credit_transactions FOR SELECT
    USING (auth.uid() = user_id);

-- Usage records policies
CREATE POLICY "Users can view own usage"
    ON public.usage_records FOR SELECT
    USING (auth.uid() = user_id);

-- Service role policies (for backend operations)
-- These allow the backend service to perform operations

CREATE POLICY "Service role can manage all users"
    ON public.users FOR ALL
    USING (auth.jwt()->>'role' = 'service_role');

CREATE POLICY "Service role can manage all subscriptions"
    ON public.subscriptions FOR ALL
    USING (auth.jwt()->>'role' = 'service_role');

CREATE POLICY "Service role can manage all balances"
    ON public.credit_balances FOR ALL
    USING (auth.jwt()->>'role' = 'service_role');

CREATE POLICY "Service role can manage all transactions"
    ON public.credit_transactions FOR ALL
    USING (auth.jwt()->>'role' = 'service_role');

CREATE POLICY "Service role can manage all usage"
    ON public.usage_records FOR ALL
    USING (auth.jwt()->>'role' = 'service_role');

