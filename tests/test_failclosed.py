from fatfinger.config import Config
from fatfinger.engine import Guard
from fatfinger.models import Order
from fatfinger.state import SQLiteState


def config_actif():
    return Config(mode="actif", profile="swing", exchange="binance", testnet=True, rules={})


def order(order_id="o1"):
    return Order(order_id, "BTC/USDT", "buy", 0.01, 50000, order_id)


def test_rule_exception_blocks(tmp_path):
    state = SQLiteState(str(tmp_path / "state.db"))
    state.set_mode("actif")
    guard = Guard(config_actif(), state)

    def broken_rule(order, ctx):
        raise RuntimeError("panne de règle")

    guard.rules = [broken_rule]
    decision = guard.check(order())
    assert decision.status == "block"
    assert decision.rule == "internal_error"
    assert state.inflight() == []


def test_inflight_reconciled_on_restart(tmp_path):
    db = str(tmp_path / "state.db")
    state = SQLiteState(db)
    state.set_mode("actif")
    state.set_inflight("o1")

    restarted = Guard(config_actif(), SQLiteState(db))
    decision = restarted.restore()
    assert decision.status == "block"
    assert decision.rule == "inflight"

    restarted.confirm_sent("o1")
    assert restarted.restore().status == "accept"


def test_restart_starts_blocked(tmp_path):
    fresh = Guard(config_actif(), SQLiteState(str(tmp_path / "fresh.db")))
    assert fresh.restore().status == "block"
    assert fresh.restore().rule == "kill_switch"

    db = str(tmp_path / "state.db")
    state = SQLiteState(db)
    state.set_mode("actif")
    assert Guard(config_actif(), SQLiteState(db)).restore().status == "accept"


def test_kill_switch_blocks_all(tmp_path):
    state = SQLiteState(str(tmp_path / "state.db"))
    state.set_mode("actif")
    guard = Guard(config_actif(), state)

    assert guard.check(order()).status == "accept"

    guard.kill_switch()
    blocked = guard.check(order())
    assert blocked.status == "block"
    assert blocked.rule == "kill_switch"
    assert state.is_killed() is True
    assert state.events[-1] == "kill_switch:on"
