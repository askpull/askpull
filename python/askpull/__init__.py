"""Python client for the AskPull API. No dependencies."""

import json
import os
import ssl
import time
import urllib.error
import urllib.request
import uuid

__version__ = "0.1.1"
__all__ = ["AskPull", "AskPullError", "OverBudget"]

DONE = ("completed", "partial", "failed")


class AskPullError(Exception):
    """The API rejected a request. `code` is listed at https://askpull.app/en/docs/errors"""

    def __init__(self, status, code):
        super().__init__(f"{code} (HTTP {status})")
        self.status = status
        self.code = code


class OverBudget(Exception):
    """The quote is higher than max_price. Nothing was submitted."""

    def __init__(self, quote, max_price):
        super().__init__(f"The quote is ${quote}, over the limit of ${max_price}")
        self.quote = quote
        self.max_price = max_price


class _SameHost(urllib.request.HTTPRedirectHandler):
    # The key must never follow a redirect to another address.
    def redirect_request(self, *args):
        return None


def _trusted():
    """Python from python.org on macOS starts without root certificates. Use certifi's when it is there."""
    context = ssl.create_default_context()
    try:
        import certifi

        context.load_verify_locations(certifi.where())
    except ImportError:
        pass
    return context


class AskPull:
    def __init__(self, api_key=None, base_url="https://api.askpull.app", timeout=60, retries=3):
        self.api_key = api_key or os.environ.get("ASKPULL_KEY")
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.retries = retries
        self._open = urllib.request.build_opener(_SameHost, urllib.request.HTTPSHandler(context=_trusted())).open

    def request(self, method, path, body=None, headers=None, auth=True):
        """Send one request and return the JSON. 429, 5xx and network errors are retried."""
        send = {"Accept": "application/json", "User-Agent": "askpull-python/" + __version__, **(headers or {})}
        if auth:
            if not self.api_key:
                raise ValueError("Set ASKPULL_KEY or pass api_key")
            send["Authorization"] = "Bearer " + self.api_key
        data = None
        if body is not None:
            data = json.dumps(body).encode()
            send["Content-Type"] = "application/json"
        for attempt in range(self.retries + 1):
            wait = 2**attempt
            try:
                req = urllib.request.Request(self.base_url + path, data, send, method=method)
                with self._open(req, timeout=self.timeout) as res:
                    return json.load(res)
            except urllib.error.HTTPError as e:
                retry = e.code == 429 or e.code >= 500
                if not retry or attempt == self.retries:
                    raise AskPullError(e.code, _code(e)) from None
                after = e.headers.get("Retry-After", "")
                wait = int(after) if after.isdigit() else wait
            except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
                if isinstance(getattr(e, "reason", None), ssl.SSLCertVerificationError):
                    raise ConnectionError(
                        "Python could not verify the server's certificate. Run `pip install certifi`, "
                        "or on macOS open Install Certificates.command in your Python folder."
                    ) from e
                if attempt == self.retries:
                    raise
            time.sleep(min(wait, 60))

    def platforms(self):
        """Every endpoint with its price, options and regions. Free, no key."""
        return self.request("GET", "/v1/platforms", auth=False)["platforms"]

    def quote(self, **request):
        """The most a request can cost. Free, no key."""
        return self.request("POST", "/v1/answers/quote", request, auth=False)

    def submit(self, max_price, idempotency_key=None, **request):
        """Start a task. Raises OverBudget, before anything is sent, if the quote is over max_price (USD).

        Pass your own idempotency_key to resend safely after a crash.
        """
        quote = self.quote(**request)["max_price_usd"]
        if quote > max_price:
            raise OverBudget(quote, max_price)
        headers = {"Idempotency-Key": idempotency_key or str(uuid.uuid4()), "X-Max-Price": f"{quote:.6f}"}
        return self.request("POST", "/v1/answers", request, headers)

    def task(self, task_id, offset=0):
        """One page of a task: its status and up to 10 answers."""
        return self.request("GET", f"/v1/tasks/{task_id}?offset={offset}")

    def wait(self, task_id, interval=10, timeout=3900):
        """Wait until a task has ended. It keeps running, and can be billed, if this gives up."""
        end = time.monotonic() + timeout
        while True:
            task = self.task(task_id)
            if task["status"] in DONE:
                return task
            if time.monotonic() + interval > end:
                raise TimeoutError(f"{task_id} is still {task['status']}")
            time.sleep(interval)

    def answers(self, task_id):
        """Every answer of a task, page by page."""
        offset = 0
        while offset is not None:
            page = self.task(task_id, offset)
            yield from page["requests"]
            offset = page.get("next_offset")

    def ask(self, max_price, idempotency_key=None, interval=10, timeout=3900, **request):
        """Quote, submit, wait and return every answer."""
        task = self.submit(max_price, idempotency_key, **request)
        self.wait(task["task_id"], interval, timeout)
        return list(self.answers(task["task_id"]))

    def visibility(self, task_ids, brand, **options):
        """Mention and citation rates from answers you already have. Free."""
        return self.request("POST", "/v1/reports/visibility", {"task_ids": task_ids, "brand": brand, **options})


def _code(error):
    try:
        return str(json.load(error)["error"])
    except (ValueError, KeyError, TypeError):
        return "http_error"
