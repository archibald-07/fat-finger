"""Règle 3 : répétition du même ordre dans une fenêtre glissante."""

from ..models import Order, RuleContext, RuleHit


def check_loop(order: Order, ctx: RuleContext) -> RuleHit | None:
    settings = ctx.config.rules["loop"]
    recent = ctx.state.recent_orders(settings["window_s"])
    threshold = settings["repeat_threshold"]
    count = sum(1 for previous in recent if previous.client_key == order.client_key)
    if count >= threshold - 1:
        return RuleHit(
            rule="loop",
            observed=count,
            threshold=threshold,
            message=f"{count + 1} ordres identiques, limite {threshold}",
        )
    return None
