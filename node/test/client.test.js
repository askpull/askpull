import { test } from "node:test";
import assert from "node:assert/strict";
import { createServer } from "node:http";
import { AskPull, AskPullError, OverBudget } from "../index.js";

async function api(t, ...replies) {
  const seen = [];
  const server = createServer(async (req, res) => {
    let body = "";
    for await (const chunk of req) body += chunk;
    seen.push({ path: req.url, headers: req.headers, body: body && JSON.parse(body) });
    const [status, reply, headers = {}] = replies.shift();
    res.writeHead(status, headers).end(JSON.stringify(reply));
  });
  await new Promise((done) => server.listen(0, "127.0.0.1", done));
  t.after(() => (server.closeAllConnections(), server.close()));
  return { seen, client: new AskPull({ apiKey: "ap_test", baseUrl: `http://127.0.0.1:${server.address().port}` }) };
}
const request = { prompt: "Q", engines: ["chatgpt.web"] };

test("ask quotes, submits, waits and reads every page", async (t) => {
  const { client, seen } = await api(
    t,
    [200, { max_price_usd: 0.0018 }],
    [202, { task_id: "task_1" }],
    [200, { status: "processing", requests: [] }],
    [200, { status: "partial", requests: [] }],
    [200, { status: "partial", requests: [1, 2], next_offset: 10 }],
    [200, { status: "partial", requests: [3], next_offset: null }],
  );
  assert.deepEqual(await client.ask(request, { maxPrice: 0.01, interval: 1 }), [1, 2, 3]);
  assert.equal(seen[0].headers.authorization, undefined);
  assert.equal(seen[1].headers.authorization, "Bearer ap_test");
  assert.equal(seen[1].headers["x-max-price"], "0.001800");
  assert.ok(seen[1].headers["idempotency-key"]);
  assert.deepEqual(seen[1].body, request);
  assert.equal(seen.at(-1).path, "/v1/tasks/task_1?offset=10");
});

test("nothing is submitted over budget or without one", async (t) => {
  const { client, seen } = await api(t, [200, { max_price_usd: 0.02 }]);
  await assert.rejects(client.submit(request, { maxPrice: 0.01 }), OverBudget);
  await assert.rejects(client.submit(request, {}), TypeError);
  assert.equal(seen.length, 1);
});

test("a resend keeps the same key", async (t) => {
  const { client, seen } = await api(
    t,
    [200, { max_price_usd: 0.0018 }],
    [503, { error: "unavailable" }, { "Retry-After": "0" }],
    [429, { error: "rate_limited" }, { "Retry-After": "0" }],
    [202, { task_id: "task_1" }],
  );
  await client.submit(request, { maxPrice: 0.01 });
  assert.equal(new Set(seen.slice(1).map((s) => s.headers["idempotency-key"])).size, 1);
  assert.equal(seen.length, 4);
});

test("rejections are not retried and redirects are not followed", async (t) => {
  const { client, seen } = await api(t, [402, { error: "insufficient_balance" }], [302, {}, { Location: "http://127.0.0.1:1/" }]);
  await assert.rejects(client.task("task_1"), (e) => e instanceof AskPullError && e.status === 402 && e.code === "insufficient_balance");
  await assert.rejects(client.task("task_1"), AskPullError);
  assert.equal(seen.length, 2);
});

test("waiting gives up", async (t) => {
  const { client } = await api(t, [200, { status: "queued", requests: [] }]);
  await assert.rejects(client.wait("task_1", { interval: 10, timeout: 5 }), /still queued/);
});
