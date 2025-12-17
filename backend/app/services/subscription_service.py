"""
Subscription service for managing user subscriptions and quotas.
"""

from typing import Optional, Tuple
from datetime import datetime

from ..database import get_supabase_admin
from ..config import get_settings, PLANS, CREDIT_PACKS
from ..models import (
    SubscriptionTier,
    SubscriptionStatus,
    SubscriptionInfo,
    CreditBalance,
    SubscriptionPlan,
    CreditPack,
)


def get_subscription(user_id: str) -> Optional[SubscriptionInfo]:
    """
    Get user's subscription information.
    
    Args:
        user_id: The user's UUID
        
    Returns:
        SubscriptionInfo if found
    """
    supabase = get_supabase_admin()
    
    response = supabase.table("subscriptions").select("*").eq("user_id", user_id).single().execute()
    
    if not response.data:
        return None
    
    data = response.data
    return SubscriptionInfo(
        tier=SubscriptionTier(data["tier"]),
        status=SubscriptionStatus(data["status"]),
        stripe_customer_id=data.get("stripe_customer_id"),
        current_period_start=data.get("current_period_start"),
        current_period_end=data.get("current_period_end"),
        cancel_at_period_end=data.get("cancel_at_period_end", False)
    )


def get_credit_balance(user_id: str) -> CreditBalance:
    """
    Get user's credit balance.
    
    Args:
        user_id: The user's UUID
        
    Returns:
        CreditBalance with current balance information
    """
    supabase = get_supabase_admin()
    
    response = supabase.table("credit_balances").select("*").eq("user_id", user_id).single().execute()
    
    if not response.data:
        # Return default free tier balance
        return CreditBalance(
            monthly_quota=5,
            monthly_used=0,
            monthly_remaining=5,
            bonus_credits=0,
            total_available=5,
            monthly_reset_at=None
        )
    
    data = response.data
    monthly_remaining = max(0, data["monthly_quota"] - data["monthly_used"])
    
    return CreditBalance(
        monthly_quota=data["monthly_quota"],
        monthly_used=data["monthly_used"],
        monthly_remaining=monthly_remaining,
        bonus_credits=data["bonus_credits"],
        total_available=monthly_remaining + data["bonus_credits"],
        monthly_reset_at=data.get("monthly_reset_at")
    )


def check_user_credits(user_id: str, pages_needed: int = 1) -> Tuple[bool, CreditBalance]:
    """
    Check if user has enough credits for an operation.
    
    Args:
        user_id: The user's UUID
        pages_needed: Number of pages required
        
    Returns:
        Tuple of (has_enough, current_balance)
    """
    balance = get_credit_balance(user_id)
    has_enough = balance.total_available >= pages_needed
    return has_enough, balance


def consume_credits(user_id: str, pages: int = 1) -> Tuple[bool, CreditBalance]:
    """
    Consume credits for a translation.
    Uses database function for atomic operation.
    
    Args:
        user_id: The user's UUID
        pages: Number of pages to consume
        
    Returns:
        Tuple of (success, updated_balance)
    """
    supabase = get_supabase_admin()
    
    # Call the database function
    response = supabase.rpc("consume_credits", {
        "p_user_id": user_id,
        "p_pages": pages
    }).execute()
    
    success = response.data if response.data is not None else False
    balance = get_credit_balance(user_id)
    
    return success, balance


