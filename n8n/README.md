# n8n workflows

Both use built-in nodes only, so they import into self-hosted n8n and n8n Cloud. Each gets a free quote first and stops when that is over your budget.

| File | What it does |
| --- | --- |
| [weekly-brand-check.json](weekly-brand-check.json) ([中文版](weekly-brand-check.zh.json)) | Every Monday, asks your questions, counts the answers that name your brand and competitors, and writes a short text to send on |
| [collect-answers.json](collect-answers.json) | Asks a question and returns one row per answer, with the pages it cites |

1. Copy the JSON and paste it onto an empty n8n canvas.
2. In `Submit` and `Read task`, and in `Report` for the weekly check, choose one Bearer Auth credential with your AskPull key.
3. Change the questions, platforms and `budget_usd` in `Settings` or `Request`, then run it.

To try them without an account, use the public demo key `ap_demo-real-samples-free`. It is free and always returns the same stored answers.

Full steps, and how to give an AI Agent the tools through MCP: https://askpull.app/en/integrations/n8n
