"""
Stripe webhook handlers for subscription and payment events.
"""

from fastapi import APIRouter, Request, HTTPException, Header
from typing import Optional
import stripe
import logging

from ..config import get_settings, CREDIT_PACKS
from ..repositories import (
    subscriptions_repository,
    credit_balances_repository,
    credit_transactions_repository
)
from ..usecases import subscription as subscription_usecases
from ..models import SubscriptionTier
from ..security import hash_user_id_for_logging, log_security_event

router = APIRouter(prefix="/webhooks", tags=["Webhooks"])
logger = logging.getLogger(__name__)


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
    metadata = session.get("metadata", {})
    user_id = metadata.get("user_id")
    
    if not user_id:
        logger.warning("Checkout completed without user_id in metadata")
        return
    
    user_hash = hash_user_id_for_logging(user_id)
    mode = session.get("mode")
    
    if mode == "subscription":
        # Subscription checkout completed
        tier = metadata.get("tier", "basic")
        subscription_id = session.get("subscription")
        customer_id = session.get("customer")
        
        subscription_usecases.update_subscription_tier(
            user_id=user_id,
            tier=SubscriptionTier(tier),
            stripe_customer_id=customer_id,
            stripe_subscription_id=subscription_id
        )
        logger.info(f"Subscription activated for user {user_hash}: {tier}")
        log_security_event("subscription_activated", {
            "user_hash": user_hash,
            "tier": tier
        }, level="INFO")
        
    elif mode == "payment":
        # One-time payment (credit purchase)
        pack_id = metadata.get("pack_id")
        pages = int(metadata.get("pages", 0))
        payment_intent = session.get("payment_intent")
        amount_total = session.get("amount_total")
        
        if pages > 0:
            subscription_usecases.add_bonus_credits(
                user_id=user_id,
                pages=pages,
                description=f"Credit pack purchase: {pack_id}",
                payment_intent_id=payment_intent,
                amount_cents=amount_total
            )
            logger.info(f"Added {pages} credits for user {user_hash}")
            log_security_event("credits_purchased", {
                "user_hash": user_hash,
                "pages": pages,
                "amount_cents": amount_total
            }, level="INFO")


def handle_subscription_created(subscription: dict):
    """Handle customer.subscription.created event."""
    metadata = subscription.get("metadata", {})
    user_id = metadata.get("user_id")
    tier = metadata.get("tier", "basic")
    
    if not user_id:
        logger.warning("Subscription created without user_id in metadata")
        return
    
    user_hash = hash_user_id_for_logging(user_id)
    
    # Get period dates
    period_start = subscription.get("current_period_start")
    period_end = subscription.get("current_period_end")
    
    # Convert Unix timestamps to ISO format
    from datetime import datetime
    if period_start:
        period_start = datetime.fromtimestamp(period_start).isoformat()
    if period_end:
        period_end = datetime.fromtimestamp(period_end).isoformat()
    
    subscription_usecases.update_subscription_tier(
        user_id=user_id,
        tier=SubscriptionTier(tier),
        stripe_subscription_id=subscription.get("id"),
        period_start=period_start,
        period_end=period_end
    )
    logger.info(f"Subscription created for user {user_hash}: {tier}")


def handle_subscription_updated(subscription: dict):
    """Handle customer.subscription.updated event."""
    subscription_id = subscription.get("id")
    
    # Find user by subscription ID
    subscription_entity = subscriptions_repository.get_subscription_by_stripe_subscription_id(subscription_id)
    
    if not subscription_entity:
        print(f"No user found for subscription {subscription_id}")
        return
    
    user_id = subscription_entity.user_id
    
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
    subscriptions_repository.update_subscription(
        user_id,
        current_period_start=period_start,
        current_period_end=period_end,
        cancel_at_period_end=cancel_at_period_end,
        status=mapped_status
    )
    
    logger.info(f"Subscription updated for user {user_hash}, status: {mapped_status}")


def handle_subscription_deleted(subscription: dict):
    """Handle customer.subscription.deleted event."""
    subscription_id = subscription.get("id")
    
    # Find user by subscription ID
    subscription_entity = subscriptions_repository.get_subscription_by_stripe_subscription_id(subscription_id)
    
    if not subscription_entity:
        logger.warning(f"No user found for subscription {subscription_id}")
        return
    
    user_id = subscription_entity.user_id
    user_hash = hash_user_id_for_logging(user_id)
    settings = get_settings()
    
    # Downgrade to free
    subscriptions_repository.update_subscription(
        user_id,
        tier="free",
        status="canceled",
        stripe_subscription_id=None
    )
    
    # Reset quota to free tier
    credit_balances_repository.update_balance(user_id, monthly_quota=settings.quota_free)
    
    logger.info(f"Subscription deleted for user {user_hash}, downgraded to free")
    log_security_event("subscription_canceled", {"user_hash": user_hash}, level="INFO")


def handle_invoice_paid(invoice: dict):
    """Handle invoice.payment_succeeded event."""
    subscription_id = invoice.get("subscription")
    if not subscription_id:
        return
    
    # Find user by subscription ID
    subscription_entity = subscriptions_repository.get_subscription_by_stripe_subscription_id(subscription_id)
    
    if not subscription_entity:
        return
    
    user_id = subscription_entity.user_id
    balance_entity = credit_balances_repository.get_balance_by_user_id(user_id)
    
    if not balance_entity:
        return
    
    user_hash = hash_user_id_for_logging(user_id)
    
    # Reset monthly usage on successful payment (new billing cycle)
    credit_balances_repository.update_balance(user_id, monthly_used=0)
    
    # Record the quota refresh
    credit_transactions_repository.create_transaction(
        user_id=user_id,
        transaction_type="subscription_quota",
        pages=balance_entity.monthly_quota,
        description="Monthly quota refreshed"
    )
    
    logger.info(f"Invoice paid, reset usage for user {user_hash}")


def handle_invoice_failed(invoice: dict):
    """Handle invoice.payment_failed event."""
    subscription_id = invoice.get("subscription")
    if not subscription_id:
        return
    
    # Update subscription status to past_due
    subscriptions_repository.update_subscription_by_stripe_id(subscription_id, status="past_due")
    
    logger.warning(f"Invoice failed for subscription {subscription_id}")
    log_security_event("invoice_failed", {"subscription_id": subscription_id}, level="WARNING")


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
    
    logger.info(f"Received Stripe webhook: {event_type}")
    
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
            logger.error(f"Error handling {event_type}: {error}", exc_info=True)
            log_security_event("webhook_handler_error", {
                "event_type": event_type,
                "error": str(error)
            }, level="ERROR")
            # Don't raise - Stripe will retry if we return error
    
    return {"received": True}

