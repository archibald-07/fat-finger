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
        self.rules = []
        if config.rules.get("max_order_size", {}).get("active", False):
            self.rules.append(check_size)
        if config.rules.get("rate_limit", {}).get("active", False):
            self.rules.append(check_rate)
        if config.rules.get("loop", {}).get("active", False):
            self.rules.append(check_loop)
        if config.rules.get("daily_loss", {}).get("active", False):
            self.rules.append(check_loss)

    def check(self, order: Order) -> Decision:
        # Le mode bloqué et toute panne interne => blocage, jamais un envoi.
        if self.config.mode == "bloque":
            return Decision("block", "kill_switch", "mode bloqué")

        try:
            ctx = RuleContext(config=self.config, state=self.state)
            # Les règles 2 à 6 seront ajoutées ici. Toute erreur est bloquée.
            for rule in self.rules:
                hit = rule(order, ctx)
                if hit is None:
                    continue
                if self.config.mode == "observation":
                    self.state.events.append(f"would_block:{hit.rule}")
                    continue
                return Decision("block", hit.rule, hit.message)
        except Exception as exc:  # fail-closed : une règle qui panne bloque l'ordre
            return Decision("block", "internal_error", str(exc))

        return Decision("accept")

    def restore(self) -> Decision:
        if self.config.mode == "bloque":
            return Decision("block", "kill_switch", "vérification requise au redémarrage")
        return Decision("accept")

    def kill_switch(self) -> Decision:
        self.config.mode = "bloque"
        self.state.events.append("kill_switch:on")
        return Decision("block", "kill_switch", "arrêt d'urgence activé")
