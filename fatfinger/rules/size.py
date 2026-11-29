"""Règle 1 : taille maximale d'un ordre, en BTC."""

from ..models import Order, RuleContext, RuleHit


def check_size(order: Order, ctx: RuleContext) -> RuleHit | None:
    limit = ctx.config.rules["max_order_size"]["max_btc"]
    if order.qty > limit:
        return RuleHit(
            rule="max_order_size",
            observed=order.qty,
            threshold=limit,
            message=f"taille {order.qty} BTC dépasse la limite {limit} BTC",
        )
    return None
