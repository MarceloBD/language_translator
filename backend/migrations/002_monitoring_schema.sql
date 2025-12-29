-- Monitoring and Error Tracking Schema
-- Run this migration in Supabase SQL Editor after 001_initial_schema.sql
--
-- All monitoring tables use the 'monitoring_' prefix for organization:
-- - monitoring_error_logs
-- - monitoring_system_metrics
-- - monitoring_api_analytics
-- - monitoring_health_checks
-- 
-- This groups all monitoring-related tables together when sorted alphabetically.

-- ============================================
-- ERROR LOGS TABLE (Only Unexpected Errors)
-- ============================================

CREATE TYPE error_severity AS ENUM ('low', 'medium', 'high', 'critical');
CREATE TYPE error_category AS ENUM ('system', 'database', 'external_api', 'payment', 'ocr', 'auth', 'other');

CREATE TABLE IF NOT EXISTS public.monitoring_error_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    
    -- Error classification
    severity error_severity NOT NULL,
    category error_category NOT NULL,
    error_type TEXT NOT NULL,  -- Exception class name
    error_message TEXT NOT NULL,
    
    -- Context
    endpoint TEXT,  -- API endpoint where error occurred
    method TEXT,  -- HTTP method (GET, POST, etc.)
    user_id_hash TEXT,  -- Anonymized user ID (first 8 chars of hash)
    request_id TEXT,  -- Unique request identifier
    
    -- Error details (lightweight)
    stack_trace_summary TEXT,  -- First 500 chars of stack trace
    context_data JSONB,  -- Additional context (sanitized)
    
    -- Metadata
    occurred_at TIMESTAMPTZ DEFAULT NOW(),
    resolved BOOLEAN DEFAULT FALSE,
    resolved_at TIMESTAMPTZ,
    resolved_by TEXT,
    notes TEXT,
    
    -- For grouping similar errors
    error_fingerprint TEXT,  -- Hash of error type + location
    occurrence_count INTEGER DEFAULT 1,
    first_occurred_at TIMESTAMPTZ DEFAULT NOW()
);

-- Indexes for common queries
CREATE INDEX IF NOT EXISTS idx_monitoring_error_logs_severity ON public.monitoring_error_logs(severity);
CREATE INDEX IF NOT EXISTS idx_monitoring_error_logs_category ON public.monitoring_error_logs(category);
CREATE INDEX IF NOT EXISTS idx_monitoring_error_logs_occurred_at ON public.monitoring_error_logs(occurred_at DESC);
CREATE INDEX IF NOT EXISTS idx_monitoring_error_logs_resolved ON public.monitoring_error_logs(resolved);
CREATE INDEX IF NOT EXISTS idx_monitoring_error_logs_fingerprint ON public.monitoring_error_logs(error_fingerprint);
CREATE INDEX IF NOT EXISTS idx_monitoring_error_logs_user_hash ON public.monitoring_error_logs(user_id_hash);

-- ============================================
-- SYSTEM METRICS TABLE
-- ============================================

CREATE TABLE IF NOT EXISTS public.monitoring_system_metrics (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    
    -- Metric type
    metric_name TEXT NOT NULL,  -- e.g., 'api_response_time', 'ocr_processing_time'
    metric_value NUMERIC NOT NULL,
    metric_unit TEXT,  -- e.g., 'ms', 'count', 'bytes'
    
    -- Context
    endpoint TEXT,
    user_id_hash TEXT,
    
    -- Metadata
    tags JSONB,  -- Additional tags for filtering
    recorded_at TIMESTAMPTZ DEFAULT NOW()
);

-- Indexes for metrics queries
CREATE INDEX IF NOT EXISTS idx_monitoring_system_metrics_name ON public.monitoring_system_metrics(metric_name);
CREATE INDEX IF NOT EXISTS idx_monitoring_system_metrics_recorded_at ON public.monitoring_system_metrics(recorded_at DESC);
CREATE INDEX IF NOT EXISTS idx_monitoring_system_metrics_endpoint ON public.monitoring_system_metrics(endpoint);

-- ============================================
-- HEALTH CHECK LOGS TABLE
-- ============================================

CREATE TABLE IF NOT EXISTS public.monitoring_health_checks (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    
    -- Health status
    status TEXT NOT NULL,  -- 'healthy', 'degraded', 'unhealthy'
    
    -- Component health
    tesseract_available BOOLEAN,
    openai_configured BOOLEAN,
    supabase_connected BOOLEAN,
    stripe_configured BOOLEAN,
    database_healthy BOOLEAN,
    
    -- Response times (ms)
    response_time_ms INTEGER,
    
    -- Additional info
    details JSONB,
    
    -- Metadata
    checked_at TIMESTAMPTZ DEFAULT NOW()
);

