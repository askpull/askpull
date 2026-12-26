// Node client for the AskPull API. No dependencies.
import { randomUUID } from "node:crypto";
import { setTimeout as sleep } from "node:timers/promises";

const version = "0.1.1";
const done = ["completed", "partial", "failed"];

/** The API rejected a request. Codes: https://askpull.app/en/docs/errors */
export class AskPullError extends Error {
  constructor(status, code) {
    super(`${code} (HTTP ${status})`);
    this.name = "AskPullError";
    this.status = status;
    this.code = code;
  }
}

/** The quote is higher than maxPrice. Nothing was submitted. */
export class OverBudget extends Error {
  constructor(quote, maxPrice) {
    super(`The quote is $${quote}, over the limit of $${maxPrice}`);
    this.name = "OverBudget";
    this.quote = quote;
    this.maxPrice = maxPrice;
  }
}

export class AskPull {
  #key;
  constructor({ apiKey = process.env.ASKPULL_KEY, baseUrl = "https://api.askpull.app", timeout = 60_000, retries = 3 } = {}) {
    this.#key = apiKey;
    this.baseUrl = baseUrl.replace(/\/+$/, "");
    this.timeout = timeout;
    this.retries = retries;
  }

  /** Send one request and return the JSON. 429, 5xx and network errors are retried. */
  async request(method, path, body, { headers = {}, auth = true } = {}) {
    const send = { Accept: "application/json", "User-Agent": "askpull-node/" + version, ...headers };
    if (auth) {
      if (!this.#key) throw new Error("Set ASKPULL_KEY or pass apiKey");
      send.Authorization = "Bearer " + this.#key;
    }
    if (body !== undefined) send["Content-Type"] = "application/json";
    for (let attempt = 0; ; attempt++) {
      const last = attempt >= this.retries;
      let wait = 2 ** attempt;
      try {
        const res = await fetch(this.baseUrl + path, {
          method,
          headers: send,
          body: body === undefined ? undefined : JSON.stringify(body),
          redirect: "manual", // the key must never follow a redirect to another address
          signal: AbortSignal.timeout(this.timeout),
        });
        if (res.ok) return await res.json();
        if (last || (res.status !== 429 && res.status < 500)) {
          const code = await res.json().then((v) => v?.error, () => null);
          throw new AskPullError(res.status, typeof code === "string" ? code : "http_error");
        }
        const after = res.headers.get("retry-after");
        if (/^\d+$/.test(after ?? "")) wait = Number(after);
        await res.body?.cancel();
      } catch (e) {
        if (last || e instanceof AskPullError) throw e;
      }
      await sleep(Math.min(wait, 60) * 1000);
    }
  }

  /** Every endpoint with its price, options and regions. Free, no key. */
  async platforms() {
    return (await this.request("GET", "/v1/platforms", undefined, { auth: false })).platforms;
  }

  /** The most a request can cost. Free, no key. */
  quote(request) {
    return this.request("POST", "/v1/answers/quote", request, { auth: false });
  }

  /** Start a task. Throws OverBudget, before anything is sent, if the quote is over maxPrice (USD). */
  async submit(request, { maxPrice, idempotencyKey = randomUUID() }) {
    if (typeof maxPrice !== "number") throw new TypeError("maxPrice is required, in USD");
    const quote = (await this.quote(request)).max_price_usd;
    if (quote > maxPrice) throw new OverBudget(quote, maxPrice);
    return this.request("POST", "/v1/answers", request, {
      headers: { "Idempotency-Key": idempotencyKey, "X-Max-Price": quote.toFixed(6) },
    });
  }

  /** One page of a task: its status and up to 10 answers. */
  task(taskId, offset = 0) {
    return this.request("GET", `/v1/tasks/${taskId}?offset=${offset}`);
  }

  /** Wait until a task has ended. It keeps running, and can be billed, if this gives up. */
  async wait(taskId, { interval = 10_000, timeout = 3_900_000 } = {}) {
    const end = Date.now() + timeout;
    for (;;) {
      const task = await this.task(taskId);
      if (done.includes(task.status)) return task;
      if (Date.now() + interval > end) throw new Error(`${taskId} is still ${task.status}`);
      await sleep(interval);
    }
  }

  /** Every answer of a task, page by page. */
  async *answers(taskId) {
    for (let offset = 0; offset != null; ) {
      const page = await this.task(taskId, offset);
      yield* page.requests;
      offset = page.next_offset;
    }
  }

  /** Quote, submit, wait and return every answer. */
  async ask(request, { interval, timeout, ...options }) {
    const { task_id } = await this.submit(request, options);
    await this.wait(task_id, { interval, timeout });
    return Array.fromAsync ? Array.fromAsync(this.answers(task_id)) : collect(this.answers(task_id));
  }

  /** Mention and citation rates from answers you already have. Free. */
  visibility(report) {
    return this.request("POST", "/v1/reports/visibility", report);
  }
}

async function collect(items) {
  const all = [];
  for await (const item of items) all.push(item);
  return all;
}
