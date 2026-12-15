"""Accès base SQLite et initialisation des données de démonstration."""

import sqlite3
from typing import Any


def get_connection(db_path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT NOT NULL UNIQUE,
            role TEXT NOT NULL DEFAULT 'customer'
        );

        CREATE TABLE IF NOT EXISTS invoices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            owner_id INTEGER NOT NULL,
            reference TEXT NOT NULL,
            amount_cents INTEGER NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending',
            FOREIGN KEY (owner_id) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            invoice_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            amount_cents INTEGER NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (invoice_id) REFERENCES invoices(id),
            FOREIGN KEY (user_id) REFERENCES users(id)
        );
        """
    )
    conn.commit()


def seed_demo_data(conn: sqlite3.Connection) -> None:
    count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    if count > 0:
        return
    conn.execute("INSERT INTO users (id, email, role) VALUES (1, 'alice@exemple.fr', 'customer')")
    conn.execute("INSERT INTO users (id, email, role) VALUES (2, 'bob@exemple.fr', 'customer')")
    conn.execute(
        "INSERT INTO invoices (id, owner_id, reference, amount_cents, status) "
        "VALUES (101, 1, 'FAC-2026-001', 4900, 'pending')"
    )
    conn.execute(
        "INSERT INTO invoices (id, owner_id, reference, amount_cents, status) "
        "VALUES (102, 2, 'FAC-2026-002', 12900, 'paid')"
    )
    conn.execute(
        "INSERT INTO payments (id, invoice_id, user_id, amount_cents) VALUES (1, 102, 2, 12900)"
    )
    conn.commit()


def get_invoice_for_owner(
    conn: sqlite3.Connection, invoice_id: int, owner_id: int
) -> dict[str, Any] | None:
    row = conn.execute(
        "SELECT id, owner_id, reference, amount_cents, status "
        "FROM invoices WHERE id = ? AND owner_id = ?",
        (invoice_id, owner_id),
    ).fetchone()
    return dict(row) if row else None