-- Index for health check queries
CREATE INDEX IF NOT EXISTS idx_monitoring_health_checks_checked_at ON public.monitoring_health_checks(checked_at DESC);
CREATE INDEX IF NOT EXISTS idx_monitoring_health_checks_status ON public.monitoring_health_checks(status);

-- ============================================
-- API USAGE ANALYTICS TABLE
-- ============================================

CREATE TABLE IF NOT EXISTS public.monitoring_api_analytics (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    
    -- Request info
    endpoint TEXT NOT NULL,
    method TEXT NOT NULL,
    status_code INTEGER NOT NULL,
    
    -- Timing
    response_time_ms INTEGER NOT NULL,
    
    -- User context (anonymized)
    user_id_hash TEXT,
    ip_address_hash TEXT,  -- Hashed IP for privacy
    
    -- Additional data
    user_agent TEXT,
    referer TEXT,
    client_version TEXT,
    client_platform TEXT,
    
    -- Metadata
    recorded_at TIMESTAMPTZ DEFAULT NOW()
);

-- Indexes for analytics
CREATE INDEX IF NOT EXISTS idx_monitoring_api_analytics_endpoint ON public.monitoring_api_analytics(endpoint);
CREATE INDEX IF NOT EXISTS idx_monitoring_api_analytics_recorded_at ON public.monitoring_api_analytics(recorded_at DESC);
CREATE INDEX IF NOT EXISTS idx_monitoring_api_analytics_status_code ON public.monitoring_api_analytics(status_code);
CREATE INDEX IF NOT EXISTS idx_monitoring_api_analytics_user_hash ON public.monitoring_api_analytics(user_id_hash);

-- ============================================
-- FUNCTIONS FOR ERROR GROUPING
-- ============================================

-- Function to increment error occurrence count if same error already exists
CREATE OR REPLACE FUNCTION public.log_error_with_grouping(
    p_severity error_severity,
    p_category error_category,
    p_error_type TEXT,
    p_error_message TEXT,
    p_endpoint TEXT,
    p_method TEXT,
    p_user_id_hash TEXT,
    p_request_id TEXT,
    p_stack_trace_summary TEXT,
    p_context_data JSONB,
    p_error_fingerprint TEXT
)
RETURNS UUID AS $$
DECLARE
    v_error_id UUID;
    v_existing_error UUID;
BEGIN
    -- Check if similar error exists in last 24 hours
    SELECT id INTO v_existing_error
    FROM public.monitoring_error_logs
    WHERE error_fingerprint = p_error_fingerprint
      AND occurred_at > NOW() - INTERVAL '24 hours'
      AND resolved = FALSE
    ORDER BY occurred_at DESC
    LIMIT 1;
    
    IF v_existing_error IS NOT NULL THEN
        -- Increment occurrence count
        UPDATE public.monitoring_error_logs
        SET 
            occurrence_count = occurrence_count + 1,
            occurred_at = NOW()  -- Update to most recent occurrence
        WHERE id = v_existing_error;
        
        RETURN v_existing_error;
    ELSE
        -- Insert new error log
        INSERT INTO public.monitoring_error_logs (
            severity, category, error_type, error_message,
            endpoint, method, user_id_hash, request_id,
            stack_trace_summary, context_data, error_fingerprint
        ) VALUES (
            p_severity, p_category, p_error_type, p_error_message,
            p_endpoint, p_method, p_user_id_hash, p_request_id,
            p_stack_trace_summary, p_context_data, p_error_fingerprint
        )
        RETURNING id INTO v_error_id;
        
        RETURN v_error_id;
    END IF;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Function to get error statistics
