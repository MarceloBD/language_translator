"""
Credit management routes - Pure presentation layer.
"""

from fastapi import APIRouter, Depends, HTTPException, Query

from ..auth import CurrentUser, FullUser
from ..auth_config import AUTH_REQUIRED
from ..models import (
    CreditBalance,
    CreditPacksResponse,
    TransactionHistoryResponse,
    CheckoutRequest,
    CheckoutResponse,
)
from ..dependencies import (
    GetCreditBalanceUseCase,
    GetAvailableCreditPacksUseCase,
    CreateCreditPurchaseWithValidationUseCase,
    GetTransactionHistoryUseCase,
)

# All routes in this router require authentication by default
router = APIRouter(
    prefix="/api/credits",
    tags=["Credits"],
    dependencies=AUTH_REQUIRED
)


@router.get("/balance", response_model=CreditBalance)
async def get_balance(
    user: CurrentUser,
    get_balance_uc: GetCreditBalanceUseCase,
):
    """
    Get the current user's credit balance.
    
    Pure presentation layer.
    """
    return get_balance_uc(user.user_id)


@router.get("/packs", response_model=CreditPacksResponse)
async def get_credit_packs(
    user: CurrentUser,
    get_packs_uc: GetAvailableCreditPacksUseCase,
):
    """
    Get list of available credit packs for purchase.
    
    Pure presentation layer.
    """
    packs = get_packs_uc()
    return CreditPacksResponse(packs=packs)


@router.post("/purchase", response_model=CheckoutResponse)
async def purchase_credits(
    request: CheckoutRequest,
    user: FullUser,
    create_purchase_uc: CreateCreditPurchaseWithValidationUseCase,
):
    """
    Create a Stripe checkout session for credit pack purchase.
    
    Pure presentation layer - validation and URL building in use case.
    """
    try:
        from ..usecases.payment.create_credit_purchase_with_validation_use_case import CreateCreditPurchaseInput
        
        result = create_purchase_uc(CreateCreditPurchaseInput(
            user_id=user.user_id,
            email=user.email,
            credit_pack=request.credit_pack
        ))
        
        return CheckoutResponse(
            checkout_url=result.checkout_url,
            session_id=result.session_id
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception as error:
        raise HTTPException(status_code=500, detail=f"Failed to create checkout: {str(error)}")


@router.get("/history", response_model=TransactionHistoryResponse)
async def get_transaction_history(
    user: CurrentUser,
    limit: int = Query(default=50, le=100, description="Number of transactions to return"),
    offset: int = Query(default=0, ge=0, description="Offset for pagination"),
    get_history_uc: GetTransactionHistoryUseCase,
):
    """
    Get the user's credit transaction history.
    
    Pure presentation layer - entity mapping moved to use case.
    """
    from ..usecases.credits.get_transaction_history_use_case import TransactionHistoryInput
    
    result = get_history_uc(TransactionHistoryInput(
        user_id=user.user_id,
        limit=limit,
        offset=offset
    ))
    
    return TransactionHistoryResponse(
        transactions=result.transactions,
        total_count=result.total_count
    )

