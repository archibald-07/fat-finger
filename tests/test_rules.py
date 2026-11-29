from fatfinger.config import Config
from fatfinger.engine import Guard
from fatfinger.models import Order, RuleContext
from fatfinger.rules.size import check_size


def config_for(mode):
    return Config(
        mode=mode,
        profile="swing",
        exchange="binance",
        testnet=True,
        rules={"max_order_size": {"active": True, "max_btc": 0.05}},
    )


class FakeState:
    def __init__(self):
        self.events = []


def order(qty, key):
    return Order(key, "BTC/USDT", "buy", qty, 50000, key)


def test_check_size_blocks_5btc_when_limit_005():
    ctx = RuleContext(config=config_for("actif"), state=FakeState())
    hit = check_size(order(5, "k1"), ctx)
    assert hit is not None
    assert hit.rule == "max_order_size"
    assert hit.observed == 5


def test_check_size_allows_002btc():
    ctx = RuleContext(config=config_for("actif"), state=FakeState())
    assert check_size(order(0.02, "k2"), ctx) is None


def test_size_blocks_in_active_mode():
    decision = Guard(config_for("actif"), FakeState()).check(order(5, "k3"))
    assert decision.status == "block"
    assert decision.rule == "max_order_size"


def test_observation_never_blocks():
    state = FakeState()
    decision = Guard(config_for("observation"), state).check(order(99, "k4"))
    assert decision.status == "accept"
    assert state.events == ["would_block:max_order_size"]
