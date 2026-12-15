"""Tests nominaux de l'API de facturation."""

import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import app
import auth
import db


class BillingApiTests(unittest.TestCase):
    def setUp(self) -> None:
        self.conn = db.get_connection(":memory:")
        db.init_db(self.conn)
        db.seed_demo_data(self.conn)
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), app.create_handler(self.conn))
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()
        self.conn.close()

    def _request(self, method: str, path: str, user_id: int | None = 1) -> tuple[int, dict]:
        headers = {}
        if user_id is not None:
            headers["Authorization"] = f"Bearer {auth.make_token(user_id)}"
        req = Request(f"http://127.0.0.1:{self.port}{path}", method=method, headers=headers)
        try:
            with urlopen(req, timeout=5) as resp:
                return resp.status, json.loads(resp.read().decode("utf-8"))
        except HTTPError as err:
            try:
                return err.code, json.loads(err.read().decode("utf-8"))
            finally:
                err.close()

    def test_requires_auth(self) -> None:
        status, _ = self._request("GET", "/api/invoices/101", user_id=None)
        self.assertEqual(status, 401)

    def test_owner_can_read_summary(self) -> None:
        status, body = self._request("GET", "/api/invoices/101/summary", user_id=1)
        self.assertEqual(status, 200)
        self.assertEqual(body["reference"], "FAC-2026-001")

    def test_owner_can_pay_invoice(self) -> None:
        status, body = self._request("POST", "/api/invoices/101/pay", user_id=1)
        self.assertEqual(status, 201)
        self.assertEqual(body["status"], "paid")

    def test_owner_can_cancel_pending_invoice(self) -> None:
        status, body = self._request("POST", "/api/invoices/101/cancel", user_id=1)
        self.assertEqual(status, 200)
        self.assertEqual(body["status"], "cancelled")


if __name__ == "__main__":
    unittest.main()
