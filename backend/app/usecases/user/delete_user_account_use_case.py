"""Delete user account use case."""

from ...repositories import (
    users_repository,
    subscriptions_repository,
    credit_balances_repository,
    credit_transactions_repository,
    usage_records_repository
)


def execute(user_id: str) -> bool:
    """
    Delete user account and all associated data.
    Note: This should be called carefully, typically with confirmation.
    
    Args:
        user_id: The user's UUID
        
    Returns:
        True if successful
    """
    try:
        # Delete in order of dependencies
        usage_records_repository.delete_usage_records_by_user_id(user_id)
        credit_transactions_repository.delete_transactions_by_user_id(user_id)
        credit_balances_repository.delete_balance(user_id)
        subscriptions_repository.delete_subscription(user_id)
        users_repository.delete_user(user_id)
        
        # Note: This doesn't delete from auth.users - that requires Supabase admin API
        
        return True
    except Exception:
        return False

