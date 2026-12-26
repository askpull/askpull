# Explained step by step: https://askpull.app/en/guides/deepseek-citations
import os, time, uuid
import re
import requests

API = "https://api.askpull.app"
AUTH = {"Authorization": "Bearer " + os.environ["ASKPULL_KEY"]}
BUDGET = 0.03  # The most this run may cost, in USD

request = {
    "prompt": "经常乘长途航班，哪些头戴式降噪耳机值得买？请列出具体型号、推荐理由和来源。",
    "engines": [
        "deepseek.web"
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

# 4. Turn the citation numbers in the text into addresses
answer = task["requests"][0]
result = answer["result"]
if not result:
    raise SystemExit("No answer: " + str(answer["error"]))
links = {c["id"]: c["url"] for c in result["citations"] or []}
for line in result["markdown"].splitlines():
    numbers = re.findall(r"\[citation:(\d+)\]", line)
    if numbers:
        print("\n" + re.sub(r"\[citation:\d+\]", "", line).strip())
        for number in dict.fromkeys(numbers):
            print("   ", number, links.get(number, "no address given"))
