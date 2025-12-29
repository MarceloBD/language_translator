"""
Subscription management routes with Dependency Injection.
"""

from fastapi import APIRouter, Depends, HTTPException, Query

from ..auth import CurrentUser, FullUser
from ..auth_config import AUTH_REQUIRED
from ..config import get_settings
from ..models import (
    SubscriptionTier,
    SubscriptionResponse,
    PlansResponse,
    CheckoutRequest,
    CheckoutResponse,
    PortalResponse,
)
# ✨ Use DI instead of direct imports
from ..dependencies import (
    GetSubscriptionWithBalanceUseCase,
    GetAvailablePlansUseCase,
    CreateCheckoutWithValidationUseCase,
    CreatePortalWithUrlUseCase,
    CancelSubscriptionUseCase,
)

# All routes in this router require authentication by default
router = APIRouter(
    prefix="/api/subscription",
    tags=["Subscription"],
    dependencies=AUTH_REQUIRED
)


@router.get("", response_model=SubscriptionResponse)
async def get_subscription(
    user: CurrentUser,
    get_subscription_with_balance_uc: GetSubscriptionWithBalanceUseCase,
):
    """
    Get the current user's subscription information.
    
    Pure presentation layer - no business logic, only HTTP handling.
    """
    try:
        result = get_subscription_with_balance_uc(user.user_id)
        return SubscriptionResponse(
            subscription=result.subscription,
            balance=result.balance
        )
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))


@router.get("/plans", response_model=PlansResponse)
async def get_plans(
    user: CurrentUser,
    get_plans_uc: GetAvailablePlansUseCase,
):
    """
    Get list of available subscription plans.
    
    **Requires authentication.** Use case injected via DI.
    """
    plans = get_plans_uc()
    return PlansResponse(plans=plans)


@router.post("/checkout", response_model=CheckoutResponse)
async def create_checkout(
    request: CheckoutRequest,
    user: FullUser,
    create_checkout_uc: CreateCheckoutWithValidationUseCase,
):
    """
    Create a Stripe checkout session for subscription upgrade.
    
    Pure presentation layer - validation and URL building moved to use case.
    """
    try:
        from ..usecases.subscription.create_subscription_checkout_with_urls_use_case import CreateCheckoutInput
        
        result = create_checkout_uc(CreateCheckoutInput(
            user_id=user.user_id,
            email=user.email,
            tier=request.plan
        ))
        
        return CheckoutResponse(
            checkout_url=result.checkout_url,
            session_id=result.session_id
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception as error:
        raise HTTPException(status_code=500, detail=f"Failed to create checkout: {str(error)}")


@router.post("/portal", response_model=PortalResponse)
async def create_portal_session(
    user: CurrentUser,
    create_portal_uc: CreatePortalWithUrlUseCase,
):
    """
    Create a Stripe customer portal session for managing subscription.
    
    Pure presentation layer - URL building moved to use case.
    """
    try:
        from ..usecases.payment.create_portal_session_with_url_use_case import CreatePortalInput
        
        result = create_portal_uc(CreatePortalInput(user_id=user.user_id))
        
        return PortalResponse(portal_url=result.portal_url)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except Exception as error:
        raise HTTPException(status_code=500, detail=f"Failed to create portal session: {str(error)}")


@router.post("/cancel")
async def cancel_subscription(
    user: CurrentUser,
    immediately: bool = Query(default=False, description="Cancel immediately instead of at period end"),
    cancel_subscription_uc: CancelSubscriptionUseCase,
):
    """
    Cancel the current subscription.
    
    Pure presentation layer - only HTTP handling and response formatting.
    """
    success = cancel_subscription_uc(user.user_id, immediately=immediately)
    
    if not success:
        raise HTTPException(status_code=400, detail="Failed to cancel subscription")
    
    # Response message formatting - presentation concern
    message = "Subscription cancelled immediately" if immediately else "Subscription will be cancelled at the end of the billing period"
    return {"message": message}

