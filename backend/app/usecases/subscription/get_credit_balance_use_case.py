"""Get credit balance use case."""

from ...repositories import credit_balances_repository
from ...models import CreditBalance


def execute(user_id: str) -> CreditBalance:
    """
    Get user's credit balance.
    
    Args:
        user_id: The user's UUID
        
    Returns:
        CreditBalance with current balance information
    """
    balance_entity = credit_balances_repository.get_balance_by_user_id(user_id)
    
    if not balance_entity:
        # Return default free tier balance
        return CreditBalance(
            monthly_quota=5,
            monthly_used=0,
            monthly_remaining=5,
            bonus_credits=0,
            total_available=5,
            monthly_reset_at=None
        )
    
    return CreditBalance(
        monthly_quota=balance_entity.monthly_quota,
        monthly_used=balance_entity.monthly_used,
        monthly_remaining=balance_entity.monthly_remaining,
        bonus_credits=balance_entity.bonus_credits,
        total_available=balance_entity.total_available,
        monthly_reset_at=balance_entity.monthly_reset_at
    )

