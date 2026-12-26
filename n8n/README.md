# n8n workflow

[collect-answers.json](collect-answers.json) asks AI platforms a question and returns one row per answer. It gets a free quote first and stops when that is over your budget.

1. Copy the JSON and paste it onto an empty n8n canvas.
2. In `Submit` and `Read task`, create a Bearer Auth credential with your AskPull key.
3. Change the question, platforms and `budget_usd` in `Request`, then run it.

Full steps, and how to give an AI Agent the tools through MCP: https://askpull.app/en/guides/n8n-dify
