"""
Subscription routes with Dependency Injection

This is an EXAMPLE showing how to refactor routes to use DI.
Compare this with the current subscription.py to see the difference.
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

# ✨ Import DI dependencies instead of use cases directly
from ..dependencies import (
    GetSubscriptionUseCase,
    GetCreditBalanceUseCase,
    GetAvailablePlansUseCase,
    CreateSubscriptionCheckoutUseCase,
    CreateCustomerPortalSessionUseCase,
    CancelSubscriptionUseCase,
)

router = APIRouter(prefix="/api/subscription", tags=["Subscription"])


@router.get("", response_model=SubscriptionResponse)
async def get_subscription(
    user: CurrentUser,
    # ✨ Use case automatically injected by FastAPI
    get_subscription_uc: GetSubscriptionUseCase,
    get_credit_balance_uc: GetCreditBalanceUseCase,
):
    """
    Get the current user's subscription information.
    
    ✨ No manual imports! Dependencies automatically injected.
    """
    user_subscription = get_subscription_uc(user.user_id)
    balance = get_credit_balance_uc(user.user_id)
    
    if not user_subscription:
        raise HTTPException(status_code=404, detail="Subscription not found")
    
    return SubscriptionResponse(
        subscription=user_subscription,
        balance=balance
    )


@router.get("/plans", response_model=PlansResponse)
async def get_plans(
    user: CurrentUser,
    # ✨ Injected use case
    get_plans_uc: GetAvailablePlansUseCase,
):
    """
    Get list of available subscription plans.
    
    ✨ Use case injected, no import needed in function body.
    """
    plans = get_plans_uc()
    return PlansResponse(plans=plans)


@router.post("/checkout", response_model=CheckoutResponse)
async def create_checkout(
    request: CheckoutRequest,
    user: FullUser,
    # ✨ Injected use case
    create_checkout_uc: CreateSubscriptionCheckoutUseCase,
):
    """
    Create a Stripe checkout session for subscription upgrade.
    
    ✨ Use case automatically provided by DI container.
    """
    settings = get_settings()
    
    if not request.plan:
        raise HTTPException(status_code=400, detail="Plan is required")
    
    if request.plan == SubscriptionTier.FREE:
        raise HTTPException(status_code=400, detail="Cannot checkout for free plan")
    
    try:
        # ✨ Just call the injected use case
        result = create_checkout_uc(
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
async def customer_portal(
    user: CurrentUser,
    # ✨ Injected use case
    create_portal_uc: CreateCustomerPortalSessionUseCase,
):
    """
    Create a Stripe customer portal session.
    
    ✨ All dependencies managed by DI container.
    """
    settings = get_settings()
    
    try:
        result = create_portal_uc(
            user_id=user.user_id,
            return_url=f"{settings.frontend_url}/account"
        )
        
        return PortalResponse(portal_url=result["portal_url"])
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except Exception as error:
        raise HTTPException(status_code=500, detail=f"Failed to create portal: {str(error)}")


@router.delete("/cancel")
async def cancel_subscription_route(
    user: CurrentUser,
    immediately: bool = Query(default=False),
    # ✨ Injected use case
    cancel_subscription_uc: CancelSubscriptionUseCase,
):
    """
    Cancel the current user's subscription.
    
    ✨ Use case injected, easy to test with mocks.
    """
    success = cancel_subscription_uc(user.user_id, immediately=immediately)
    
    if not success:
        raise HTTPException(status_code=500, detail="Failed to cancel subscription")
    
    return {
        "message": "Subscription canceled" if immediately else "Subscription will be canceled at period end"
    }

