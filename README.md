# Fat Finger V1

[![Tests](https://github.com/archibald-07/fat-finger/actions/workflows/tests.yml/badge.svg)](https://github.com/archibald-07/fat-finger/actions/workflows/tests.yml)

Garde-fou local pour ordres de trading. **La V1 réduit le risque, ne garantit rien.** Elle est réservée au **testnet** : aucun compte réel, aucun argent réel.

## Installation

```bash
pip install git+https://github.com/archibald-07/fat-finger.git@v1.0.0
```

Pour contribuer :

```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[test,dashboard,exchange]"
.venv/bin/python -m pytest -v
```

Python 3.11+ requis.

## Démarrage

```bash
.venv/bin/python -m fatfinger.cli init       # crée la base, mode bloqué
.venv/bin/python -m fatfinger.cli status
.venv/bin/python -m fatfinger.cli dashboard  # http://127.0.0.1:8000
```

Une base jamais vérifiée démarre **bloquée**. L'opérateur vérifie le journal, puis débloque explicitement :

```bash
.venv/bin/python -m fatfinger.cli unblock
```

Le bouton **Arrêt d'urgence** du dashboard repasse immédiatement en mode bloqué, de façon persistante.

## Configuration

`config.toml` contient le mode (`observation`, `actif`, `bloque`), le profil (`swing`, `dca`, `grid`, `scalping_lent`) et les seuils des 4 règles :

| Règle | Seuil par défaut (swing) |
| --- | --- |
| `max_order_size` | 0,05 BTC |
| `rate_limit` | 10 ordres / 60 s |
| `loop` | 3 ordres identiques / 300 s |
| `daily_loss` | 2 % de perte journalière |

`testnet = true` est obligatoire : l'adaptateur refuse tout compte réel. Les clés d'exchange ne sont jamais écrites dans le journal SQLite ni affichées dans le dashboard.

## Brancher un bot

Le bot appelle le garde-fou **avant** chaque envoi. Seul `ACCEPT` autorise l'appel exchange :

```python
from fatfinger.adapter import ExchangeAdapter
from fatfinger.config import load_config
from fatfinger.engine import Guard
from fatfinger.models import Order
from fatfinger.state import SQLiteState

config = load_config("config.toml")
state = SQLiteState("fatfinger.db")
guard = Guard(config, state)

order = Order("id-1", "BTC/USDT", "buy", 0.01, 50000, "client-1")
decision = guard.check(order)
if decision.status == "accept":
    state.set_inflight(order.id)
    adapter = ExchangeAdapter(config, api_key="CLE_TESTNET", secret="SECRET_TESTNET")
    if adapter.send(order):
        guard.confirm_sent(order.id)
    else:
        state.mark_sent(order.id)
```

En mode `observation`, un ordre dangereux est accepté mais un événement `would_block:<règle>` est enregistré : aucun blocage, seulement de la visibilité.

## Limites de la V1

- Bitcoin, un seul exchange, aucune IA, règles déterministes.
- Le bot a accès aux clés testnet : la V2 devra les isoler.
- Le site de présentation et le lien repo public arrivent après le tag final.

Tag : `v1.0.0`.
