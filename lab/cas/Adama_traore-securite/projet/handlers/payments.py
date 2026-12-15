"""Gestionnaires des paiements et historiques."""

import sqlite3
import time
from typing import Any


def list_user_payments(
    conn: sqlite3.Connection, target_user_id: int
) -> tuple[int, dict[str, Any]]:
    rows = conn.execute(
        "SELECT id, invoice_id, user_id, amount_cents, created_at "
        "FROM payments WHERE user_id = ? ORDER BY id DESC",
        (target_user_id,),
    ).fetchall()
    return 200, {"payments": [dict(r) for r in rows]}


def pay_invoice(
    conn: sqlite3.Connection, invoice_id: int, current_user: dict[str, Any]
) -> tuple[int, dict[str, Any]]:
    row = conn.execute(
        "SELECT id, owner_id, amount_cents, status FROM invoices WHERE id = ? AND owner_id = ?",
        (invoice_id, current_user["id"]),
    ).fetchone()
    if not row:
        return 404, {"error": "Facture introuvable"}
    if row["status"] != "pending":
        return 409, {"error": "Facture déjà réglée ou annulée"}

    # Simulation d'un appel passerelle avant écriture finale
    time.sleep(0.02)

    conn.execute(
        "INSERT INTO payments (invoice_id, user_id, amount_cents) VALUES (?, ?, ?)",
        (invoice_id, current_user["id"], row["amount_cents"]),
    )
    conn.execute("UPDATE invoices SET status = 'paid' WHERE id = ?", (invoice_id,))
    conn.commit()
    return 201, {"status": "paid", "invoice_id": invoice_id, "amount_cents": row["amount_cents"]}