CREATE OR REPLACE FUNCTION public.get_error_stats(
    p_hours INTEGER DEFAULT 24
)
RETURNS TABLE (
    category error_category,
    severity error_severity,
    error_count BIGINT,
    unique_errors BIGINT,
    total_occurrences BIGINT
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        e.category,
        e.severity,
        COUNT(*)::BIGINT as error_count,
        COUNT(DISTINCT e.error_fingerprint)::BIGINT as unique_errors,
        SUM(e.occurrence_count)::BIGINT as total_occurrences
    FROM public.monitoring_error_logs e
    WHERE e.occurred_at > NOW() - (p_hours || ' hours')::INTERVAL
    GROUP BY e.category, e.severity
    ORDER BY total_occurrences DESC;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Function to clean up old logs (call via cron)
CREATE OR REPLACE FUNCTION public.cleanup_old_monitoring_data()
RETURNS void AS $$
BEGIN
    -- Keep error logs for 90 days (but keep critical errors longer)
    DELETE FROM public.monitoring_error_logs
    WHERE occurred_at < NOW() - INTERVAL '90 days'
      AND severity != 'critical';
    
    -- Keep metrics for 30 days
    DELETE FROM public.monitoring_system_metrics
    WHERE recorded_at < NOW() - INTERVAL '30 days';
    
    -- Keep health checks for 30 days
    DELETE FROM public.monitoring_health_checks
    WHERE checked_at < NOW() - INTERVAL '30 days';
    
    -- Keep API analytics for 60 days
    DELETE FROM public.monitoring_api_analytics
    WHERE recorded_at < NOW() - INTERVAL '60 days';
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- ============================================
-- ROW LEVEL SECURITY POLICIES
-- ============================================

-- Enable RLS on all monitoring tables
ALTER TABLE public.monitoring_error_logs ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.monitoring_system_metrics ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.monitoring_health_checks ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.monitoring_api_analytics ENABLE ROW LEVEL SECURITY;

-- Service role can manage all monitoring data
CREATE POLICY "Service role can manage error logs"
    ON public.monitoring_error_logs FOR ALL
    USING (auth.jwt()->>'role' = 'service_role');

CREATE POLICY "Service role can manage system metrics"
    ON public.monitoring_system_metrics FOR ALL
    USING (auth.jwt()->>'role' = 'service_role');

CREATE POLICY "Service role can manage health checks"
    ON public.monitoring_health_checks FOR ALL
    USING (auth.jwt()->>'role' = 'service_role');

CREATE POLICY "Service role can manage API analytics"
    ON public.monitoring_api_analytics FOR ALL
    USING (auth.jwt()->>'role' = 'service_role');

-- Admin users can view monitoring data (optional - add admin role if needed)
-- CREATE POLICY "Admins can view error logs"
--     ON public.error_logs FOR SELECT
--     USING (auth.jwt()->>'role' = 'admin');

-- ============================================
-- VIEWS FOR COMMON QUERIES
-- ============================================

-- Recent critical errors
CREATE OR REPLACE VIEW public.monitoring_recent_critical_errors AS
SELECT 
    id,
    severity,
    category,
    error_type,
    error_message,
    endpoint,
    user_id_hash,
    request_id,
    occurrence_count,
    first_occurred_at,
    occurred_at,
    resolved
FROM public.monitoring_error_logs
WHERE severity IN ('high', 'critical')
  AND occurred_at > NOW() - INTERVAL '24 hours'
ORDER BY occurred_at DESC;

-- Error trends (hourly)
CREATE OR REPLACE VIEW public.monitoring_error_trends_hourly AS
SELECT 
    DATE_TRUNC('hour', occurred_at) as hour,
    category,
    severity,
    COUNT(*) as error_count,
    SUM(occurrence_count) as total_occurrences
FROM public.monitoring_error_logs
WHERE occurred_at > NOW() - INTERVAL '7 days'
GROUP BY DATE_TRUNC('hour', occurred_at), category, severity
ORDER BY hour DESC;

-- System health overview
CREATE OR REPLACE VIEW public.monitoring_system_health_overview AS
SELECT 
    status,
    tesseract_available,
    openai_configured,
    supabase_connected,
    stripe_configured,
    database_healthy,
    response_time_ms,
    checked_at
FROM public.monitoring_health_checks
ORDER BY checked_at DESC
LIMIT 100;

-- API performance by endpoint
CREATE OR REPLACE VIEW public.monitoring_api_performance_by_endpoint AS
SELECT 
    endpoint,
    method,
    COUNT(*) as request_count,
    AVG(response_time_ms) as avg_response_time_ms,
    MIN(response_time_ms) as min_response_time_ms,
    MAX(response_time_ms) as max_response_time_ms,
    PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY response_time_ms) as p50_response_time_ms,
    PERCENTILE_CONT(0.95) WITHIN GROUP (ORDER BY response_time_ms) as p95_response_time_ms,
    PERCENTILE_CONT(0.99) WITHIN GROUP (ORDER BY response_time_ms) as p99_response_time_ms,
    COUNT(*) FILTER (WHERE status_code >= 500) as error_count,
    COUNT(*) FILTER (WHERE status_code >= 500)::FLOAT / NULLIF(COUNT(*), 0) * 100 as error_rate_percent
FROM public.monitoring_api_analytics
WHERE recorded_at > NOW() - INTERVAL '24 hours'
GROUP BY endpoint, method
ORDER BY request_count DESC;

