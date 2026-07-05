import unittest

from tests.support import RunningServer, get_no_redirect, post_json


class RedirectTest(unittest.TestCase):
    def setUp(self):
        self.srv = RunningServer()

    def tearDown(self):
        self.srv.close()

    def test_known_code_redirects_to_original(self):
        _, body = post_json(self.srv.base, "/shorten", {"url": "https://anthropic.com"})
        status, location = get_no_redirect(self.srv.base, "/" + body["code"])
        self.assertEqual(status, 302)
        self.assertEqual(location, "https://anthropic.com")

    def test_unknown_code_404s(self):
        status, _ = get_no_redirect(self.srv.base, "/nope99")
        self.assertEqual(status, 404)


if __name__ == "__main__":
    unittest.main()
