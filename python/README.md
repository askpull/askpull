# askpull

Python client for the [AskPull API](https://askpull.app/en/docs). It collects answers, sources and citations from Doubao, DeepSeek, Qwen, ChatGPT, Gemini, Perplexity and other AI platforms. Python 3.9+, no dependencies.

[AskPull API](https://askpull.app/docs) 的 Python 客户端，采集豆包、DeepSeek、千问、ChatGPT、Gemini、Perplexity 等 AI 的回答、来源和引用。不需要各平台的账号，没采到的回答不收费。中文文档见[快速开始](https://askpull.app/docs)和[常见问题](https://askpull.app/questions)。

```bash
pip install askpull
export ASKPULL_KEY="ap_..."   # https://askpull.app/console#/keys
```

```python
from askpull import AskPull

client = AskPull()
answers = client.ask(max_price=0.01, prompt="Best CRM for a small team?", engines=["chatgpt.web"])
print(answers[0]["result"]["text"])
```

`ask` gets a free quote, stops with `OverBudget` when it is higher than `max_price`, submits, waits and returns every answer. `result` is `None` when an answer could not be collected, which is free.

| Method | What it does |
| --- | --- |
| `platforms()` | Endpoints, prices and regions. Free, no key |
| `quote(**request)` | The most a request can cost. Free, no key |
| `submit(max_price, idempotency_key=None, **request)` | Start a task without waiting |
| `wait(task_id)` | Wait until a task has ended |
| `answers(task_id)` | Every answer, page by page |
| `ask(max_price, **request)` | All of the above in one call |
| `visibility(task_ids, brand, **options)` | Mention and citation rates. Free |
| `request(method, path, body)` | Any other endpoint in the [reference](https://askpull.app/en/docs/reference) |

A request takes the fields in [Tasks and results](https://askpull.app/en/docs/tasks), such as `prompts`, `samples`, `country` and `screenshot`. Rejected requests raise `AskPullError` with a `code` from the [error list](https://askpull.app/en/docs/errors). Rate limits, server errors and network failures are retried with the same idempotency key, so nothing is charged twice.

If Python on macOS cannot verify the server's certificate, run `pip install certifi`. The client uses it when it is installed.
