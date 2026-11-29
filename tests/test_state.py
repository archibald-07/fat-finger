import sqlite3
from types import SimpleNamespace

from fatfinger.models import Decision
from fatfinger.state import SQLiteState


def make_order(order_id="o1", key="k1", secret=None):
    data = {
        "id": order_id,
        "symbol": "BTC/USDT",
        "side": "buy",
        "qty": 0.01,
        "price": 50000,
        "client_key": key,
    }
    if secret is not None:
        data["api_key"] = secret
    return SimpleNamespace(**data)


def test_daily_loss_survives_restart(tmp_path):
    db = str(tmp_path / "state.db")
    SQLiteState(db).set_daily_loss_pct(2.1)
    assert SQLiteState(db).daily_loss_pct() == 2.1


def test_journal_never_contains_keys(tmp_path):
    db = str(tmp_path / "state.db")
    state = SQLiteState(db)
    state.record(make_order(secret="SECRET"), Decision("block", "size", "trop gros"), now=1000)
    with sqlite3.connect(db) as conn:
        stored = " ".join(str(value) for row in conn.execute("SELECT * FROM orders") for value in row)
    assert "SECRET" not in stored


def test_inflight_marked_then_sent(tmp_path):
    state = SQLiteState(str(tmp_path / "state.db"))
    state.set_inflight("o1")
    assert state.inflight() == ["o1"]
    state.mark_sent("o1")
    assert state.inflight() == []


def test_recent_orders_filters_by_window(tmp_path):
    state = SQLiteState(str(tmp_path / "state.db"))
    state.record(make_order("old"), Decision("accept"), now=1000)
    state.record(make_order("new"), Decision("accept"), now=2000)
    assert [order.id for order in state.recent_orders(60, now=2000)] == ["new"]


def test_kill_switch_survives_restart(tmp_path):
    db = str(tmp_path / "state.db")
    SQLiteState(db).kill_switch(True)
    assert SQLiteState(db).is_killed() is True
