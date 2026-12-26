# Explained step by step: https://askpull.app/en/docs/openai
# pip install openai
import os, uuid
from openai import OpenAI

client = OpenAI(
    base_url="https://api.askpull.app/v1",
    api_key=os.environ["ASKPULL_KEY"],
)
answer = client.chat.completions.create(
    model="chatgpt.web",
    messages=[{"role": "user", "content": "Which noise-cancelling headphones suit long flights?"}],
    extra_headers={"Idempotency-Key": str(uuid.uuid4())},
)
print(answer.choices[0].message.content)
print(answer.askpull["sources"], answer.askpull["charged_micros"])
