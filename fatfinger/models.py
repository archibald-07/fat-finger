"""Types partagés entre le moteur, les règles et l'état."""

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Order:
    id: str
    symbol: str
    side: str
    qty: float
    price: float
    client_key: str


@dataclass(frozen=True)
class Decision:
    status: str  # accept | block | pending
    rule: str | None = None
    detail: str = ""


@dataclass(frozen=True)
class RuleHit:
    rule: str
    observed: Any
    threshold: Any
    message: str


@dataclass
class RuleContext:
    config: Any
    state: Any
