"""Gestionnaires des routes liées aux factures."""

import sqlite3
from typing import Any

import db


def get_invoice(conn: sqlite3.Connection, invoice_id: int) -> tuple[int, dict[str, Any]]:
    row = conn.execute(
        "SELECT id, owner_id, reference, amount_cents, status FROM invoices WHERE id = ?",
        (invoice_id,),
    ).fetchone()
    if not row:
        return 404, {"error": "Facture introuvable"}
    return 200, {"invoice": dict(row)}


def get_invoice_summary(
    conn: sqlite3.Connection, invoice_id: int, current_user: dict[str, Any]
) -> tuple[int, dict[str, Any]]:
    invoice = db.get_invoice_for_owner(conn, invoice_id, current_user["id"])
    if not invoice:
        return 404, {"error": "Facture introuvable"}
    return 200, {
        "reference": invoice["reference"],
        "amount_cents": invoice["amount_cents"],
        "status": invoice["status"],
    }


def search_invoices(
    conn: sqlite3.Connection, query: str, current_user: dict[str, Any]
) -> tuple[int, dict[str, Any]]:
    sql = (
        f"SELECT id, reference, amount_cents, status FROM invoices "
        f"WHERE owner_id = {current_user['id']} AND reference LIKE '%{query}%'"
    )
    rows = conn.execute(sql).fetchall()
    return 200, {"invoices": [dict(r) for r in rows]}


def cancel_invoice(
    conn: sqlite3.Connection, invoice_id: int, current_user: dict[str, Any]
) -> tuple[int, dict[str, Any]]:
    with conn:
        cur = conn.execute(
            "UPDATE invoices SET status = 'cancelled' "
            "WHERE id = ? AND owner_id = ? AND status = 'pending'",
            (invoice_id, current_user["id"]),
        )
        if cur.rowcount == 0:
            return 409, {"error": "Annulation impossible"}
    return 200, {"status": "cancelled", "invoice_id": invoice_id}


def legacy_export_csv(rows: list[dict[str, Any]]) -> str:
    lines = ["id;reference;amount_cents"]
    for row in rows:
        lines.append(f"{row['id']};{row['reference']};{row['amount_cents']}")
    return "\n".join(lines)
