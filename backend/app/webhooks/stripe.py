"""
Stripe webhook handlers for subscription and payment events.
"""

from fastapi import APIRouter, Request, HTTPException, Header
from typing import Optional
import stripe

from ..config import get_settings, CREDIT_PACKS
from ..database import get_supabase_admin
from ..services.subscription_service import update_subscription_tier, add_bonus_credits
from ..models import SubscriptionTier

router = APIRouter(prefix="/webhooks", tags=["Webhooks"])


def verify_stripe_signature(payload: bytes, signature: str) -> dict:
    """
    Verify the Stripe webhook signature and return the event.
    
    Args:
        payload: Raw request body
        signature: Stripe signature header
        
    Returns:
        Verified Stripe event
        
    Raises:
        HTTPException if verification fails
    """
    settings = get_settings()
    
    try:
        event = stripe.Webhook.construct_event(
            payload,
            signature,
            settings.stripe_webhook_secret
        )
        return event
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid payload")
    except stripe.error.SignatureVerificationError:
        raise HTTPException(status_code=400, detail="Invalid signature")


def handle_checkout_completed(session: dict):
    """Handle checkout.session.completed event."""
    supabase = get_supabase_admin()
    metadata = session.get("metadata", {})
    user_id = metadata.get("user_id")
    
    if not user_id:
        print("Checkout completed without user_id in metadata")
        return
    
    mode = session.get("mode")
    
    if mode == "subscription":
        # Subscription checkout completed
        tier = metadata.get("tier", "basic")
        subscription_id = session.get("subscription")
        customer_id = session.get("customer")
        
        update_subscription_tier(
            user_id=user_id,
            tier=SubscriptionTier(tier),
            stripe_customer_id=customer_id,
            stripe_subscription_id=subscription_id
        )
        print(f"Subscription activated for user {user_id}: {tier}")
        
    elif mode == "payment":
        # One-time payment (credit purchase)
        pack_id = metadata.get("pack_id")
        pages = int(metadata.get("pages", 0))
        payment_intent = session.get("payment_intent")
        amount_total = session.get("amount_total")
        
        if pages > 0:
            add_bonus_credits(
                user_id=user_id,
                pages=pages,
                description=f"Credit pack purchase: {pack_id}",
                payment_intent_id=payment_intent,
                amount_cents=amount_total
            )
            print(f"Added {pages} credits for user {user_id}")


def handle_subscription_created(subscription: dict):
    """Handle customer.subscription.created event."""
    metadata = subscription.get("metadata", {})
    user_id = metadata.get("user_id")
    tier = metadata.get("tier", "basic")
    
    if not user_id:
        print("Subscription created without user_id in metadata")
        return
    
    # Get period dates
    period_start = subscription.get("current_period_start")
    period_end = subscription.get("current_period_end")
    
    # Convert Unix timestamps to ISO format
    from datetime import datetime
    if period_start:
        period_start = datetime.fromtimestamp(period_start).isoformat()
    if period_end:
        period_end = datetime.fromtimestamp(period_end).isoformat()
    
    update_subscription_tier(
        user_id=user_id,
        tier=SubscriptionTier(tier),
        stripe_subscription_id=subscription.get("id"),
        period_start=period_start,
        period_end=period_end
    )
    print(f"Subscription created for user {user_id}: {tier}")


def handle_subscription_updated(subscription: dict):
    """Handle customer.subscription.updated event."""
    supabase = get_supabase_admin()
    subscription_id = subscription.get("id")
    
    # Find user by subscription ID
    response = supabase.table("subscriptions")\
        .select("user_id")\
        .eq("stripe_subscription_id", subscription_id)\
        .single()\
        .execute()
    
    if not response.data:
        print(f"No user found for subscription {subscription_id}")
        return
    
    user_id = response.data["user_id"]
    
    # Get period dates
    period_start = subscription.get("current_period_start")
    period_end = subscription.get("current_period_end")
    cancel_at_period_end = subscription.get("cancel_at_period_end", False)
    status = subscription.get("status", "active")
    
    from datetime import datetime
    if period_start:
        period_start = datetime.fromtimestamp(period_start).isoformat()
    if period_end:
        period_end = datetime.fromtimestamp(period_end).isoformat()
    
    # Map Stripe status to our status
    status_map = {
        "active": "active",
        "past_due": "past_due",
        "canceled": "canceled",
        "trialing": "trialing",
        "unpaid": "past_due",
    }
    mapped_status = status_map.get(status, "active")
    
    # Update subscription
    supabase.table("subscriptions").update({
        "current_period_start": period_start,
        "current_period_end": period_end,
        "cancel_at_period_end": cancel_at_period_end,
        "status": mapped_status
    }).eq("user_id", user_id).execute()
    
    print(f"Subscription updated for user {user_id}")


