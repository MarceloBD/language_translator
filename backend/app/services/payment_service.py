"""
Payment service for Stripe integration.
"""

from typing import Optional
import stripe

from ..config import get_settings, PLANS, CREDIT_PACKS
from ..database import get_supabase_admin
from ..models import SubscriptionTier


def init_stripe():
    """Initialize Stripe with API key."""
    settings = get_settings()
    stripe.api_key = settings.stripe_secret_key


def get_or_create_customer(user_id: str, email: str) -> str:
    """
    Get or create a Stripe customer for a user.
    
    Args:
        user_id: The user's UUID
        email: The user's email
        
    Returns:
        Stripe customer ID
    """
    init_stripe()
    supabase = get_supabase_admin()
    
    # Check if customer already exists
    sub_response = supabase.table("subscriptions").select("stripe_customer_id").eq("user_id", user_id).single().execute()
    
    if sub_response.data and sub_response.data.get("stripe_customer_id"):
        return sub_response.data["stripe_customer_id"]
    
    # Create new customer
    customer = stripe.Customer.create(
        email=email,
        metadata={"user_id": user_id}
    )
    
    # Update subscription record
    supabase.table("subscriptions").update({
        "stripe_customer_id": customer.id
    }).eq("user_id", user_id).execute()
    
    return customer.id


def create_subscription_checkout(
    user_id: str,
    email: str,
    tier: SubscriptionTier,
    success_url: str,
    cancel_url: str
) -> dict:
    """
    Create a Stripe checkout session for subscription.
    
    Args:
        user_id: The user's UUID
        email: The user's email
        tier: The subscription tier
        success_url: URL to redirect on success
        cancel_url: URL to redirect on cancel
        
    Returns:
        Dict with checkout_url and session_id
    """
    init_stripe()
    settings = get_settings()
    
    # Get price ID for tier
    price_id_map = {
        SubscriptionTier.BASIC: settings.stripe_price_basic_monthly,
        SubscriptionTier.PRO: settings.stripe_price_pro_monthly,
    }
    
    price_id = price_id_map.get(tier)
    if not price_id:
        raise ValueError(f"No price ID configured for tier: {tier}")
    
    # Get or create customer
    customer_id = get_or_create_customer(user_id, email)
    
    # Create checkout session
    session = stripe.checkout.Session.create(
        customer=customer_id,
        mode="subscription",
        line_items=[{
            "price": price_id,
            "quantity": 1,
        }],
        success_url=success_url + "?session_id={CHECKOUT_SESSION_ID}",
        cancel_url=cancel_url,
        metadata={
            "user_id": user_id,
            "tier": tier.value,
        },
        subscription_data={
            "metadata": {
                "user_id": user_id,
                "tier": tier.value,
            }
        },
        payment_method_types=["card"],
        allow_promotion_codes=True,
    )
    
    return {
        "checkout_url": session.url,
        "session_id": session.id
    }


def create_credit_purchase_checkout(
    user_id: str,
    email: str,
    pack_id: str,
    success_url: str,
    cancel_url: str
) -> dict:
    """
    Create a Stripe checkout session for credit pack purchase.
    
    Args:
        user_id: The user's UUID
        email: The user's email
        pack_id: The credit pack ID (standard or pro)
        success_url: URL to redirect on success
        cancel_url: URL to redirect on cancel
        
    Returns:
        Dict with checkout_url and session_id
    """
    init_stripe()
    settings = get_settings()
    
    # Get price ID for pack
    price_id_map = {
        "standard": settings.stripe_price_credits_100,
        "pro": settings.stripe_price_credits_500,
    }
    
    price_id = price_id_map.get(pack_id)
    pack_config = CREDIT_PACKS.get(pack_id)
    
    if not price_id or not pack_config:
        raise ValueError(f"Invalid credit pack: {pack_id}")
    
    # Get or create customer
    customer_id = get_or_create_customer(user_id, email)
    
    # Create checkout session
    session = stripe.checkout.Session.create(
        customer=customer_id,
        mode="payment",
        line_items=[{
            "price": price_id,
            "quantity": 1,
        }],
        success_url=success_url + "?session_id={CHECKOUT_SESSION_ID}",
        cancel_url=cancel_url,
        metadata={
            "user_id": user_id,
            "pack_id": pack_id,
            "pages": str(pack_config["pages"]),
        },
        payment_method_types=["card"],
    )
    
    return {
        "checkout_url": session.url,
        "session_id": session.id
    }


def create_customer_portal_session(
    user_id: str,
    return_url: str
) -> dict:
    """
    Create a Stripe customer portal session for managing subscription.
    
    Args:
        user_id: The user's UUID
        return_url: URL to return to after portal
        
    Returns:
        Dict with portal_url
    """
    init_stripe()
    supabase = get_supabase_admin()
    
    # Get customer ID
    sub_response = supabase.table("subscriptions").select("stripe_customer_id").eq("user_id", user_id).single().execute()
    
    if not sub_response.data or not sub_response.data.get("stripe_customer_id"):
        raise ValueError("User has no Stripe customer record")
    
    customer_id = sub_response.data["stripe_customer_id"]
    
    # Create portal session
    session = stripe.billing_portal.Session.create(
        customer=customer_id,
        return_url=return_url,
    )
    
    return {
        "portal_url": session.url
    }


def cancel_subscription(user_id: str, immediately: bool = False) -> bool:
    """
    Cancel a user's subscription.
    
    Args:
        user_id: The user's UUID
        immediately: If True, cancel immediately. If False, cancel at period end.
        
    Returns:
        True if cancelled successfully
    """
    init_stripe()
    supabase = get_supabase_admin()
    
    # Get subscription
    sub_response = supabase.table("subscriptions").select("stripe_subscription_id").eq("user_id", user_id).single().execute()
    
    if not sub_response.data or not sub_response.data.get("stripe_subscription_id"):
        return False
    
    subscription_id = sub_response.data["stripe_subscription_id"]
    
    try:
        if immediately:
            stripe.Subscription.delete(subscription_id)
        else:
            stripe.Subscription.modify(
                subscription_id,
                cancel_at_period_end=True
            )
        
        # Update database
        supabase.table("subscriptions").update({
            "cancel_at_period_end": not immediately,
            "status": "canceled" if immediately else "active"
        }).eq("user_id", user_id).execute()
        
        return True
    except Exception:
        return False


def get_checkout_session(session_id: str) -> Optional[dict]:
    """
    Get details of a checkout session.
    
    Args:
        session_id: Stripe checkout session ID
        
    Returns:
        Session details or None
    """
    init_stripe()
    
    try:
        session = stripe.checkout.Session.retrieve(session_id)
        return {
            "id": session.id,
            "status": session.status,
            "payment_status": session.payment_status,
            "customer": session.customer,
            "subscription": session.subscription,
            "metadata": session.metadata,
        }
    except Exception:
        return None

