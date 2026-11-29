"""Envoi ccxt sur testnet uniquement."""

from .config import Config


class ExchangeAdapter:
    def __init__(self, config: Config, exchange_factory=None, api_key="", secret=""):
        if not config.testnet:
            raise ValueError("Fat Finger V1 refuse tout compte réel")
        if exchange_factory is None:
            import ccxt

            exchange_factory = getattr(ccxt, config.exchange)
        self.exchange = exchange_factory(
            {"apiKey": api_key, "secret": secret, "enableRateLimit": True}
        )
        # Sandbox ccxt : aucune commande ne part vers un compte réel.
        self.exchange.set_sandbox_mode(True)

    def send(self, order):
        try:
            self.exchange.create_market_order(
                order.symbol,
                order.side,
                order.qty,
                params={"clientOrderId": order.client_key},
            )
        except Exception:
            return False  # fail-closed : erreur réseau = aucun ordre confirmé
        return True

    def cancel_open_orders(self, symbol):
        return self.exchange.cancel_all_orders(symbol)
