import pytest

from fatfinger.adapter import ExchangeAdapter
from fatfinger.config import Config
from fatfinger.models import Order


def config(testnet=True):
    return Config(mode="actif", profile="swing", exchange="binance", testnet=testnet, rules={})


def order():
    return Order("o1", "BTC/USDT", "buy", 0.01, 50000, "k1")


class FakeExchange:
    def __init__(self, options):
        self.options = options
        self.sandbox = None
        self.sent = []

    def set_sandbox_mode(self, on):
        self.sandbox = on

    def create_market_order(self, symbol, side, qty, params=None):
        self.sent.append((symbol, side, qty, params))
        return {"id": "test-order"}

    def cancel_all_orders(self, symbol):
        return []


def test_adapter_uses_testnet_url():
    made = []

    def factory(options):
        exchange = FakeExchange(options)
        made.append(exchange)
        return exchange

    adapter = ExchangeAdapter(
        config(), exchange_factory=factory, api_key="TEST_KEY", secret="TEST_SECRET"
    )
    assert made[0].sandbox is True
    assert made[0].options["apiKey"] == "TEST_KEY"
    assert adapter.send(order()) is True
    assert made[0].sent[0][3]["clientOrderId"] == "k1"


def test_adapter_refuses_real_account():
    with pytest.raises(ValueError):
        ExchangeAdapter(config(testnet=False), exchange_factory=lambda options: FakeExchange(options))


def test_send_returns_false_on_exchange_error():
    class BrokenExchange(FakeExchange):
        def create_market_order(self, symbol, side, qty, params=None):
            raise RuntimeError("panne exchange")

    adapter = ExchangeAdapter(
        config(), exchange_factory=lambda options: BrokenExchange(options)
    )
    assert adapter.send(order()) is False
