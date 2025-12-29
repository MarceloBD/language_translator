"""Get available plans use case."""

from typing import List
from ...config import PLANS
from ...models import SubscriptionTier, SubscriptionPlan


def execute() -> List[SubscriptionPlan]:
    """Get list of available subscription plans."""
    plans = []
    
    for tier, config in PLANS.items():
        price_display = "Free" if config["price_cents"] == 0 else f"${config['price_cents'] / 100:.2f}/month"
        
        features = []
        if tier == "free":
            features = ["5 pages/month", "Basic OCR", "All languages"]
        elif tier == "basic":
            features = ["100 pages/month", "Enhanced OCR", "All languages", "Priority processing"]
        elif tier == "pro":
            features = ["500 pages/month", "Enhanced OCR", "All languages", "Priority processing", "API access"]
        
        plans.append(SubscriptionPlan(
            tier=SubscriptionTier(tier),
            name=config["name"],
            monthly_pages=config["monthly_pages"],
            price_cents=config["price_cents"],
            price_display=price_display,
            features=features
        ))
    
    return plans

