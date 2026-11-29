"""Règle 4 : perte journalière maximale, en pourcentage."""

from ..models import Order, RuleContext, RuleHit


def check_loss(order: Order, ctx: RuleContext) -> RuleHit | None:
    limit = ctx.config.rules["daily_loss"]["max_loss_pct"]
    loss = ctx.state.daily_loss_pct()
    if loss >= limit:
        return RuleHit(
            rule="daily_loss",
            observed=loss,
            threshold=limit,
            message=f"perte journalière {loss}% atteint la limite {limit}%",
        )
    return None
