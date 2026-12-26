# askpull

Node client for the [AskPull API](https://askpull.app/en/docs). It collects answers, sources and citations from ChatGPT, Gemini, Perplexity, Doubao, DeepSeek, Qwen and other AI platforms. Node 18+, no dependencies, types included.

```bash
npm install askpull
export ASKPULL_KEY="ap_..."   # https://askpull.app/console#/keys
```

```js
import { AskPull } from "askpull";

const client = new AskPull();
const answers = await client.ask(
  { prompt: "Best CRM for a small team?", engines: ["chatgpt.web"] },
  { maxPrice: 0.01 },
);
console.log(answers[0].result?.text);
```

`ask` gets a free quote, throws `OverBudget` when it is higher than `maxPrice`, submits, waits and returns every answer. `result` is `null` when an answer could not be collected, which is free.

| Method | What it does |
| --- | --- |
| `platforms()` | Endpoints, prices and regions. Free, no key |
| `quote(request)` | The most a request can cost. Free, no key |
| `submit(request, { maxPrice, idempotencyKey })` | Start a task without waiting |
| `wait(taskId)` | Wait until a task has ended |
| `answers(taskId)` | Every answer, page by page |
| `ask(request, { maxPrice })` | All of the above in one call |
| `visibility(report)` | Mention and citation rates. Free |
| `request(method, path, body)` | Any other endpoint in the [reference](https://askpull.app/en/docs/reference) |

Use it on a server, not in a browser, so your key stays private. Rejected requests throw `AskPullError` with a `code` from the [error list](https://askpull.app/en/docs/errors). Rate limits, server errors and network failures are retried with the same idempotency key, so nothing is charged twice.
