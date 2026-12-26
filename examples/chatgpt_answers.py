# Explained step by step: https://askpull.app/en/guides/collect-chatgpt-answers
import os, time, uuid
from urllib.parse import urlsplit
import requests

API = "https://api.askpull.app"
AUTH = {"Authorization": "Bearer " + os.environ["ASKPULL_KEY"]}
BUDGET = 0.01  # The most this run may cost, in USD

request = {
    "prompt": "What is the best CRM for a small business with five salespeople? Compare three options with links to their pricing pages.",
    "engines": [
        "chatgpt.web"
    ]
}

# 1. Get a free quote and stop if it is over budget
quote = requests.post(API + "/v1/answers/quote", json=request, timeout=30)
quote.raise_for_status()
cost = quote.json()["max_price_usd"]
print("Costs at most, in USD:", cost)
if cost > BUDGET:
    raise SystemExit("Over budget, nothing was submitted")

# 2. Submit the task
sent = requests.post(API + "/v1/answers", json=request, timeout=30, headers={
    **AUTH,
    "Idempotency-Key": str(uuid.uuid4()),
    "X-Max-Price": str(cost),
})
sent.raise_for_status()
task_url = API + sent.json()["status_url"]

# 3. Wait until it is done
while True:
    task = requests.get(task_url, headers=AUTH, timeout=30).json()
    if task["status"] in ("completed", "partial", "failed"):
        break
    time.sleep(10)

# 4. Read the result, counting each page once
def page(url):
    parts = urlsplit(url)
    return parts.hostname.removeprefix("www.") + parts.path.rstrip("/")

answer = task["requests"][0]
result = answer["result"]
if not result:
    raise SystemExit("No answer: " + str(answer["error"]))
sources = result["sources"] or []
cited = {page(s["url"]) for s in sources if s["cited"]}
found = {page(s["url"]) for s in sources} - cited

print(result["text"])
print("Searches:", result["search_queries"])
print("Cited:", sorted(cited))
print("Found, not cited:", sorted(found))
