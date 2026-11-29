"""Commandes locales : init, status, dashboard."""

import argparse

from .api import create_app
from .config import load_config
from .state import SQLiteState


def main():
    parser = argparse.ArgumentParser(prog="fatfinger")
    parser.add_argument("command", choices=("init", "status", "unblock", "dashboard"))
    parser.add_argument("--config", default="config.toml")
    parser.add_argument("--db", default="fatfinger.db")
    args = parser.parse_args()

    if args.command == "init":
        state = SQLiteState(args.db)
        state.set_mode("bloque")
        print(f"base initialisée : {args.db} (mode bloqué)")
    elif args.command == "status":
        config = load_config(args.config)
        state = SQLiteState(args.db)
        print(f"mode={config.mode} état={state.mode} kill={state.is_killed()} testnet={config.testnet}")
    elif args.command == "unblock":
        state = SQLiteState(args.db)
        state.kill_switch(False)
        state.set_mode("actif")
        print("mode actif — vérification opérateur effectuée")
    else:
        import uvicorn

        uvicorn.run(create_app(args.config, args.db), host="127.0.0.1", port=8000)


if __name__ == "__main__":
    main()
