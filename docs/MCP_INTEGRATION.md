# REVERSE ANYTHING X — MCP Integration

REVERSE ANYTHING X exposes its existing local analysis pipeline as tools that an MCP-compatible AI agent can call. The MCP server is an interface to the Python package; it does not replace Ghidra, radare2, JADX, Apktool, ILSpy or REA.

## Current MCP tools

| Tool | Purpose | Safety |
|---|---|---|
| `rax_status` | Version, workspace and detected engine availability | Read-only |
| `rax_init_workspace` | Create the standard workspace folders | Creates folders |
| `rax_inventory` | Classify and hash files in `WORKSPACE/INPUT`; generate inventory reports | Does not execute targets |
| `rax_analyze_file` | Select and invoke matching installed static-analysis engines | Requires explicit `approved=true`; analyses a staged copy |
| `rax_read_report` | Read generated Markdown, JSON, CSV or TXT reports | Restricted to `WORKSPACE/ANALYSIS` |

The server rejects path traversal and symbolic-link targets. Deep analysis requires the caller to confirm authorisation. It uses the same staged-copy, SHA-256 verification and engine adapters as the CLI. This is **not a sandbox**: parsers process untrusted files, so use an isolated machine for suspicious samples.

## Install

Python 3.10+ is required. Install the optional MCP dependency in the repository:

```powershell
python -m pip install -e ".[mcp]"
```

Make sure the required external engines are installed separately and available on `PATH` (or configured using the environment variables documented in [ENGINE_SETUP.md](ENGINE_SETUP.md)).

Initialise the workspace and check the engines:

```powershell
reverse-anything init-workspace
reverse-anything doctor
```

Place copies of files you own or are authorised to inspect in the sibling `WORKSPACE/INPUT` folder.

## Claude Desktop / local stdio clients

Use the absolute path to the Python executable from the environment where the package was installed. Example configuration:

```json
{
  "mcpServers": {
    "reverse-anything-x": {
      "command": "C:\\path\\to\\venv\\Scripts\\reverse-anything-mcp.exe",
      "args": []
    }
  }
}
```

If the console entry point is not on PATH, use the environment's Python executable:

```json
{
  "mcpServers": {
    "reverse-anything-x": {
      "command": "C:\\path\\to\\venv\\Scripts\\python.exe",
      "args": ["-m", "reverse_anything_x.mcp_server"]
    }
  }
}
```

Restart the MCP client after saving its configuration. The server uses stdio by default and does not expose a network listener.

## Streamable HTTP for remote MCP hosts

The server also supports the MCP Streamable HTTP transport. By default it binds to loopback only:

```powershell
$env:RAX_MCP_TRANSPORT = "streamable-http"
$env:RAX_MCP_HOST = "127.0.0.1"
$env:RAX_MCP_PORT = "8000"
reverse-anything-mcp
```

The local endpoint is normally `http://127.0.0.1:8000/mcp`. Confirm the actual endpoint shown by the installed MCP SDK. To connect a remote AI service, deploy this server on a reachable host behind an authenticated HTTPS reverse proxy or an equivalent access-control layer. **Do not bind it to a public interface without authentication and TLS.** The MCP server itself does not implement user authentication, tenant isolation or a hosted multi-user service.

ChatGPT remote MCP connections require a reachable, properly secured remote endpoint and availability of MCP connector/developer features in the ChatGPT account. A local stdio process is not directly reachable by a cloud-hosted agent.

## Example agent workflow

1. Call `rax_status` and report which engines are installed.
2. Call `rax_inventory` to identify files and hashes.
3. Ask the user to confirm they own the target or have permission to inspect it.
4. Call `rax_analyze_file` with the relative path and `approved=true` only after that confirmation.
5. Read `DEEP_ANALYSIS_REPORT.md` and `EVIDENCE_INDEX.md` with `rax_read_report`.
6. Separate direct tool observations, decompiler output, inferences and unknowns. Never claim decompiled output is original source.

## Data handling

The core CLI does not upload target files to a remote service. Local MCP stdio keeps tool communication on the host. If you expose Streamable HTTP, protect the endpoint and consider the sensitivity of analysis reports. Optional REA/provider workflows may send analysis results to the provider configured by the user; review that provider's data policy before analysing confidential samples.

## Troubleshooting

- `No module named mcp`: install with `python -m pip install -e ".[mcp]"`.
- Engine reported unavailable: install it separately and verify `reverse-anything doctor`.
- Empty inventory: confirm the workspace path and put input copies in `WORKSPACE/INPUT`.
- Analysis refused: review the sample and explicitly approve only authorised static analysis.
- MCP client cannot start the process: verify the absolute Python/entry-point path and restart the client.
