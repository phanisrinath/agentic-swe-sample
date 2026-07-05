import unittest

from tests.support import RunningServer, get


class HealthTest(unittest.TestCase):
    def setUp(self):
        self.srv = RunningServer()

    def tearDown(self):
        self.srv.close()

    def test_health_ok(self):
        status, body = get(self.srv.base, "/health")
        self.assertEqual(status, 200)
        self.assertEqual(body, {"status": "ok"})


if __name__ == "__main__":
    unittest.main()