def handle_subscription_deleted(subscription: dict):
    """Handle customer.subscription.deleted event."""
    supabase = get_supabase_admin()
    subscription_id = subscription.get("id")
    
    # Find user by subscription ID
    response = supabase.table("subscriptions")\
        .select("user_id")\
        .eq("stripe_subscription_id", subscription_id)\
        .single()\
        .execute()
    
    if not response.data:
        print(f"No user found for subscription {subscription_id}")
        return
    
    user_id = response.data["user_id"]
    settings = get_settings()
    
    # Downgrade to free
    supabase.table("subscriptions").update({
        "tier": "free",
        "status": "canceled",
        "stripe_subscription_id": None
    }).eq("user_id", user_id).execute()
    
    # Reset quota to free tier
    supabase.table("credit_balances").update({
        "monthly_quota": settings.quota_free
    }).eq("user_id", user_id).execute()
    
    print(f"Subscription deleted for user {user_id}, downgraded to free")


def handle_invoice_paid(invoice: dict):
    """Handle invoice.payment_succeeded event."""
    subscription_id = invoice.get("subscription")
    if not subscription_id:
        return
    
    supabase = get_supabase_admin()
    
    # Find user by subscription ID
    response = supabase.table("subscriptions")\
        .select("user_id, monthly_quota")\
        .eq("stripe_subscription_id", subscription_id)\
        .single()\
        .execute()
    
    if not response.data:
        return
    
    user_id = response.data["user_id"]
    
    # Reset monthly usage on successful payment (new billing cycle)
    supabase.table("credit_balances").update({
        "monthly_used": 0
    }).eq("user_id", user_id).execute()
    
    # Record the quota refresh
    supabase.table("credit_transactions").insert({
        "user_id": user_id,
        "transaction_type": "subscription_quota",
        "pages": response.data["monthly_quota"],
        "description": "Monthly quota refreshed"
    }).execute()
    
    print(f"Invoice paid, reset usage for user {user_id}")


def handle_invoice_failed(invoice: dict):
    """Handle invoice.payment_failed event."""
    subscription_id = invoice.get("subscription")
    if not subscription_id:
        return
    
    supabase = get_supabase_admin()
    
    # Update subscription status to past_due
    supabase.table("subscriptions").update({
        "status": "past_due"
    }).eq("stripe_subscription_id", subscription_id).execute()
    
    print(f"Invoice failed for subscription {subscription_id}")


@router.post("/stripe")
async def stripe_webhook(
    request: Request,
    stripe_signature: Optional[str] = Header(None, alias="Stripe-Signature")
):
    """
    Handle incoming Stripe webhook events.
    """
    settings = get_settings()
    stripe.api_key = settings.stripe_secret_key
    
    # Get raw body
    payload = await request.body()
    
    # Verify signature if webhook secret is configured
    if settings.stripe_webhook_secret and stripe_signature:
        event = verify_stripe_signature(payload, stripe_signature)
    else:
        # In development without webhook secret
        import json
        event = json.loads(payload)
    
    event_type = event.get("type")
    event_data = event.get("data", {}).get("object", {})
    
    print(f"Received Stripe webhook: {event_type}")
    
    # Route to appropriate handler
    handlers = {
        "checkout.session.completed": handle_checkout_completed,
        "customer.subscription.created": handle_subscription_created,
        "customer.subscription.updated": handle_subscription_updated,
        "customer.subscription.deleted": handle_subscription_deleted,
        "invoice.payment_succeeded": handle_invoice_paid,
        "invoice.payment_failed": handle_invoice_failed,
    }
    
    handler = handlers.get(event_type)
    if handler:
        try:
            handler(event_data)
        except Exception as error:
            print(f"Error handling {event_type}: {error}")
            # Don't raise - Stripe will retry if we return error
    
    return {"received": True}

