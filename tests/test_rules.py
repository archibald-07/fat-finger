from fatfinger.config import Config, load_config
from fatfinger.engine import Guard
from fatfinger.models import Order, RuleContext
from fatfinger.rules.loop import check_loop
from fatfinger.rules.loss import check_loss
from fatfinger.rules.rate import check_rate
from fatfinger.rules.size import check_size


def config_for(mode, rules=None):
    return Config(
        mode=mode,
        profile="swing",
        exchange="binance",
        testnet=True,
        rules=rules if rules is not None else {"max_order_size": {"active": True, "max_btc": 0.05}},
    )


def config_rate(mode):
    return config_for(mode, {"rate_limit": {"active": True, "max_orders": 10, "window_s": 60}})


def config_loop(mode):
    return config_for(mode, {"loop": {"active": True, "repeat_threshold": 3, "window_s": 300}})


def config_loss(mode):
    return config_for(mode, {"daily_loss": {"active": True, "max_loss_pct": 2.0}})


class FakeState:
    mode = "actif"

    def __init__(self, orders=(), loss_pct=0.0):
        self.events = []
        self.orders = list(orders)
        self.loss_pct = loss_pct

    def add_event(self, message):
        self.events.append(message)

    def is_killed(self):
        return False

    def recent_orders(self, window_s):
        return self.orders

    def daily_loss_pct(self):
        return self.loss_pct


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


def test_rate_blocks_11th_order_in_60s():
    state = FakeState([order(0.01, f"old{i}") for i in range(10)])
    hit = check_rate(order(0.01, "k5"), RuleContext(config=config_rate("actif"), state=state))
    assert hit is not None
    assert hit.rule == "rate_limit"
    assert hit.observed == 10
    decision = Guard(config_rate("actif"), state).check(order(0.01, "k5"))
    assert decision.status == "block"
    assert decision.rule == "rate_limit"


def test_rate_allows_10_orders():
    state = FakeState([order(0.01, f"old{i}") for i in range(9)])
    assert check_rate(order(0.01, "k6"), RuleContext(config=config_rate("actif"), state=state)) is None
    assert Guard(config_rate("actif"), state).check(order(0.01, "k6")).status == "accept"


def test_rate_rule_failure_blocks():
    class BrokenState(FakeState):
        def recent_orders(self, window_s):
            raise RuntimeError("panne de lecture")

    decision = Guard(config_rate("actif"), BrokenState()).check(order(0.01, "k7"))
    assert decision.status == "block"
    assert decision.rule == "internal_error"


def test_loop_blocks_on_3rd_identical_order():
    state = FakeState([order(0.01, "repeat"), order(0.01, "repeat")])
    hit = check_loop(order(0.01, "repeat"), RuleContext(config=config_loop("actif"), state=state))
    assert hit is not None
    assert hit.rule == "loop"
    assert hit.observed == 2
    decision = Guard(config_loop("actif"), state).check(order(0.01, "repeat"))
    assert decision.status == "block"
    assert decision.rule == "loop"


def test_loop_allows_distinct_orders():
    state = FakeState([order(0.01, "a"), order(0.01, "b")])
    assert check_loop(order(0.01, "c"), RuleContext(config=config_loop("actif"), state=state)) is None
    assert Guard(config_loop("actif"), state).check(order(0.01, "c")).status == "accept"


def test_loop_rule_failure_blocks():
    class BrokenState(FakeState):
        def recent_orders(self, window_s):
            raise RuntimeError("panne de lecture")

    decision = Guard(config_loop("actif"), BrokenState()).check(order(0.01, "repeat"))
    assert decision.status == "block"
    assert decision.rule == "internal_error"


def test_daily_loss_blocks_when_limit_reached():
    state = FakeState(loss_pct=2.1)
    hit = check_loss(order(0.01, "k8"), RuleContext(config=config_loss("actif"), state=state))
    assert hit is not None
    assert hit.rule == "daily_loss"
    assert hit.observed == 2.1
    decision = Guard(config_loss("actif"), state).check(order(0.01, "k8"))
    assert decision.status == "block"
    assert decision.rule == "daily_loss"


def test_daily_loss_allows_below_limit():
    state = FakeState(loss_pct=1.5)
    assert check_loss(order(0.01, "k9"), RuleContext(config=config_loss("actif"), state=state)) is None
    assert Guard(config_loss("actif"), state).check(order(0.01, "k9")).status == "accept"


def test_loss_rule_failure_blocks():
    class BrokenState(FakeState):
        def daily_loss_pct(self):
            raise RuntimeError("panne de lecture")

    decision = Guard(config_loss("actif"), BrokenState()).check(order(0.01, "k10"))
    assert decision.status == "block"
    assert decision.rule == "internal_error"


def test_all_four_rules_active_from_default_config():
    guard = Guard(load_config("config.toml"), FakeState())
    assert len(guard.rules) == 4
