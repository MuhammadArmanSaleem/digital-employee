"""
Stdio MCP server for Gmail: send, draft, search.

Usage:
  uv run python mcp_servers/email_mcp.py
  uv run python mcp_servers/email_mcp.py --dry-run

Requires: uv sync --extra gmail
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

# Project root on path for utils
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("ai-employee-email")


@mcp.tool()
def send_email(to: str, subject: str, body: str) -> dict:
    """Send a plain-text email via Gmail API."""
    from utils import gmail_client

    return gmail_client.send_message(to, subject, body)


@mcp.tool()
def create_draft(to: str, subject: str, body: str) -> dict:
    """Create a Gmail draft."""
    from utils import gmail_client

    return gmail_client.create_draft(to, subject, body)


@mcp.tool()
def search_messages(query: str, max_results: int = 10) -> dict:
    """Search Gmail with the same query syntax as the Gmail UI."""
    from utils import gmail_client

    return gmail_client.search_messages(query, max_results=max_results)


def main() -> None:
    parser = argparse.ArgumentParser(description="Email MCP server (stdio)")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Log actions only; do not call Gmail API",
    )
    args = parser.parse_args()
    if args.dry_run:
        os.environ["DRY_RUN"] = "true"
    mcp.run()


if __name__ == "__main__":
    main()
