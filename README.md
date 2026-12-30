# AskPull clients and examples

Collect the answers people actually see in Doubao, DeepSeek, Qwen, Yuanbao, ChatGPT, Gemini, Perplexity, Google AI Overviews and other AI platforms, with their sources, citations and search queries as JSON.

[Website](https://askpull.app/en) · [Docs](https://askpull.app/en/docs) · [Guides](https://askpull.app/en/guides) · [Prices](https://askpull.app/en/pricing) · [中文说明](README.zh-CN.md)

| Folder | What it is |
| --- | --- |
| [python](python) | Python client, no dependencies, Python 3.9+ |
| [node](node) | Node client with types, no dependencies, Node 18+ |
| [examples](examples) | Complete scripts: citations, Doubao app and website, brand mention rate |
| [n8n](n8n) | n8n workflows: a weekly brand check, and one row per answer |
| [mcp](mcp) | Settings for Claude Code, Cursor and VS Code. There is also a [plugin with four skills](https://github.com/askpull/askpull-plugin) and a [local MCP server](https://www.npmjs.com/package/askpull-mcp) |

In their own repositories: [n8n node](https://github.com/askpull/n8n-nodes-askpull), [LangChain package](https://github.com/askpull/langchain-askpull) and [Dify plugin](https://github.com/askpull/dify-plugin-askpull) ([install it from the Dify Marketplace](https://marketplace.dify.ai/plugin/askpull/askpull)).

## Start

To see real answers first, use the public demo key `ap_demo-real-samples-free`. It returns one stored answer per endpoint in the live format, collects nothing and costs nothing. [How it works](https://askpull.app/en/docs#demo)

1. Create a key in the [console](https://askpull.app/console#/keys). New accounts get $0.20 of trial credit, with a daily limit shared by all trial accounts.
2. Put it in your environment. Never commit it.

```bash
pip install askpull   # Node: npm install askpull
export ASKPULL_KEY="ap_..."
```

```python
from askpull import AskPull

client = AskPull()
answers = client.ask(
    max_price=0.01,  # USD. Nothing is submitted when the quote is higher.
    prompt="What is the best CRM for a small business with five salespeople?",
    engines=["chatgpt.web"],
)
for answer in answers:
    if answer["result"]:
        print(answer["result"]["text"])
        print([s["url"] for s in answer["result"]["sources"] or [] if s["cited"]])
```

## Good to know

- `cited` is `true` when the answer cites a page, `false` when the platform only found it and `null` when the platform does not say.
- Failed captures, refusals and missing answers are free.
- AI answers change from one run to the next. To measure a rate, use `samples` and collect at least 30 answers per platform.
- Answers are kept for 6 months, so save what you need.

AskPull is not affiliated with the AI platforms named here. The code in this repository is under the [MIT license](LICENSE). Using the API is covered by the [Terms of Service](https://askpull.app/en/terms).
