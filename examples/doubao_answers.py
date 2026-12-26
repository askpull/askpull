# Explained step by step: https://askpull.app/en/guides/collect-doubao-answers
import os, time, uuid
from collections import Counter
from urllib.parse import urlsplit
import requests

API = "https://api.askpull.app"
AUTH = {"Authorization": "Bearer " + os.environ["ASKPULL_KEY"]}
BUDGET = 0.05  # The most this run may cost, in USD

request = {
    "prompt": "经常乘长途航班，哪些头戴式降噪耳机值得买？请列出具体型号、推荐理由和来源。",
    "engines": [
        "doubao.app",
        "doubao.web"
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

# 4. Read the app and the website separately
for item in task["requests"]:
    result = item["result"]
    print("\n==", item["engine"])
    if not result:
        print("No answer:", item["error"])
        continue
    sources = result["sources"] or []
    sites = Counter(urlsplit(s["url"]).hostname for s in sources)
    print(result["text"][:200])
    print("Searches:", result["search_queries"])
    print("Most listed sites:", sites.most_common(5))
    print("Cited:", [s["url"] for s in sources if s["cited"]])
    print("Products:", [p["title"] for p in result["shopping_cards"] or []])
