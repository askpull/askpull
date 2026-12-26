import json
import ssl
import threading
import unittest
import urllib.error
from http.server import BaseHTTPRequestHandler, HTTPServer
from unittest import mock

import askpull
from askpull import AskPull, AskPullError, OverBudget


class Api(BaseHTTPRequestHandler):
    seen, replies = [], []

    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        self.seen.append((self.command, self.path, dict(self.headers), json.loads(body) if body else None))
        status, reply, headers = self.replies.pop(0)
        self.send_response(status)
        for name, value in headers.items():
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(json.dumps(reply).encode())

    do_GET = do_POST

    def log_message(self, *args):
        pass


class ClientTest(unittest.TestCase):
    def setUp(self):
        self.server = HTTPServer(("127.0.0.1", 0), Api)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        Api.seen, Api.replies = [], []
        sleep = mock.patch.object(askpull.time, "sleep")
        self.sleep = sleep.start()
        self.addCleanup(sleep.stop)
        self.client = AskPull("ap_test", f"http://127.0.0.1:{self.server.server_port}")

    def reply(self, *replies):
        Api.replies = [(r + ({},))[:3] for r in replies]

    def test_ask_quotes_submits_waits_and_reads_every_page(self):
        self.reply(
            (200, {"max_price_usd": 0.0018}),
            (202, {"task_id": "task_1"}),
            (200, {"status": "processing", "requests": []}),
            (200, {"status": "partial", "requests": []}),
            (200, {"status": "partial", "requests": [1, 2], "next_offset": 10}),
            (200, {"status": "partial", "requests": [3], "next_offset": None}),
        )
        self.assertEqual(self.client.ask(0.01, prompt="Q", engines=["chatgpt.web"]), [1, 2, 3])
        quote, submit, *polls = Api.seen
        self.assertNotIn("Authorization", quote[2])
        self.assertEqual(submit[2]["Authorization"], "Bearer ap_test")
        self.assertEqual(submit[2]["X-Max-Price"], "0.001800")
        self.assertTrue(submit[2]["Idempotency-Key"])
        self.assertEqual(submit[3], {"prompt": "Q", "engines": ["chatgpt.web"]})
        self.assertEqual(polls[-1][1], "/v1/tasks/task_1?offset=10")

    def test_nothing_is_submitted_over_budget(self):
        self.reply((200, {"max_price_usd": 0.02}))
        with self.assertRaises(OverBudget):
            self.client.submit(0.01, prompt="Q", engines=["doubao.app"])
        self.assertEqual(len(Api.seen), 1)

    def test_a_resend_keeps_the_same_key(self):
        self.reply(
            (200, {"max_price_usd": 0.0018}),
            (503, {"error": "unavailable"}),
            (429, {"error": "rate_limited"}, {"Retry-After": "7"}),
            (202, {"task_id": "task_1"}),
        )
        self.client.submit(0.01, prompt="Q", engines=["chatgpt.web"])
        self.assertEqual(len({s[2]["Idempotency-Key"] for s in Api.seen[1:]}), 1)
        self.assertEqual([c.args[0] for c in self.sleep.call_args_list], [1, 7])

    def test_rejections_are_not_retried_and_redirects_are_not_followed(self):
        self.reply((402, {"error": "insufficient_balance"}))
        with self.assertRaises(AskPullError) as caught:
            self.client.task("task_1")
        self.assertEqual((caught.exception.status, caught.exception.code), (402, "insufficient_balance"))
        self.reply((302, {}, {"Location": "http://127.0.0.1:1/"}))
        with self.assertRaises(AskPullError):
            self.client.task("task_1")
        self.assertEqual(len(Api.seen), 2)

    def test_waiting_gives_up(self):
        self.reply((200, {"status": "queued", "requests": []}))
        with self.assertRaises(TimeoutError):
            self.client.wait("task_1", interval=10, timeout=5)

    def test_missing_certificates_say_what_to_do(self):
        with mock.patch.object(self.client, "_open", side_effect=urllib.error.URLError(ssl.SSLCertVerificationError())):
            with self.assertRaisesRegex(ConnectionError, "certifi"):
                self.client.task("task_1")
        self.sleep.assert_not_called()


if __name__ == "__main__":
    unittest.main()
