"""Moteur de décision : seul `accept` autorise l'envoi d'un ordre."""

from .config import Config
from .models import Decision, Order, RuleContext
from .rules.loss import check_loss
from .rules.loop import check_loop
from .rules.rate import check_rate
from .rules.size import check_size


class Guard:
    def __init__(self, config: Config, state):
        self.config = config
        self.state = state
        self.refresh_rules()

    def refresh_rules(self):
        self.rules = []
        if self.config.rules.get("max_order_size", {}).get("active", False):
            self.rules.append(check_size)
        if self.config.rules.get("rate_limit", {}).get("active", False):
            self.rules.append(check_rate)
        if self.config.rules.get("loop", {}).get("active", False):
            self.rules.append(check_loop)
        if self.config.rules.get("daily_loss", {}).get("active", False):
            self.rules.append(check_loss)

    def check(self, order: Order) -> Decision:
        # Le mode bloqué et toute panne interne => blocage, jamais un envoi.
        if self.config.mode == "bloque" or self.state.mode == "bloque" or self.state.is_killed():
            return Decision("block", "kill_switch", "mode bloqué")

        try:
            ctx = RuleContext(config=self.config, state=self.state)
            # Les règles 2 à 6 seront ajoutées ici. Toute erreur est bloquée.
            for rule in self.rules:
                hit = rule(order, ctx)
                if hit is None:
                    continue
                if self.config.mode == "observation":
                    self.state.add_event(f"would_block:{hit.rule}")
                    continue
                return Decision("block", hit.rule, hit.message)
        except Exception as exc:  # fail-closed : une règle qui panne bloque l'ordre
            return Decision("block", "internal_error", str(exc))

        return Decision("accept")

    def restore(self) -> Decision:
        if self.state.is_killed() or self.state.mode == "bloque":
            return Decision("block", "kill_switch", "vérification requise au redémarrage")
        pending = self.state.inflight()
        if pending:
            return Decision("block", "inflight", f"ordre(s) à rapprocher: {', '.join(pending)}")
        return Decision("accept")

    def confirm_sent(self, order_id: str) -> Decision:
        self.state.mark_sent(order_id)
        self.state.add_event(f"sent:{order_id}")
        return Decision("accept")

    def kill_switch(self) -> Decision:
        self.config.mode = "bloque"
        self.state.kill_switch(True)
        self.state.set_mode("bloque")
        self.state.add_event("kill_switch:on")
        return Decision("block", "kill_switch", "arrêt d'urgence activé")
