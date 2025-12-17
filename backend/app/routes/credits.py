"""
Credit management routes.
"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query

from ..auth import CurrentUser, FullUser
from ..config import get_settings
from ..models import (
    CreditBalance,
    CreditPacksResponse,
    TransactionHistoryResponse,
    CreditTransaction,
    TransactionType,
    CheckoutRequest,
    CheckoutResponse,
)
from ..services import subscription_service, payment_service
from ..database import get_supabase_admin

router = APIRouter(prefix="/api/credits", tags=["Credits"])


@router.get("/balance", response_model=CreditBalance)
async def get_balance(user: CurrentUser):
    """
    Get the current user's credit balance.
    """
    return subscription_service.get_credit_balance(user.user_id)


@router.get("/packs", response_model=CreditPacksResponse)
async def get_credit_packs():
    """
    Get list of available credit packs for purchase.
    """
    packs = subscription_service.get_available_credit_packs()
    return CreditPacksResponse(packs=packs)


@router.post("/purchase", response_model=CheckoutResponse)
async def purchase_credits(
    request: CheckoutRequest,
    user: FullUser
):
    """
    Create a Stripe checkout session for credit pack purchase.
    """
    settings = get_settings()
    
    if not request.credit_pack:
        raise HTTPException(status_code=400, detail="credit_pack is required")
    
    try:
        result = payment_service.create_credit_purchase_checkout(
            user_id=user.user_id,
            email=user.email,
            pack_id=request.credit_pack,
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


@router.get("/history", response_model=TransactionHistoryResponse)
async def get_transaction_history(
    user: CurrentUser,
    limit: int = Query(default=50, le=100, description="Number of transactions to return"),
    offset: int = Query(default=0, ge=0, description="Offset for pagination")
):
    """
    Get the user's credit transaction history.
    """
    supabase = get_supabase_admin()
    
    # Get transactions
    response = supabase.table("credit_transactions")\
        .select("*", count="exact")\
        .eq("user_id", user.user_id)\
        .order("created_at", desc=True)\
        .range(offset, offset + limit - 1)\
        .execute()
    
    transactions = []
    for record in response.data or []:
        transactions.append(CreditTransaction(
            transaction_id=record["id"],
            transaction_type=TransactionType(record["transaction_type"]),
            pages=record["pages"],
            amount_cents=record.get("amount_cents"),
            description=record.get("description", ""),
            created_at=record["created_at"]
        ))
    
    return TransactionHistoryResponse(
        transactions=transactions,
        total_count=response.count or 0
    )

