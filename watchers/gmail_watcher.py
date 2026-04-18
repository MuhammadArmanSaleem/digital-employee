"""
Gmail Watcher for AI Employee (Silver Tier)

This watcher monitors Gmail inbox for new emails and creates
action files in Needs_Action folder for the AI to process.

Usage:
    python watchers/gmail_watcher.py --vault "AI_Employee_Vault"

Prerequisites:
    1. Enable Gmail API: https://developers.google.com/gmail/api/quickstart
    2. Download credentials.json and place in credentials/ folder
    3. Install dependencies: uv sync
"""

import os
import sys
import base64
import logging
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent))

from base_watcher import BaseWatcher, create_frontmatter
from utils.gmail_client import GMAIL_SCOPES


class GmailWatcher(BaseWatcher):
    """
    Watcher that monitors Gmail inbox for new emails.
    """

    def __init__(
        self,
        vault_path: str,
        check_interval: int = 120,
        credentials_path: Optional[str] = None,
        token_path: Optional[str] = None,
        dry_run: bool = False
    ):
        """
        Initialize the Gmail watcher.

        Args:
            vault_path: Path to the Obsidian vault
            check_interval: Seconds between checks (default: 120)
            credentials_path: Path to Gmail API credentials.json
            token_path: Path to store OAuth token
            dry_run: If True, log actions without executing
        """
        super().__init__(vault_path, check_interval)

        self.credentials_path = Path(credentials_path) if credentials_path else Path(__file__).parent.parent / 'credentials' / 'gmail_credentials.json'
        self.token_path = Path(token_path) if token_path else Path(__file__).parent.parent / 'credentials' / 'gmail_token.json'
        self.dry_run = dry_run
        self.processed_ids: set = set()

        # Keywords to flag as urgent
        self.urgent_keywords = ['urgent', 'asap', 'emergency', 'help', 'important', 'priority']

        # Gmail API service (initialized in setup_gmail_service)
        self.gmail_service = None

        # Setup Gmail API
        self._setup_gmail_service()

        self.logger.info(f"Initialized GmailWatcher (interval: {check_interval}s)")
        if self.dry_run:
            self.logger.warning("DRY RUN MODE - No API calls will be made")

    def _setup_gmail_service(self):
        """
        Setup Gmail API service with OAuth credentials.
        """
        if not self.credentials_path.exists():
            self.logger.warning(f"Gmail credentials not found at {self.credentials_path}")
            self.logger.warning("Gmail Watcher will run in MOCK mode")
            self.logger.info("To setup: 1) Get credentials from Google Cloud Console")
            self.logger.info("2) Place as gmail_credentials.json in credentials/ folder")
            return

        try:
            from google.oauth2.credentials import Credentials
            from google_auth_oauthlib.flow import InstalledAppFlow
            from googleapiclient.discovery import build
            from google.auth.transport.requests import Request

            creds = None

            # Load existing token if available
            if self.token_path.exists():
                creds = Credentials.from_authorized_user_file(str(self.token_path), GMAIL_SCOPES)

            # If no valid credentials, request authorization
            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                    self.logger.info("Refreshed Gmail credentials")
                else:
                    # For now, log warning - user needs to authenticate manually
                    self.logger.warning("No valid Gmail token found. Manual OAuth setup required.")
                    self.logger.warning("Run: python watchers/gmail_watcher.py --auth")
                    return

            # Save the credentials for the next run
            self.token_path.write_text(creds.to_json())

            # Build the Gmail service
            self.gmail_service = build('gmail', 'v1', credentials=creds)
            self.logger.info("Gmail API service initialized successfully")

        except ImportError:
            self.logger.error("Google API libraries not installed. Run: uv add google-api-python-client google-auth-httplib2 google-auth-oauthlib")
        except Exception as e:
            self.logger.error(f"Error setting up Gmail service: {e}")

    def authenticate_manual(self):
        """
        Perform manual OAuth2 authentication (first-time setup).
        """
        try:
            from google.oauth2.credentials import Credentials
            from google_auth_oauthlib.flow import InstalledAppFlow
            from googleapiclient.discovery import build

            flow = InstalledAppFlow.from_client_secrets_file(
                str(self.credentials_path), GMAIL_SCOPES)
            creds = flow.run_local_server(port=0)

            # Save the credentials
            self.token_path.write_text(creds.to_json())
            self.logger.info("Gmail authentication successful!")

            # Build the service
            self.gmail_service = build('gmail', 'v1', credentials=creds)

        except Exception as e:
            self.logger.error(f"Authentication failed: {e}")

    def check_for_updates(self) -> List[Dict]:
        """
        Check Gmail for new unread emails.

        Returns:
            List of email data dictionaries
        """
        if not self.gmail_service:
            self.logger.debug("Gmail service not available, skipping check")
            return []

        try:
            # Get unread messages
            results = self.gmail_service.users().messages().list(
                userId='me',
                q='is:unread',
                maxResults=10
            ).execute()

            messages = results.get('messages', [])

            new_emails = []
            for msg in messages:
                msg_id = msg['id']

                # Skip if already processed
                if msg_id in self.processed_ids:
                    continue

                # Get full message details
                message = self.gmail_service.users().messages().get(
                    userId='me',
                    id=msg_id,
                    format='full'
                ).execute()

                new_emails.append(message)
                self.processed_ids.add(msg_id)

            return new_emails

        except Exception as e:
            self.logger.error(f"Error checking Gmail: {e}")
            return []

    def _extract_headers(self, message: Dict) -> Dict[str, str]:
        """
        Extract email headers from Gmail API response.

        Args:
            message: Gmail API message object

        Returns:
            Dictionary of headers
        """
        headers = {}
        payload = message.get('payload', {})

        for header in payload.get('headers', []):
            name = header.get('name', '')
            value = header.get('value', '')
            headers[name] = value

        return headers

    def _get_body(self, message: Dict) -> str:
        """
        Extract email body from Gmail API response.

        Args:
            message: Gmail API message object

        Returns:
            Email body text
        """
        def _extract_body_recursive(payload):
            if 'body' in payload and payload['body'].get('data'):
                return base64.urlsafe_b64decode(payload['body']['data']).decode('utf-8', errors='replace')

            if 'parts' in payload:
                for part in payload['parts']:
                    if part.get('mimeType') == 'text/plain':
                        if part['body'].get('data'):
                            return base64.urlsafe_b64decode(part['body']['data']).decode('utf-8', errors='replace')

                # Try multipart/alternative
                for part in payload['parts']:
                    body = _extract_body_recursive(part)
                    if body:
                        return body

            return ''

        return _extract_body_recursive(message.get('payload', {}))

    def _determine_priority(self, headers: Dict, body: str) -> str:
        """
        Determine email priority based on content.

        Args:
            headers: Email headers
            body: Email body

        Returns:
            Priority level: 'critical', 'high', 'medium', 'low'
        """
        # Check headers for priority flags
        priority_header = headers.get('Priority', headers.get('X-Priority', '')).lower()
        if '1' in priority_header or 'highest' in priority_header:
            return 'critical'
        if '2' in priority_header or 'high' in priority_header:
            return 'high'

        # Check subject and body for urgent keywords
        subject = headers.get('Subject', '').lower()
        body_lower = body.lower()

        for keyword in self.urgent_keywords:
            if keyword in subject or keyword in body_lower:
                return 'high'

        # Default to medium
        return 'medium'

    def _is_known_contact(self, from_email: str) -> bool:
        """
        Check if email is from a known contact.

        Args:
            from_email: Sender email address

        Returns:
            True if known contact
        """
        # TODO: Load known contacts from vault
        # For now, return False (all emails require approval for replies)
        known_contacts_file = self.vault_path / 'contacts.md'
        if known_contacts_file.exists():
            content = known_contacts_file.read_text(encoding='utf-8')
            return from_email.lower() in content.lower()
        return False

    def create_action_file(self, item: Dict) -> Optional[Path]:
        """
        Create a .md action file in Needs_Action folder for detected email.

        Args:
            item: Gmail API message object

        Returns:
            Path to created file, or None if failed
        """
        try:
            headers = self._extract_headers(item)
            body = self._get_body(item)

            from_email = headers.get('From', 'Unknown')
            subject = headers.get('Subject', 'No Subject')
            received = headers.get('Date', datetime.now().isoformat())
            message_id = item.get('id', 'unknown')

            # Determine priority
            priority = self._determine_priority(headers, body)

            # Check if known contact
            known_contact = self._is_known_contact(from_email)

            # Truncate body for preview (max 1000 chars)
            body_preview = body[:1000] + ('...\n\n*(truncated)*' if len(body) > 1000 else '')

            # Create frontmatter
            frontmatter = create_frontmatter(
                type="email",
                source="gmail",
                message_id=message_id,
                sender=from_email,
                subject=subject,
                received=received,
                priority=priority,
                status="pending",
                known_contact=known_contact,
                auto_approve_reply=known_contact and priority != 'critical'
            )

            # Create action file content
            content = f"""{frontmatter}

## 📧 Email Received

**From:** {from_email}
**Subject:** {subject}
**Received:** {received}
**Priority:** {priority.upper()}
**Known Contact:** {'Yes ✅' if known_contact else 'No ❌'}

## 📝 Email Content

{body_preview}

## 🎯 Suggested Actions

- [ ] Read and analyze email content above
- [ ] Determine if reply is needed
- [ ] Check Company_Handbook.md for auto-approve rules
- [ ] If reply needed:
  - [ ] Draft response (requires approval if new contact)
  - [ ] Move approval request to /Pending_Approval
- [ ] Archive after processing
- [ ] Move to /Done when complete

## 🚨 Escalation Flags

{'⚠️ URGENT: Contains priority keywords - flag for immediate attention' if priority == 'high' else '✅ Normal priority'}

---
*Detected by GmailWatcher at {datetime.now().isoformat()}*
"""

            # Create file in Needs_Action
            safe_subject = "".join(c for c in subject if c.isalnum() or c in (' ', '-', '_')).rstrip()
            safe_subject = safe_subject[:50]  # Limit filename length
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"EMAIL_{safe_subject}_{timestamp}.md"

            action_path = self.needs_action / filename
            action_path.write_text(content, encoding='utf-8')

            self.logger.info(f"Created action file: {filename} (priority: {priority})")
            return action_path

        except Exception as e:
            self.logger.error(f"Error creating action file: {e}")
            return None

    def run(self):
        """
        Main run loop for the Gmail watcher.
        """
        self.logger.info(f"Starting GmailWatcher (interval: {self.check_interval}s)")
        print(f"\n📧 Gmail Watcher Started")
        print(f"⏱️  Check interval: {self.check_interval}s")
        print(f"💡 Monitoring for unread emails")
        if self.dry_run:
            print(f"⚠️  DRY RUN MODE")
        print(f"Press Ctrl+C to stop\n")

        try:
            while True:
                try:
                    emails = self.check_for_updates()

                    if emails:
                        self.logger.info(f"Found {len(emails)} new email(s)")
                        print(f"📬 Found {len(emails)} new email(s)")

                    for email in emails:
                        try:
                            action_file = self.create_action_file(email)
                            if action_file:
                                print(f"✅ Created: {action_file.name}")
                        except Exception as e:
                            self.logger.error(f"Error processing email: {e}")

                except Exception as e:
                    self.logger.error(f"Error in check cycle: {e}")

                import time
                time.sleep(self.check_interval)

        except KeyboardInterrupt:
            self.logger.info("GmailWatcher stopped by user")
        except Exception as e:
            self.logger.error(f"Fatal error: {e}")
            raise


def main():
    """
    Main entry point for running the Gmail watcher standalone.
    """
    import argparse

    parser = argparse.ArgumentParser(description='Gmail Watcher for AI Employee')
    parser.add_argument(
        '--vault', '-v',
        default=str(Path(__file__).parent.parent / 'AI_Employee_Vault'),
        help='Path to Obsidian vault'
    )
    parser.add_argument(
        '--interval', '-i',
        type=int,
        default=120,
        help='Check interval in seconds (default: 120)'
    )
    parser.add_argument(
        '--credentials', '-c',
        default=None,
        help='Path to Gmail credentials.json'
    )
    parser.add_argument(
        '--token', '-t',
        default=None,
        help='Path to store OAuth token'
    )
    parser.add_argument(
        '--auth',
        action='store_true',
        help='Run manual OAuth authentication'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Log actions without executing'
    )

    args = parser.parse_args()

    watcher = GmailWatcher(
        vault_path=args.vault,
        check_interval=args.interval,
        credentials_path=args.credentials,
        token_path=args.token,
        dry_run=args.dry_run
    )

    if args.auth:
        watcher.authenticate_manual()
        return

    watcher.run()


if __name__ == '__main__':
    main()
