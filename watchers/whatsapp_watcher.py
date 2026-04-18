"""
WhatsApp Watcher for AI Employee (Silver Tier)

This watcher monitors WhatsApp Web for new messages and creates
action files in Needs_Action folder for the AI to process.

Uses Playwright for browser automation to read WhatsApp Web messages.

Usage:
    python watchers/whatsapp_watcher.py --vault "AI_Employee_Vault"

Prerequisites:
    1. Install Playwright: uv add playwright
    2. Install browsers: uv run playwright install
    3. First run will require QR code scan
    4. Session will be saved for future runs

Warning:
    Be aware of WhatsApp's Terms of Service when using automation.
    This is for educational purposes only.
"""

import os
import sys
import time
import json
import logging
import re
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from base_watcher import BaseWatcher, create_frontmatter


class WhatsAppWatcher(BaseWatcher):
    """
    Watcher that monitors WhatsApp Web for new messages.
    """

    def __init__(
        self,
        vault_path: str,
        check_interval: int = 30,
        session_path: Optional[str] = None,
        headless: bool = True,
        dry_run: bool = False
    ):
        """
        Initialize the WhatsApp watcher.

        Args:
            vault_path: Path to the Obsidian vault
            check_interval: Seconds between checks (default: 30)
            session_path: Path to store browser session
            headless: Run browser in headless mode
            dry_run: If True, log actions without executing
        """
        super().__init__(vault_path, check_interval)

        self.session_path = Path(session_path) if session_path else Path(__file__).parent.parent / 'credentials' / 'whatsapp_session'
        self.session_path.mkdir(parents=True, exist_ok=True)
        self.headless = headless
        self.dry_run = dry_run

        # Keywords to flag as urgent
        self.urgent_keywords = ['urgent', 'asap', 'invoice', 'payment', 'help', 'emergency', 'important']

        # Track processed messages
        self.processed_ids: set = set()

        # Load known contacts
        self.known_contacts = self._load_known_contacts()

        self.logger.info(f"Initialized WhatsAppWatcher (interval: {check_interval}s)")
        if self.dry_run:
            self.logger.warning("DRY RUN MODE - No browser automation will occur")

    def _load_known_contacts(self) -> Dict[str, str]:
        """
        Load known contacts from vault.

        Returns:
            Dictionary of contact name -> phone number
        """
        contacts_file = self.vault_path / 'contacts.md'
        contacts = {}

        if contacts_file.exists():
            try:
                content = contacts_file.read_text(encoding='utf-8')
                # Simple parsing - look for contact entries
                for line in content.split('\n'):
                    if '|' in line and '@' not in line:  # Phone contacts, not email
                        parts = [p.strip() for p in line.split('|')]
                        if len(parts) >= 2:
                            contacts[parts[0].lower()] = parts[1]
            except Exception as e:
                self.logger.error(f"Error loading contacts: {e}")

        return contacts

    def _is_known_contact(self, chat_name: str) -> bool:
        """
        Check if message is from a known contact.

        Args:
            chat_name: Name/phone from chat

        Returns:
            True if known contact
        """
        chat_lower = chat_name.lower()
        for contact_name in self.known_contacts.keys():
            if contact_name in chat_lower or chat_lower in contact_name:
                return True
        return False

    def _determine_priority(self, text: str) -> str:
        """
        Determine message priority based on content.

        Args:
            text: Message text

        Returns:
            Priority level: 'critical', 'high', 'medium', 'low'
        """
        text_lower = text.lower()

        # Check for urgent keywords
        for keyword in self.urgent_keywords:
            if keyword in text_lower:
                return 'high'

        # Check for question marks (may need response)
        if '?' in text:
            return 'medium'

        return 'low'

    def _contains_action_keyword(self, text: str) -> Optional[str]:
        """
        Check if message contains action-triggering keywords.

        Args:
            text: Message text

        Returns:
            Keyword found or None
        """
        text_lower = text.lower()
        for keyword in self.urgent_keywords:
            if keyword in text_lower:
                return keyword
        return None

    def check_for_updates(self) -> List[Dict]:
        """
        Check WhatsApp Web for new messages.

        Returns:
            List of message data dictionaries
        """
        if self.dry_run:
            self.logger.debug("Dry run mode, skipping WhatsApp check")
            return []

        try:
            from playwright.sync_api import sync_playwright

            messages = []

            with sync_playwright() as p:
                # Launch browser with persistent session
                browser = p.chromium.launch_persistent_context(
                    user_data_dir=str(self.session_path),
                    headless=self.headless,
                    viewport={'width': 1280, 'height': 720}
                )

                # Check if page is already open
                if len(browser.pages) > 0:
                    page = browser.pages[0]
                else:
                    page = browser.new_page()

                # Navigate to WhatsApp Web
                page.goto('https://web.whatsapp.com', wait_until='domcontentloaded')

                # Wait for chat list to load (with timeout)
                try:
                    page.wait_for_selector('[data-testid="chat-list"]', timeout=10000)
                except Exception as e:
                    self.logger.warning("Timeout waiting for chat list. QR code may need scanning.")
                    self.logger.warning("Please scan QR code and try again.")
                    browser.close()
                    return []

                # Find unread chats
                try:
                    # Get all chat items
                    chat_items = page.query_selector_all('div[role="gridcell"]')

                    for chat_item in chat_items:
                        try:
                            # Get chat name
                            name_element = chat_item.query_selector('span[title]')
                            if not name_element:
                                continue

                            chat_name = name_element.get_attribute('title')

                            # Check for unread badge
                            unread_badge = chat_item.query_selector('[class*="unread"]')
                            if not unread_badge:
                                continue

                            # Click on chat to read messages
                            chat_item.click()
                            page.wait_for_timeout(1000)

                            # Get recent messages
                            message_elements = page.query_selector_all('div[class*="message-in"]')

                            for msg_elem in message_elements[-5:]:  # Last 5 messages
                                try:
                                    text = msg_elem.inner_text()
                                    timestamp = datetime.now().isoformat()

                                    # Check if contains action keywords
                                    action_keyword = self._contains_action_keyword(text)

                                    if action_keyword or unread_badge:
                                        messages.append({
                                            'chat_name': chat_name,
                                            'text': text,
                                            'timestamp': timestamp,
                                            'action_keyword': action_keyword,
                                            'message_id': f"{chat_name}_{timestamp}"
                                        })
                                except:
                                    continue

                        except Exception as e:
                            self.logger.debug(f"Error processing chat: {e}")
                            continue

                except Exception as e:
                    self.logger.error(f"Error reading messages: {e}")

                browser.close()

            # Filter out already processed messages
            new_messages = []
            for msg in messages:
                if msg['message_id'] not in self.processed_ids:
                    new_messages.append(msg)
                    self.processed_ids.add(msg['message_id'])

            return new_messages

        except ImportError:
            self.logger.error("Playwright not installed. Run: uv add playwright && uv run playwright install")
            return []
        except Exception as e:
            self.logger.error(f"Error checking WhatsApp: {e}")
            return []

    def create_action_file(self, item: Dict) -> Optional[Path]:
        """
        Create a .md action file in Needs_Action folder for detected message.

        Args:
            item: Message data dictionary

        Returns:
            Path to created file, or None if failed
        """
        try:
            chat_name = item.get('chat_name', 'Unknown')
            text = item.get('text', '')
            timestamp = item.get('timestamp', datetime.now().isoformat())
            action_keyword = item.get('action_keyword')
            message_id = item.get('message_id', 'unknown')

            # Determine priority
            priority = self._determine_priority(text)

            # Check if known contact
            known_contact = self._is_known_contact(chat_name)

            # Truncate message for preview (max 500 chars)
            message_preview = text[:500] + ('...\n\n*(truncated)*' if len(text) > 500 else '')

            # Create frontmatter
            frontmatter = create_frontmatter(
                type="whatsapp_message",
                source="whatsapp",
                chat_name=chat_name,
                priority=priority,
                status="pending",
                known_contact=known_contact,
                action_keyword=action_keyword or "none",
                message_id=message_id,
                received=timestamp
            )

            # Create action file content
            content = f"""{frontmatter}

## 💬 WhatsApp Message Received

**From:** {chat_name}
**Received:** {timestamp}
**Priority:** {priority.upper()}
**Known Contact:** {'Yes ✅' if known_contact else 'No ❌'}
**Action Keyword:** {action_keyword if action_keyword else 'None'}

## 📝 Message Content

{message_preview}

## 🎯 Suggested Actions

- [ ] Read and analyze message content above
- [ ] Determine if reply is needed
- [ ] Check Company_Handbook.md for auto-approve rules
- [ ] If reply needed:
  - [ ] Draft response (requires approval if new contact)
  - [ ] Move approval request to /Pending_Approval
- [ ] Mark as read in WhatsApp Web
- [ ] Move to /Done when complete

## 🚨 Escalation Flags

{'⚠️ URGENT: Contains action keyword: **' + action_keyword + '**' if action_keyword else '✅ Normal priority'}

---
*Detected by WhatsAppWatcher at {datetime.now().isoformat()}*
"""

            # Create file in Needs_Action
            safe_name = "".join(c for c in chat_name if c.isalnum() or c in (' ', '-', '_')).rstrip()
            safe_name = safe_name[:30]  # Limit filename length
            timestamp_str = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"WHATSAPP_{safe_name}_{timestamp_str}.md"

            action_path = self.needs_action / filename
            action_path.write_text(content, encoding='utf-8')

            self.logger.info(f"Created action file: {filename} (priority: {priority})")
            return action_path

        except Exception as e:
            self.logger.error(f"Error creating action file: {e}")
            return None

    def run(self):
        """
        Main run loop for the WhatsApp watcher.
        """
        self.logger.info(f"Starting WhatsAppWatcher (interval: {self.check_interval}s)")
        print(f"\n💬 WhatsApp Watcher Started")
        print(f"⏱️  Check interval: {self.check_interval}s")
        print(f"💡 Monitoring WhatsApp Web for messages")
        print(f"🔐 Session stored in: {self.session_path}")
        if self.dry_run:
            print(f"⚠️  DRY RUN MODE")
        print(f"\n⚠️  Note: First run requires QR code scan")
        print(f"Press Ctrl+C to stop\n")

        try:
            while True:
                try:
                    messages = self.check_for_updates()

                    if messages:
                        self.logger.info(f"Found {len(messages)} new message(s)")
                        print(f"💬 Found {len(messages)} new message(s)")

                    for message in messages:
                        try:
                            action_file = self.create_action_file(message)
                            if action_file:
                                print(f"✅ Created: {action_file.name}")
                        except Exception as e:
                            self.logger.error(f"Error processing message: {e}")

                except Exception as e:
                    self.logger.error(f"Error in check cycle: {e}")

                time.sleep(self.check_interval)

        except KeyboardInterrupt:
            self.logger.info("WhatsAppWatcher stopped by user")
        except Exception as e:
            self.logger.error(f"Fatal error: {e}")
            raise


def main():
    """
    Main entry point for running the WhatsApp watcher standalone.
    """
    import argparse

    parser = argparse.ArgumentParser(description='WhatsApp Watcher for AI Employee')
    parser.add_argument(
        '--vault', '-v',
        default=str(Path(__file__).parent.parent / 'AI_Employee_Vault'),
        help='Path to Obsidian vault'
    )
    parser.add_argument(
        '--interval', '-i',
        type=int,
        default=30,
        help='Check interval in seconds (default: 30)'
    )
    parser.add_argument(
        '--session', '-s',
        default=None,
        help='Path to store browser session'
    )
    parser.add_argument(
        '--headed',
        action='store_true',
        help='Run browser in visible mode (for debugging)'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Log actions without executing'
    )

    args = parser.parse_args()

    watcher = WhatsAppWatcher(
        vault_path=args.vault,
        check_interval=args.interval,
        session_path=args.session,
        headless=not args.headed,
        dry_run=args.dry_run
    )

    watcher.run()


if __name__ == '__main__':
    main()
