"""MCP interface for REVERSE ANYTHING X.

The server exposes the existing local analysis pipeline to MCP-compatible AI agents.
Deep analysis is approval-gated and always uses the existing staged-copy workflow.
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP

from .adapters import discover_tool, run_deep_analysis
from .core import analyze_workspace, default_workspace, init_workspace

SERVER_NAME = "REVERSE ANYTHING X"
mcp = FastMCP(SERVER_NAME)

ENGINE_NAMES = ("ghidra", "radare2", "jadx", "apktool", "ilspycmd", "rea")


def _workspace(value: str | None) -> Path:
    return Path(value).expanduser().resolve() if value else default_workspace()


def _target_in_input(workspace: Path, relative_path: str) -> Path:
    """Resolve a target while rejecting traversal and symlinks."""
    root = (workspace / "INPUT").resolve()
    candidate = root / relative_path
    lexical = Path(os.path.abspath(candidate))
    try:
        relative = lexical.relative_to(root)
    except ValueError as exc:
        raise ValueError("The target must be inside WORKSPACE/INPUT.") from exc

    cursor = root
    for part in relative.parts:
        cursor = cursor / part
        if cursor.is_symlink():
            raise ValueError("Symbolic links are not accepted as analysis targets.")

    target = candidate.resolve(strict=True)
    if root not in target.parents or not target.is_file():
        raise ValueError("The target must be an existing file inside WORKSPACE/INPUT.")
    return target


@mcp.tool()
def rax_status() -> dict[str, Any]:
    """Show REVERSE ANYTHING X version, workspace path, and installed analysis engines."""
    from . import __version__

    return {
        "name": SERVER_NAME,
        "version": __version__,
        "workspace": str(default_workspace()),
        "engines": {
            name: {"available": discover_tool(name) is not None}
            for name in ENGINE_NAMES
        },
        "capabilities": [
            "workspace_inventory",
            "sha256_manifest",
            "format_classification",
            "approval_gated_static_analysis",
            "evidence_index",
        ],
        "not_included": [
            "dynamic_execution_or_sandbox",
            "automatic_AAB_or_IPA_decompilation",
            "universal_source_recovery",
        ],
    }


@mcp.tool()
def rax_init_workspace(path: str | None = None) -> dict[str, str]:
    """Create the standard INPUT, ANALYSIS, REBUILT_PROJECT, TESTS and LOGS folders."""
    created = init_workspace(Path(path) if path else default_workspace())
    return {"workspace": str(created), "input": str(created / "INPUT")}


@mcp.tool()
def rax_inventory(workspace: str | None = None) -> dict[str, Any]:
    """Inventory files in WORKSPACE/INPUT; hash and classify them without executing targets."""
    selected = _workspace(workspace)
    summary = analyze_workspace(selected)
    return summary


@mcp.tool()
def rax_analyze_file(
    relative_path: str,
    approved: bool = False,
    workspace: str | None = None,
    timeout_seconds: int = 1800,
    rea_function: str | None = None,
    rea_provider: str = "ghidra",
) -> dict[str, Any]:
    """Run matching installed static-analysis engines on a staged copy of one input file.

    The caller must explicitly set approved=true after confirming authorisation.
    The original file is hash-checked and never intentionally modified or executed.
    """
    if approved is not True:
        raise ValueError(
            "Analysis not started. Confirm you are authorised to inspect this file, "
            "then call again with approved=true."
        )
    if not 1 <= timeout_seconds <= 86400:
        raise ValueError("timeout_seconds must be between 1 and 86400.")
    selected = _workspace(workspace)
    target = _target_in_input(selected, relative_path)
    return run_deep_analysis(
        target,
        selected,
        timeout=timeout_seconds,
        rea_function=rea_function,
        rea_provider=rea_provider,
    )


@mcp.tool()
def rax_read_report(relative_path: str, workspace: str | None = None) -> dict[str, str]:
    """Read a generated Markdown/JSON/CSV report from WORKSPACE/ANALYSIS only."""
    selected = _workspace(workspace)
    root = (selected / "ANALYSIS").resolve()
    candidate = root / relative_path
    lexical = Path(os.path.abspath(candidate))
    try:
        relative = lexical.relative_to(root)
    except ValueError as exc:
        raise ValueError("Reports can only be read from WORKSPACE/ANALYSIS.") from exc
    cursor = root
    for part in relative.parts:
        cursor = cursor / part
        if cursor.is_symlink():
            raise ValueError("Symbolic links are not accepted.")
    report = candidate.resolve(strict=True)
    if root not in report.parents or not report.is_file():
        raise ValueError("The requested report does not exist inside WORKSPACE/ANALYSIS.")
    if report.suffix.lower() not in {".md", ".json", ".csv", ".txt"}:
        raise ValueError("Only Markdown, JSON, CSV and TXT reports can be read.")
    if report.stat().st_size > 2_000_000:
        raise ValueError("Report exceeds the 2 MB MCP response limit.")
    return {"path": str(report.relative_to(root)), "content": report.read_text(encoding="utf-8", errors="replace")}


def main() -> None:
    """Run over stdio by default; optional HTTP transport binds to localhost."""
    transport = os.environ.get("RAX_MCP_TRANSPORT", "stdio").strip().lower()
    if transport not in {"stdio", "streamable-http"}:
        raise SystemExit("RAX_MCP_TRANSPORT must be 'stdio' or 'streamable-http'.")
    if transport == "streamable-http":
        mcp.settings.host = os.environ.get("RAX_MCP_HOST", "127.0.0.1")
        mcp.settings.port = int(os.environ.get("RAX_MCP_PORT", "8000"))
    mcp.run(transport=transport)


if __name__ == "__main__":
    main()
