import sqlite3
import unittest

from tests.support import RunningServer, post_json


class ShortenTest(unittest.TestCase):
    def setUp(self):
        self.srv = RunningServer()

    def tearDown(self):
        self.srv.close()

    def test_shorten_returns_code_and_persists_row(self):
        status, body = post_json(self.srv.base, "/shorten", {"url": "https://anthropic.com"})
        self.assertEqual(status, 201)
        self.assertIn("code", body)
        self.assertEqual(len(body["code"]), 6)
        self.assertEqual(body["url"], "https://anthropic.com")
        self.assertTrue(body["short_url"].endswith("/" + body["code"]))

        # the row is actually in the DB
        rows = sqlite3.connect(self.srv.db_path).execute(
            "SELECT code, url FROM urls"
        ).fetchall()
        self.assertEqual(rows, [(body["code"], "https://anthropic.com")])

    def test_shorten_rejects_missing_url(self):
        status, body = post_json(self.srv.base, "/shorten", {"not_url": "x"})
        self.assertEqual(status, 400)
        self.assertIn("error", body)


if __name__ == "__main__":
    unittest.main()
