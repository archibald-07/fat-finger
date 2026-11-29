"""Règle 2 : nombre maximal d'ordres dans une fenêtre glissante."""

from ..models import Order, RuleContext, RuleHit


def check_rate(order: Order, ctx: RuleContext) -> RuleHit | None:
    settings = ctx.config.rules["rate_limit"]
    recent = ctx.state.recent_orders(settings["window_s"])
    count = len(recent)
    if count >= settings["max_orders"]:
        return RuleHit(
            rule="rate_limit",
            observed=count,
            threshold=settings["max_orders"],
            message=f"{count} ordres dans la fenêtre, limite {settings['max_orders']}",
        )
    return None