def estimate_pages(text: str) -> int:
    """
    Estimate number of pages from text length.
    
    Args:
        text: The extracted/translated text
        
    Returns:
        Estimated number of pages (minimum 1)
    """
    settings = get_settings()
    characters = len(text)
    pages = max(1, (characters + settings.characters_per_page - 1) // settings.characters_per_page)
    return pages


def record_usage(
    user_id: str,
    pages_used: int,
    source_language: Optional[str] = None,
    target_language: Optional[str] = None,
    ocr_quality: Optional[float] = None,
    translation_confidence: Optional[float] = None,
    original_text: Optional[str] = None,
    translated_text: Optional[str] = None,
    processing_time_ms: Optional[int] = None
) -> bool:
    """
    Record a usage event.
    
    Args:
        user_id: The user's UUID
        pages_used: Number of pages consumed
        source_language: Detected source language
        target_language: Target translation language
        ocr_quality: OCR quality score
        translation_confidence: Translation confidence score
        original_text: Full original text (will be truncated)
        translated_text: Full translated text (will be truncated)
        processing_time_ms: Processing time in milliseconds
        
    Returns:
        True if recorded successfully
    """
    supabase = get_supabase_admin()
    
    # Truncate text previews
    original_preview = original_text[:500] if original_text else None
    translated_preview = translated_text[:500] if translated_text else None
    
    try:
        supabase.table("usage_records").insert({
            "user_id": user_id,
            "pages_used": pages_used,
            "source_language": source_language,
            "target_language": target_language,
            "ocr_quality": ocr_quality,
            "translation_confidence": translation_confidence,
            "original_text_preview": original_preview,
            "translated_text_preview": translated_preview,
            "character_count": len(original_text) if original_text else None,
            "processing_time_ms": processing_time_ms
        }).execute()
        return True
    except Exception:
        return False


def update_subscription_tier(
    user_id: str,
    tier: SubscriptionTier,
    stripe_customer_id: Optional[str] = None,
    stripe_subscription_id: Optional[str] = None,
    period_start: Optional[str] = None,
    period_end: Optional[str] = None
) -> bool:
    """
    Update user's subscription tier.
    
    Args:
        user_id: The user's UUID
        tier: New subscription tier
        stripe_customer_id: Stripe customer ID
        stripe_subscription_id: Stripe subscription ID
        period_start: Subscription period start
        period_end: Subscription period end
        
    Returns:
        True if updated successfully
    """
    supabase = get_supabase_admin()
    settings = get_settings()
    
    # Get quota for tier
    quota_map = {
        SubscriptionTier.FREE: settings.quota_free,
        SubscriptionTier.BASIC: settings.quota_basic,
        SubscriptionTier.PRO: settings.quota_pro,
    }
    new_quota = quota_map.get(tier, settings.quota_free)
    
    try:
        # Update subscription
        update_data = {
            "tier": tier.value,
            "status": "active"
        }
        if stripe_customer_id:
            update_data["stripe_customer_id"] = stripe_customer_id
        if stripe_subscription_id:
            update_data["stripe_subscription_id"] = stripe_subscription_id
        if period_start:
            update_data["current_period_start"] = period_start
        if period_end:
            update_data["current_period_end"] = period_end
        
        supabase.table("subscriptions").update(update_data).eq("user_id", user_id).execute()
        
        # Update credit balance quota
        supabase.table("credit_balances").update({
            "monthly_quota": new_quota
        }).eq("user_id", user_id).execute()
        
        # Record transaction
        supabase.table("credit_transactions").insert({
            "user_id": user_id,
            "transaction_type": "subscription_quota",
            "pages": new_quota,
            "description": f"Subscription updated to {tier.value}"
        }).execute()
        
        return True
    except Exception:
        return False


def add_bonus_credits(user_id: str, pages: int, description: str, payment_intent_id: Optional[str] = None, amount_cents: Optional[int] = None) -> bool:
    """
    Add bonus credits to user's balance.
    
    Args:
        user_id: The user's UUID
        pages: Number of pages to add
        description: Transaction description
        payment_intent_id: Stripe payment intent ID
        amount_cents: Amount paid in cents
        
    Returns:
        True if added successfully
    """
    supabase = get_supabase_admin()
    
    try:
        # Update balance
        current = supabase.table("credit_balances").select("bonus_credits").eq("user_id", user_id).single().execute()
        
        if current.data:
            new_credits = current.data["bonus_credits"] + pages
            supabase.table("credit_balances").update({
                "bonus_credits": new_credits
            }).eq("user_id", user_id).execute()
        
        # Record transaction
        supabase.table("credit_transactions").insert({
            "user_id": user_id,
            "transaction_type": "credit_purchase",
            "pages": pages,
            "amount_cents": amount_cents,
            "stripe_payment_intent_id": payment_intent_id,
            "description": description
        }).execute()
        
        return True
    except Exception:
        return False


def get_available_plans() -> list[SubscriptionPlan]:
    """Get list of available subscription plans."""
    plans = []
    
    for tier, config in PLANS.items():
        price_display = "Free" if config["price_cents"] == 0 else f"${config['price_cents'] / 100:.2f}/month"
        
        features = []
        if tier == "free":
            features = ["5 pages/month", "Basic OCR", "All languages"]
        elif tier == "basic":
            features = ["100 pages/month", "Enhanced OCR", "All languages", "Priority processing"]
        elif tier == "pro":
            features = ["500 pages/month", "Enhanced OCR", "All languages", "Priority processing", "API access"]
        
        plans.append(SubscriptionPlan(
            tier=SubscriptionTier(tier),
            name=config["name"],
            monthly_pages=config["monthly_pages"],
            price_cents=config["price_cents"],
            price_display=price_display,
            features=features
        ))
    
    return plans


def get_available_credit_packs() -> list[CreditPack]:
    """Get list of available credit packs."""
    packs = []
    
    for pack_id, config in CREDIT_PACKS.items():
        packs.append(CreditPack(
            pack_id=pack_id,
            name=config["name"],
            pages=config["pages"],
            price_cents=config["price_cents"],
            price_display=f"${config['price_cents'] / 100:.2f}"
        ))
    
    return packs

