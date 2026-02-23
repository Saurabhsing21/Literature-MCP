# Client Config Examples (Literature MCP)

## Before using these configs
1. Ensure dependencies are installed for this project environment.
2. Validate tool list locally:

```bash
PYTHONPATH=/Users/apple/Projects/Agent4agent/literature-mcp/src python3 -m literature_mcp.cli --list-tools
```

## Files
- `claude_desktop_config.json`: sample block for Claude Desktop MCP config.
- `codex_mcp_config.json`: sample block for Codex MCP config.

If your client already has other servers configured, merge only the `literature-mcp` object under `mcpServers`.
