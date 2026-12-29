# AskPull 客户端和示例

采集用户在豆包、DeepSeek、千问、元宝、ChatGPT、Gemini、Perplexity、Google AI 概览等平台上看到的回答，连同来源、引用和检索词一起返回 JSON。

[网站](https://askpull.app/) · [文档](https://askpull.app/docs) · [教程](https://askpull.app/guides) · [价格](https://askpull.app/pricing) · [English](README.md)

| 目录 | 内容 |
| --- | --- |
| [python](python) | Python 客户端，无依赖，需要 Python 3.9 以上 |
| [node](node) | Node 客户端，带类型，无依赖，需要 Node 18 以上 |
| [examples](examples) | 完整脚本：引用来源、豆包 App 和网页、品牌提及率 |
| [n8n](n8n) | n8n 工作流：先报价，再采集，每条回答一行 |
| [mcp](mcp) | Claude Code、Cursor 和 VS Code 的配置。另有[带 4 个技能的插件](https://github.com/askpull/askpull-plugin)和[本地 MCP 服务](https://www.npmjs.com/package/askpull-mcp) |

另有独立仓库：[n8n 节点](https://github.com/askpull/n8n-nodes-askpull)、[LangChain 工具包](https://github.com/askpull/langchain-askpull)和 [Dify 插件](https://github.com/askpull/dify-plugin-askpull)（[在 Dify 插件市场安装](https://marketplace.dify.ai/plugin/askpull/askpull)）。

## 开始使用

想先看真实返回，可以用公开演示密钥 `ap_demo-real-samples-free`。它返回每个入口一条已存好的真实回答，格式与正式返回相同，不采集也不扣费。[用法说明](https://askpull.app/docs#demo)

1. 在[控制台](https://askpull.app/console#/keys)创建密钥。新账户有 $0.20 试用额度，所有试用账户共用每日总额度。
2. 把密钥放进环境变量，不要提交到代码仓库。

```bash
pip install askpull   # Node: npm install askpull
export ASKPULL_KEY="ap_..."
```

```python
from askpull import AskPull

client = AskPull()
answers = client.ask(
    max_price=0.05,  # 美元。报价更高时不会提交
    prompt="长途飞行适合哪些降噪耳机？",
    engines=["doubao.app", "deepseek.web"],
)
for answer in answers:
    if answer["result"]:
        print(answer["engine"], answer["result"]["text"])
        print([s["url"] for s in answer["result"]["sources"] or [] if s["cited"]])
```

## 使用前要知道

- `cited` 为 `true` 表示正文引用了这个网页，`false` 表示只搜到，`null` 表示平台没有说明。
- 采集失败、AI 拒答和没有回答都不收费。
- AI 每次的回答都可能不同。要算比例，用 `samples` 多次采样，每个平台至少 30 条。
- 回答保存 6 个月，需要更久的请自己保存。

AskPull 与这里提到的 AI 平台没有隶属关系。本仓库的代码使用 [MIT 许可证](LICENSE)，使用接口须遵守[服务条款](https://askpull.app/terms)。
