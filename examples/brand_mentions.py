# Explained step by step: https://askpull.app/en/guides/measure-brand-mentions
import os, time, uuid
import requests

API = "https://api.askpull.app"
AUTH = {"Authorization": "Bearer " + os.environ["ASKPULL_KEY"]}
BUDGET = 0.1  # The most this run may cost, in USD

request = {
    "prompts": [
        "Which noise-cancelling headphones suit long flights?",
        "What are the quietest headphones for an open-plan office?",
        "Which over-ear headphones are worth $300?"
    ],
    "engines": [
        "chatgpt.web"
    ],
    "samples": 12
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

# 4. Work out the rates, free of charge
report = requests.post(API + "/v1/reports/visibility", headers=AUTH, timeout=30, json={
    "task_ids": [task["task_id"]],
    "brand": "Sony",
    "aliases": ["索尼"],
    "domains": ["sony.com"],
    "competitors": ["Bose", {"brand": "Sennheiser", "aliases": ["森海塞尔"]}],
})
report.raise_for_status()

def show(name, rate):
    if rate["value"] is None:
        print(name, "no data")
    else:
        print(f'{name}: {rate["value"]:.0%} ({rate["low"]:.0%} – {rate["high"]:.0%}, {rate["sample_size"]})')

for row in report.json()["rows"]:
    print("\n==", row["engine"], "enough answers:", row["mention_rate"]["enough"])
    show("Citation rate", row["citation_rate"])
    for brand in row["brands"]:
        show(brand["brand"], brand["mention_rate"])
