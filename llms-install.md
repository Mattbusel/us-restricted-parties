# Installing the US Restricted Parties MCP server (for Cline and other AI agents)

A local stdio MCP server, published on PyPI as `us-restricted-parties`. It screens company names against DoD 1260H, FAR Section 889, the FCC Covered List, the UFLPA Entity List, BIOSECURE and the companies those parties own or control. No API key, no account.

## Requirements

- `uv` (provides `uvx`). If `uvx --version` fails, install uv: `curl -LsSf https://astral.sh/uv/install.sh | sh` on macOS/Linux, or `powershell -c "irm https://astral.sh/uv/install.ps1 | iex"` on Windows.

## Steps for Cline

1. Open Cline's MCP settings file (`cline_mcp_settings.json`; in VS Code: MCP Servers, Configure, "Configure MCP Servers").
2. Add this entry under `mcpServers`, keeping any servers already there:

```json
{
  "mcpServers": {
    "us-restricted-parties": {
      "command": "uvx",
      "args": ["us-restricted-parties", "mcp"],
      "timeout": 120,
      "disabled": false,
      "autoApprove": []
    }
  }
}
```

3. Save the file. The first start downloads the package and the latest list release, so allow up to a minute.

Optional environment variables (add an `"env"` object to the entry): `URP_RELEASE` pins a data release tag such as `data-2026-12-13` (default: latest); `URP_CACHE_DIR` keeps release files between runs.

## Check that it works

The server shows as connected with the `screen_names` tool. Ask Cline to call `screen_names` with `{"names": ["Huawei Technologies Co., Ltd."]}`. It returns the lists that name the company.

## Other clients

Claude Code: `claude mcp add us-restricted-parties -- uvx us-restricted-parties mcp`

Cursor, Windsurf, VS Code and Claude Desktop take the same command and args. One-click buttons: https://tools.tensorust.com/mcp#us-restricted-parties

Continuous screening with as-of-date evidence and ownership paths is the hosted Restricted Parties server: https://tools.tensorust.com/mcp#restricted-parties
