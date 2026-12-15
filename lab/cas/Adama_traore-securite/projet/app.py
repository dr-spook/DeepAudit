"""Point d'entrée HTTP de l'API de facturation."""

import json
import re
import sqlite3
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import auth
import config
import db
from handlers import invoices, payments


def create_handler(conn: sqlite3.Connection):
    class BillingHandler(BaseHTTPRequestHandler):
        def _send_json(self, status: int, payload: dict) -> None:
            body = json.dumps(payload).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _dispatch(self, method: str) -> None:
            parsed = urlparse(self.path)
            path = parsed.path
            query = parse_qs(parsed.query)

            current_user = auth.get_current_user(conn, self.headers.get("Authorization"))
            if not current_user:
                self._send_json(401, {"error": "Authentification requise"})
                return

            if method == "GET" and path == "/api/invoices/search":
                q = query.get("q", [""])[0]
                status, data = invoices.search_invoices(conn, q, current_user)
                self._send_json(status, data)
                return

            m = re.fullmatch(r"/api/invoices/(\d+)", path)
            if method == "GET" and m:
                status, data = invoices.get_invoice(conn, int(m.group(1)))
                self._send_json(status, data)
                return

            m = re.fullmatch(r"/api/invoices/(\d+)/summary", path)
            if method == "GET" and m:
                status, data = invoices.get_invoice_summary(conn, int(m.group(1)), current_user)
                self._send_json(status, data)
                return

            m = re.fullmatch(r"/api/invoices/(\d+)/cancel", path)
            if method == "POST" and m:
                status, data = invoices.cancel_invoice(conn, int(m.group(1)), current_user)
                self._send_json(status, data)
                return

            m = re.fullmatch(r"/api/invoices/(\d+)/pay", path)
            if method == "POST" and m:
                status, data = payments.pay_invoice(conn, int(m.group(1)), current_user)
                self._send_json(status, data)
                return

            m = re.fullmatch(r"/api/users/(\d+)/payments", path)
            if method == "GET" and m:
                status, data = payments.list_user_payments(conn, int(m.group(1)))
                self._send_json(status, data)
                return

            self._send_json(404, {"error": "Route inconnue"})

        def do_GET(self) -> None:
            self._handle("GET")

        def do_POST(self) -> None:
            self._handle("POST")

        def _handle(self, method: str) -> None:
            try:
                self._dispatch(method)
            except Exception as exc:
                payload = {"error": str(exc)}
                if config.DEBUG_TRACEBACK:
                    payload["traceback"] = traceback.format_exc()
                self._send_json(500, payload)

        def log_message(self, format: str, *args) -> None:
            return

    return BillingHandler


def run() -> None:
    conn = db.get_connection(config.DB_PATH)
    db.init_db(conn)
    db.seed_demo_data(conn)
    server = ThreadingHTTPServer((config.HOST, config.PORT), create_handler(conn))
    print(f"Serveur prêt sur http://{config.HOST}:{config.PORT}")
    server.serve_forever()


if __name__ == "__main__":
    run()
