"""Journal SQLite : ordres, événements, compteurs et état d'urgence."""

import sqlite3
import threading
import time

from .models import Order

ORDER_COLUMNS = (
    "id", "symbol", "side", "qty", "price", "client_key",
    "status", "rule", "detail", "created_at",
)


class SQLiteState:
    def __init__(self, db_path: str):
        self.db_path = db_path
        # Les endpoints FastAPI appellent l'état depuis des threads workers.
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self._lock = threading.RLock()
        self.conn.execute("PRAGMA journal_mode=WAL")
        self.conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS orders (
                id TEXT PRIMARY KEY,
                symbol TEXT,
                side TEXT,
                qty REAL,
                price REAL,
                client_key TEXT,
                status TEXT,
                rule TEXT,
                detail TEXT,
                created_at REAL
            );
            CREATE TABLE IF NOT EXISTS rules (name TEXT PRIMARY KEY, active INTEGER, config TEXT);
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                message TEXT,
                created_at REAL
            );
            CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT);
            CREATE TABLE IF NOT EXISTS counters (key TEXT PRIMARY KEY, value REAL);
            CREATE TABLE IF NOT EXISTS inflight (order_id TEXT PRIMARY KEY, created_at REAL);
            """
        )
        self.conn.commit()

    def record(self, order, decision, now=None):
        now = time.time() if now is None else now
        # Seules les colonnes connues sont écrites : jamais de clé d'exchange.
        with self._lock, self.conn:
            self.conn.execute(
                """INSERT OR REPLACE INTO orders
                   (id, symbol, side, qty, price, client_key, status, rule, detail, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    order.id,
                    order.symbol,
                    order.side,
                    order.qty,
                    order.price,
                    order.client_key,
                    decision.status,
                    decision.rule,
                    decision.detail,
                    now,
                ),
            )

    def recent_orders(self, window_s, now=None):
        now = time.time() if now is None else now
        with self._lock:
            rows = self.conn.execute(
                """SELECT id, symbol, side, qty, price, client_key FROM orders
                   WHERE created_at >= ? ORDER BY created_at""",
                (now - window_s,),
            ).fetchall()
        return [Order(*row) for row in rows]

    def journal(self):
        with self._lock:
            rows = self.conn.execute(
                "SELECT " + ", ".join(ORDER_COLUMNS) + " FROM orders ORDER BY created_at"
            ).fetchall()
        return [dict(zip(ORDER_COLUMNS, row)) for row in rows]

    def daily_loss_pct(self):
        with self._lock:
            row = self.conn.execute(
                "SELECT value FROM counters WHERE key = 'daily_loss_pct'"
            ).fetchone()
        return float(row[0]) if row else 0.0

    def set_daily_loss_pct(self, pct):
        with self._lock, self.conn:
            self.conn.execute(
                "INSERT OR REPLACE INTO counters (key, value) VALUES ('daily_loss_pct', ?)",
                (pct,),
            )

    @property
    def events(self):
        with self._lock:
            rows = self.conn.execute("SELECT message FROM events ORDER BY id").fetchall()
        return [row[0] for row in rows]

    def add_event(self, message):
        with self._lock, self.conn:
            self.conn.execute(
                "INSERT INTO events (message, created_at) VALUES (?, ?)",
                (message, time.time()),
            )

    def set_inflight(self, order_id):
        with self._lock, self.conn:
            self.conn.execute(
                "INSERT OR REPLACE INTO inflight (order_id, created_at) VALUES (?, ?)",
                (order_id, time.time()),
            )

    def mark_sent(self, order_id):
        with self._lock, self.conn:
            self.conn.execute("DELETE FROM inflight WHERE order_id = ?", (order_id,))

    def inflight(self):
        with self._lock:
            rows = self.conn.execute(
                "SELECT order_id FROM inflight ORDER BY created_at"
            ).fetchall()
        return [row[0] for row in rows]

    def kill_switch(self, on):
        with self._lock, self.conn:
            self.conn.execute(
                "INSERT OR REPLACE INTO settings (key, value) VALUES ('kill_switch', ?)",
                ("1" if on else "0",),
            )

    def is_killed(self):
        with self._lock:
            row = self.conn.execute(
                "SELECT value FROM settings WHERE key = 'kill_switch'"
            ).fetchone()
        return row is not None and row[0] == "1"

    @property
    def mode(self):
        with self._lock:
            row = self.conn.execute(
                "SELECT value FROM settings WHERE key = 'mode'"
            ).fetchone()
        # Defaut fail-closed : une base jamais vérifiée reste bloquée.
        return row[0] if row else "bloque"

    def set_mode(self, mode):
        with self._lock, self.conn:
            self.conn.execute(
                "INSERT OR REPLACE INTO settings (key, value) VALUES ('mode', ?)",
                (mode,),
            )
