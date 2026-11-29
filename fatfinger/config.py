"""Configuration lisible (TOML) et profils de bot."""

import copy
import tomllib
from dataclasses import dataclass
from typing import Any

_PROFILES: dict[str, dict[str, dict[str, Any]]] = {
    "swing": {
        "max_order_size": {"active": True, "max_btc": 0.05},
        "rate_limit": {"active": True, "max_orders": 10, "window_s": 60},
        "loop": {"active": True, "repeat_threshold": 3, "window_s": 300},
        "daily_loss": {"active": True, "max_loss_pct": 2.0},
    },
    "dca": {
        "max_order_size": {"active": True, "max_btc": 0.02},
        "rate_limit": {"active": True, "max_orders": 20, "window_s": 60},
        "loop": {"active": True, "repeat_threshold": 3, "window_s": 300},
        "daily_loss": {"active": True, "max_loss_pct": 3.0},
    },
    "grid": {
        "max_order_size": {"active": True, "max_btc": 0.01},
        "rate_limit": {"active": True, "max_orders": 60, "window_s": 60},
        "loop": {"active": True, "repeat_threshold": 5, "window_s": 300},
        "daily_loss": {"active": True, "max_loss_pct": 2.0},
    },
    "scalping_lent": {
        "max_order_size": {"active": True, "max_btc": 0.01},
        "rate_limit": {"active": True, "max_orders": 30, "window_s": 60},
        "loop": {"active": True, "repeat_threshold": 4, "window_s": 120},
        "daily_loss": {"active": True, "max_loss_pct": 1.5},
    },
}


@dataclass
class Config:
    mode: str
    profile: str
    exchange: str
    testnet: bool
    rules: dict[str, dict[str, Any]]


def profile_defaults(profile: str) -> dict[str, dict[str, Any]]:
    """Retourne une copie des seuils du profil, jamais le dictionnaire partagé."""
    if profile not in _PROFILES:
        raise ValueError(f"profil inconnu: {profile}")
    return copy.deepcopy(_PROFILES[profile])


def load_config(path: str) -> Config:
    """Lit le TOML, applique le profil puis valide les seuils."""
    with open(path, "rb") as handle:
        raw = tomllib.load(handle)

    global_section = raw.get("global", {})
    mode = global_section.get("mode", "observation")
    if mode not in ("observation", "actif", "bloque"):
        raise ValueError(f"mode inconnu: {mode}")
    profile = global_section.get("profile", "swing")
    rules = profile_defaults(profile)
    for name, values in raw.get("rules", {}).items():
        if name not in rules:
            raise ValueError(f"règle inconnue: {name}")
        rules[name].update(values)

    for name, values in rules.items():
        if not isinstance(values.get("active"), bool):
            raise ValueError(f"{name}.active doit être un booléen")
        for key, value in values.items():
            if key == "active":
                continue
            if not isinstance(value, (int, float)) or isinstance(value, bool) or value <= 0:
                raise ValueError(f"{name}.{key} doit être un nombre positif")

    return Config(
        mode=mode,
        profile=profile,
        exchange=global_section.get("exchange", "binance"),
        testnet=global_section.get("testnet", True),
        rules=rules,
    )
