# MCP server

`https://mcp.askpull.app/mcp` is a remote server over Streamable HTTP, so there is nothing to install. Keep your key in `ASKPULL_KEY`.

**Claude Code**

```bash
claude mcp add --transport http askpull https://mcp.askpull.app/mcp \
  --header "Authorization: Bearer $ASKPULL_KEY"
```

**Cursor**: copy [cursor.json](cursor.json) to `~/.cursor/mcp.json`.

**VS Code**: copy [vscode.json](vscode.json) to `.vscode/mcp.json`. It asks for the key and stores it securely.

Every paid tool needs a price ceiling in USD, and quotes are free. The tools are listed at https://askpull.app/en/mcp
