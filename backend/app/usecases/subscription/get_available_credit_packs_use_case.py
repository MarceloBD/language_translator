"""Get available credit packs use case."""

from typing import List
from ...config import CREDIT_PACKS
from ...models import CreditPack


def execute() -> List[CreditPack]:
    """Get list of available credit packs."""
    packs = []
    
    for pack_id, config in CREDIT_PACKS.items():
        packs.append(CreditPack(
            pack_id=pack_id,
            name=config["name"],
            pages=config["pages"],
            price_cents=config["price_cents"],
            price_display=f"${config['price_cents'] / 100:.2f}"
        ))
    
    return packs

