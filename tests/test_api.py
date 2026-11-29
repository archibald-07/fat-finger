from types import SimpleNamespace

from fastapi.testclient import TestClient

from fatfinger.api import create_app
from fatfinger.models import Decision
from fatfinger.state import SQLiteState

CONFIG = '[global]\nmode="actif"\nprofile="swing"\nexchange="binance"\ntestnet=true\n'


def config_file(tmp_path):
    path = tmp_path / "config.toml"
    path.write_text(CONFIG, encoding="utf-8")
    return str(path)


def make_app(tmp_path):
    return create_app(config_file(tmp_path), str(tmp_path / "state.db"))


def test_status_returns_mode(tmp_path):
    client = TestClient(make_app(tmp_path))
    response = client.get("/status")
    assert response.status_code == 200
    assert response.json()["mode"] == "actif"
    assert response.json()["testnet"] is True


def test_kill_switch_endpoint_blocks(tmp_path):
    client = TestClient(make_app(tmp_path))
    response = client.post("/kill-switch")
    assert response.json()["status"] == "block"
    status = client.get("/status").json()
    assert status["mode"] == "bloque"
    assert status["killed"] is True


def test_journal_hides_keys(tmp_path):
    db = str(tmp_path / "state.db")
    state = SQLiteState(db)
    order = SimpleNamespace(
        id="o1", symbol="BTC/USDT", side="buy", qty=0.01, price=50000,
        client_key="k1", api_key="SECRET",
    )
    state.record(order, Decision("accept"), now=1000)
    client = TestClient(create_app(config_file(tmp_path), db))
    response = client.get("/journal")
    assert response.status_code == 200
    assert "SECRET" not in response.text


def test_rule_update_rejects_negative_threshold(tmp_path):
    client = TestClient(make_app(tmp_path))
    assert client.put("/rules/max_order_size", json={"max_btc": -1}).status_code == 400
    response = client.put("/rules/max_order_size", json={"max_btc": 0.03})
    assert response.status_code == 200
    assert response.json()["max_btc"] == 0.03


def test_index_has_kill_switch_button(tmp_path):
    client = TestClient(make_app(tmp_path))
    response = client.get("/")
    assert response.status_code == 200
    assert 'action="/kill-switch"' in response.text
    assert "Arrêt d'urgence" in response.text
