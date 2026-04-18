"""
LinkedIn post publisher via Playwright (Silver Tier). Uses a persistent browser profile.

Usage:
  uv run python utils/linkedin_publish.py --text "Hello world" --dry-run
"""

from __future__ import annotations

import argparse
import logging
import os
import sys
from pathlib import Path
from typing import Any, Dict

from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)


def project_root() -> Path:
    return Path(__file__).resolve().parent.parent


def session_dir() -> Path:
    p = os.getenv("LINKEDIN_SESSION_PATH")
    if p:
        return Path(p)
    return project_root() / "credentials" / "linkedin_session"


def is_dry_run() -> bool:
    return os.getenv("DRY_RUN", "true").lower() in ("1", "true", "yes")


def publish_text(text: str, *, dry_run: bool | None = None, headed: bool = False) -> Dict[str, Any]:
    """
    Post plain text to LinkedIn feed. First run: use --headed to log in; session is saved.
    """
    d = is_dry_run() if dry_run is None else dry_run
    if d:
        logger.info("[DRY RUN] LinkedIn publish: %s", text[:200])
        return {"ok": True, "dry_run": True}

    if not text.strip():
        return {"ok": False, "error": "empty_text"}

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return {"ok": False, "error": "playwright_not_installed"}

    sess = session_dir()
    sess.mkdir(parents=True, exist_ok=True)

    try:
        with sync_playwright() as p:
            context = p.chromium.launch_persistent_context(
                user_data_dir=str(sess),
                headless=not headed,
                args=["--disable-blink-features=AutomationControlled"],
            )
            page = context.pages[0] if context.pages else context.new_page()
            page.goto("https://www.linkedin.com/feed/", wait_until="domcontentloaded", timeout=60000)
            page.wait_for_timeout(2000)
            clicked = False
            for sel in (
                'button[aria-label*="Start a post"]',
                "div.share-box-feed-entry__trigger",
            ):
                loc = page.locator(sel).first
                if loc.count() > 0:
                    loc.click(timeout=10000)
                    clicked = True
                    break
            if not clicked:
                context.close()
                return {"ok": False, "error": "could_not_open_composer"}

            page.wait_for_timeout(1500)
            box = page.locator('div[contenteditable="true"][data-placeholder*="What"]').first
            if box.count() == 0:
                box = page.locator('div[contenteditable="true"][role="textbox"]').first
            box.click(timeout=15000)
            box.fill(text)

            for post_sel in ('button:has-text("Post")', 'button[aria-label*="Post"]'):
                post = page.locator(post_sel).first
                if post.count() > 0 and post.is_visible():
                    post.click(timeout=10000)
                    break
            page.wait_for_timeout(3000)
            context.close()
        return {"ok": True}
    except Exception as e:
        logger.exception("LinkedIn publish failed")
        return {"ok": False, "error": str(e)}


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    parser = argparse.ArgumentParser(description="LinkedIn publish helper")
    parser.add_argument("--text", "-t", required=True, help="Post body text")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--headed", action="store_true", help="Show browser (login)")
    args = parser.parse_args()
    if args.dry_run:
        os.environ["DRY_RUN"] = "true"
    else:
        os.environ["DRY_RUN"] = "false"
    r = publish_text(args.text, dry_run=args.dry_run, headed=args.headed)
    print(r)
    sys.exit(0 if r.get("ok") else 1)


if __name__ == "__main__":
    main()
