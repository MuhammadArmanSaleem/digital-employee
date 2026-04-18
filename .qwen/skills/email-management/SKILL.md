---
name: email-management
description: |
  Send, draft, search, and manage emails via Gmail API. Includes automatic reply drafting,
  email triage, and human-in-the-loop approval workflow for sensitive actions.
  Use when tasks require email operations, responding to messages, or email management.
---

# Email Management

Manage emails via Gmail API with built-in safety controls and approval workflows.

## Prerequisites

1. **Gmail API Credentials**: Place `gmail_credentials.json` in `credentials/` folder
2. **First-time OAuth**: Run `python watchers/gmail_watcher.py --auth` to authenticate
3. **Dependencies**: Already installed via `uv sync`

## Quick Start

### Start Gmail Watcher (Background Monitoring)

```bash
# Monitor inbox for new emails
uv run python watchers/gmail_watcher.py --vault "AI_Employee_Vault" --interval 120
```

### Send Email (via MCP Server)

```bash
# Start Email MCP Server
uv run python mcp_servers/email_mcp.py

# Use mcp-client to send email
python .qwen/skills/email-management/scripts/send-email.py \
  --to "recipient@example.com" \
  --subject "Hello" \
  --body "This is a test email"
```

## Email Operations

### 1. Send Email

Sends email immediately. Requires approval for new contacts or bulk sends.

**Auto-Approve Rules:**
- Known contacts (in `contacts.md`)
- Single recipient
- No attachments > 5MB

**Requires Approval:**
- New contacts
- Bulk send (>10 recipients)
- Contains attachments
- Payment/financial terms in subject

**Usage:**
```python
# In orchestrator or script
from mcp_servers.email_mcp import EmailMCPServer

server = EmailMCPServer(dry_run=False)
result = server.send_email({
    "to": "client@example.com",
    "subject": "January Invoice",
    "body": "Please find attached your invoice...",
    "approval_required": False
})
```

### 2. Draft Email

Saves email draft to vault without sending. Use for review before sending.

```python
result = server.draft_email({
    "to": "client@example.com",
    "subject": "Meeting Follow-up",
    "body": "Thanks for the productive meeting..."
})
# Draft saved to AI_Employee_Vault/Drafts/
```

### 3. Search Emails

Search Gmail inbox with Gmail search syntax.

```python
result = server.search_emails({
    "query": "is:unread has:attachment",
    "max_results": 10
})
```

**Common Queries:**
- `is:unread` - Unread emails
- `is:important` - Important messages
- `has:attachment` - Emails with attachments
- `from:client@example.com` - From specific sender
- `subject:invoice` - Subject contains "invoice"
- `newer_than:1d` - Received in last day

### 4. Mark as Read

Mark email as read in Gmail.

```python
result = server.mark_as_read({
    "message_id": "gmail_message_id"
})
```

## Email Triage Workflow

When processing emails from Needs_Action folder:

1. **Read** the email action file in `Needs_Action/`
2. **Analyze** priority and required action
3. **Check** Company_Handbook.md for rules
4. **Decide**:
   - If auto-reply appropriate → Draft response
   - If needs human input → Flag for approval
   - If informational only → Mark read & move to Done
5. **Execute** or **Request Approval**
6. **Log** action to audit log
7. **Move** to Done

## Human-in-the-Loop Approval

For sensitive email actions, create approval request:

```markdown
# AI_Employee_Vault/Pending_Approval/EMAIL_REPLY_client_name_20260406.md
---
type: approval_request
action: email_reply
to: client@example.com
subject: Re: Project Update
created: 2026-04-06T10:30:00Z
status: pending
---

## Email Reply Draft

**To:** client@example.com
**Subject:** Re: Project Update

Hi [Name],

Thank you for the update. I've reviewed the project status and...

## To Approve
Move this file to /Approved folder.

## To Reject
Move this file to /Rejected folder.
```

## Safety Rules

From Company_Handbook.md:

| Rule | Threshold |
|------|-----------|
| Auto-reply to known contacts | Yes |
| Auto-reply to new contacts | Requires approval |
| Bulk send (>10 recipients) | Always requires approval |
| Emails with attachments | Review before sending |
| Financial/payment terms | Flag for human review |

## Error Handling

| Error | Recovery |
|-------|----------|
| Gmail API unavailable | Save as draft, alert human |
| Authentication expired | Refresh token or re-authenticate |
| Rate limit hit | Queue email, retry after 1 hour |
| Invalid recipient | Quarantine, alert human |

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Credentials not found | Check `credentials/gmail_credentials.json` exists |
| OAuth token expired | Run `python watchers/gmail_watcher.py --auth` |
| Email not sending | Check `--dry-run` flag is not set |
| Drafts not appearing | Check `AI_Employee_Vault/Drafts/` folder |

## Verification

```bash
# Test email MCP server
uv run python mcp_servers/email_mcp.py --dry-run

# Test Gmail Watcher
uv run python watchers/gmail_watcher.py --dry-run --vault "AI_Employee_Vault"
```
