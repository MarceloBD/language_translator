"""
Supabase database client initialization and helper functions.
"""

from functools import lru_cache
from typing import Optional
from supabase import create_client, Client

from .config import get_settings


@lru_cache()
def get_supabase_client() -> Client:
    """
    Get Supabase client with anon key (respects RLS).
    Use this for user-context operations.
    """
    settings = get_settings()
    return create_client(
        settings.supabase_url,
        settings.supabase_key
    )


@lru_cache()
def get_supabase_admin() -> Client:
    """
    Get Supabase client with service role key (bypasses RLS).
    Use this for admin operations like recording usage.
    """
    settings = get_settings()
    return create_client(
        settings.supabase_url,
        settings.supabase_service_role_key
    )


def check_supabase_connection() -> bool:
    """Check if Supabase connection is working."""
    try:
        client = get_supabase_admin()
        # Try a simple query
        client.table("users").select("id").limit(1).execute()
        return True
    except Exception:
        return False

