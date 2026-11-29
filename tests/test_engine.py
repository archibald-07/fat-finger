from fatfinger.config import Config
from fatfinger.engine import Guard
from fatfinger.models import Order


def config_actif():
    return Config(
        mode="actif",
        profile="swing",
        exchange="binance",
        testnet=True,
        rules={},
    )


class FakeState:
    mode = "actif"

    def __init__(self):
        self.events = []

    def add_event(self, message):
        self.events.append(message)

    def is_killed(self):
        return False


def test_clean_order_accepted():
    order = Order("1", "BTC/USDT", "buy", 0.01, 50000, "k1")
    assert Guard(config_actif(), FakeState()).check(order).status == "accept"


def test_internal_error_blocks():
    class BrokenState(FakeState):
        def recent_orders(self, window_s):
            raise RuntimeError("panne interne")

    def rule_which_reads_state(order, ctx):
        ctx.state.recent_orders(60)

    guard = Guard(config_actif(), BrokenState())
    guard.rules = [rule_which_reads_state]
    order = Order("2", "BTC/USDT", "buy", 0.01, 50000, "k2")
    decision = guard.check(order)
    assert decision.status == "block"
    assert decision.rule == "internal_error"
