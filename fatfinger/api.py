"""Dashboard local : statut, journal, réglages et arrêt d'urgence."""

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse

from .config import load_config
from .engine import Guard
from .state import SQLiteState

PAGE = """
<!doctype html>
<html lang="fr">
<head><meta charset="utf-8"><title>Fat Finger V1</title></head>
<body style="font-family:sans-serif;background:%s;color:#111;padding:2rem">
<h1>Fat Finger V1 — %s</h1>
<p>Mode effectif : %s | Testnet : %s</p>
<form action="/kill-switch" method="post"><button type="submit">Arrêt d'urgence</button></form>
<p><a href="/journal">Journal</a> · <a href="/status">Statut JSON</a></p>
</body>
</html>
"""


def create_app(config_path="config.toml", db_path="fatfinger.db"):
    config = load_config(config_path)
    state = SQLiteState(db_path)
    guard = Guard(config, state)
    app = FastAPI(title="Fat Finger V1")

    def effective_mode():
        if state.is_killed() or state.mode == "bloque":
            return "bloque"
        return config.mode

    @app.get("/", response_class=HTMLResponse)
    def index():
        mode = effective_mode()
        color = {"actif": "#9be7a5", "observation": "#ffd28a", "bloque": "#f5a3a3"}[mode]
        return PAGE % (color, "Arrêt d'urgence" if mode == "bloque" else "Surveillance", mode, config.testnet)

    @app.get("/status")
    def status():
        return {
            "mode": config.mode,
            "effective_mode": effective_mode(),
            "state_mode": state.mode,
            "profile": config.profile,
            "testnet": config.testnet,
            "killed": state.is_killed(),
            "rules": config.rules,
        }

    @app.get("/journal")
    def journal():
        return state.journal()

    @app.put("/rules/{rule_id}")
    def update_rule(rule_id: str, payload: dict):
        if rule_id not in config.rules:
            raise HTTPException(status_code=404, detail="règle inconnue")
        for key, value in payload.items():
            if key not in config.rules[rule_id]:
                raise HTTPException(status_code=400, detail=f"clé inconnue: {key}")
            if key == "active":
                if not isinstance(value, bool):
                    raise HTTPException(status_code=400, detail="active doit être booléen")
            elif isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
                raise HTTPException(status_code=400, detail=f"{key} doit être positif")
            config.rules[rule_id][key] = value
        guard.refresh_rules()
        return config.rules[rule_id]

    @app.post("/kill-switch")
    def kill_switch():
        decision = guard.kill_switch()
        return {"status": decision.status, "rule": decision.rule}

    @app.post("/orders/{order_id}/confirm")
    def confirm_order(order_id: str):
        decision = guard.confirm_sent(order_id)
        return {"status": decision.status}

    return app
