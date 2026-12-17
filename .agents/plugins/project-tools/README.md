# Project tools plugin

Workspace-local Antigravity plugin with `critic` and `reviewer` agents,
repository rules, and a destructive-command guard.

## MCP servers

`mcp_config.json` registers no servers by default. To opt in, add an entry
for a server your workspace already trusts, then reload the plugin:

```json
{
  "mcpServers": {
    "gopls": {
      "command": "gopls",
      "args": ["mcp"]
    }
  }
}
```

Confirm the command with the installed tool's help before enabling it. Keep
endpoints and credentials in user-level configuration or environment
variables, and leave them out of this file.

## Command guard

`hooks.json` runs `scripts/agent-destructive-command-guard.py` before each
`run_command` call. The script forwards the payload to
`scripts/dev/agent-destructive-command-guard.py` in the active workspace and
denies the command when it cannot find that file. Install the workspace guard
before enabling the plugin, or remove the hook entry in a workspace that does
not use it.
