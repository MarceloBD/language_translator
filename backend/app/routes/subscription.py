"""
Subscription management routes.
"""

from fastapi import APIRouter, Depends, HTTPException, Query

from ..auth import CurrentUser, FullUser
from ..config import get_settings
from ..models import (
    SubscriptionTier,
    SubscriptionResponse,
    PlansResponse,
    CheckoutRequest,
    CheckoutResponse,
    PortalResponse,
)
from ..services import subscription_service, payment_service

router = APIRouter(prefix="/api/subscription", tags=["Subscription"])


@router.get("", response_model=SubscriptionResponse)
async def get_subscription(user: CurrentUser):
    """
    Get the current user's subscription information.
    """
    subscription = subscription_service.get_subscription(user.user_id)
    balance = subscription_service.get_credit_balance(user.user_id)
    
    if not subscription:
        raise HTTPException(status_code=404, detail="Subscription not found")
    
    return SubscriptionResponse(
        subscription=subscription,
        balance=balance
    )


@router.get("/plans", response_model=PlansResponse)
async def get_plans():
    """
    Get list of available subscription plans.
    """
    plans = subscription_service.get_available_plans()
    return PlansResponse(plans=plans)


@router.post("/checkout", response_model=CheckoutResponse)
async def create_checkout(
    request: CheckoutRequest,
    user: FullUser
):
    """
    Create a Stripe checkout session for subscription upgrade.
    """
    settings = get_settings()
    
    if not request.plan:
        raise HTTPException(status_code=400, detail="Plan is required")
    
    if request.plan == SubscriptionTier.FREE:
        raise HTTPException(status_code=400, detail="Cannot checkout for free plan")
    
    try:
        result = payment_service.create_subscription_checkout(
            user_id=user.user_id,
            email=user.email,
            tier=request.plan,
            success_url=f"{settings.frontend_url}/subscription/success",
            cancel_url=f"{settings.frontend_url}/subscription/plans"
        )
        
        return CheckoutResponse(
            checkout_url=result["checkout_url"],
            session_id=result["session_id"]
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception as error:
        raise HTTPException(status_code=500, detail=f"Failed to create checkout: {str(error)}")


@router.post("/portal", response_model=PortalResponse)
async def create_portal_session(user: CurrentUser):
    """
    Create a Stripe customer portal session for managing subscription.
    """
    settings = get_settings()
    
    try:
        result = payment_service.create_customer_portal_session(
            user_id=user.user_id,
            return_url=f"{settings.frontend_url}/account"
        )
        
        return PortalResponse(portal_url=result["portal_url"])
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception as error:
        raise HTTPException(status_code=500, detail=f"Failed to create portal session: {str(error)}")


@router.post("/cancel")
async def cancel_subscription(
    user: CurrentUser,
    immediately: bool = Query(default=False, description="Cancel immediately instead of at period end")
):
    """
    Cancel the current subscription.
    By default, cancels at the end of the current billing period.
    """
    success = payment_service.cancel_subscription(user.user_id, immediately=immediately)
    
    if not success:
        raise HTTPException(status_code=400, detail="Failed to cancel subscription")
    
    message = "Subscription cancelled immediately" if immediately else "Subscription will be cancelled at the end of the billing period"
    return {"message": message}

