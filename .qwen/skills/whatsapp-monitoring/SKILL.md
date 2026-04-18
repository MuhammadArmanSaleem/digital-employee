---
name: whatsapp-monitoring
description: |
  Monitor WhatsApp Web for new messages, detect action keywords, and create
  action files for AI processing. Includes message triage, priority detection,
  and response drafting with human-in-the-loop approval.
---

# WhatsApp Monitoring

Monitor and respond to WhatsApp messages autonomously.

## Prerequisites

1. **Playwright Installed**: `uv add playwright && uv run playwright install`
2. **WhatsApp Web Session**: First-time QR code scan required
3. **Session Storage**: Saved in `credentials/whatsapp_session/`

## Quick Start

### Start WhatsApp Watcher

```bash
# Monitor WhatsApp Web
uv run python watchers/whatsapp_watcher.py --vault "AI_Employee_Vault" --interval 30
```

### First-Time Setup

1. Run watcher with visible browser:
   ```bash
   uv run python watchers/whatsapp_watcher.py --vault "AI_Employee_Vault" --headed
   ```

2. Scan QR code with WhatsApp mobile app

3. Session will be saved for future runs

4. Subsequent runs can use headless mode (default)

## Message Monitoring

### How It Works

1. **Browser Opens**: WhatsApp Web loads with saved session
2. **Scan Unread Chats**: Identifies chats with unread messages
3. **Extract Messages**: Reads recent messages from each chat
4. **Keyword Detection**: Flags messages with action keywords
5. **Create Action Files**: Generates `.md` files in Needs_Action

### Action Keywords

Default keywords that trigger action file creation:

- `urgent`
- `asap`
- `invoice`
- `payment`
- `help`
- `emergency`
- `important`

**Customize**: Edit `urgent_keywords` list in `whatsapp_watcher.py`

### Message Priority Detection

| Priority | Trigger | Response Time |
|----------|---------|---------------|
| **Critical** | "emergency", "urgent" + known contact | Immediate |
| **High** | Contains action keyword | 4 hours |
| **Medium** | Question mark (?) | 24 hours |
| **Low** | General message | 7 days |

## Message Triage Workflow

### When Message Detected

1. **WhatsApp Watcher** detects new message
2. **Checks** for action keywords
3. **Determines** priority
4. **Creates** action file in Needs_Action:
   ```
   WHATSAPP_contact_name_20260406_103000.md
   ```

### Action File Structure

```markdown
---
type: whatsapp_message
source: whatsapp
chat_name: John Doe
priority: high
status: pending
known_contact: true
action_keyword: invoice
message_id: John Doe_2026-04-06T10:30:00
received: 2026-04-06T10:30:00
---

## 💬 WhatsApp Message Received

**From:** John Doe
**Received:** 2026-04-06T10:30:00
**Priority:** HIGH
**Known Contact:** Yes ✅
**Action Keyword:** invoice

## 📝 Message Content

Hey, can you send me the invoice for last month's project?

## 🎯 Suggested Actions

- [ ] Read and analyze message content above
- [ ] Determine if reply is needed
- [ ] Check Company_Handbook.md for auto-approve rules
- [ ] If reply needed:
  - [ ] Draft response (requires approval if new contact)
  - [ ] Move approval request to /Pending_Approval
- [ ] Mark as read in WhatsApp Web
- [ ] Move to /Done when complete

---
*Detected by WhatsAppWatcher at 2026-04-06T10:30:00*
```

## Response Drafting

### Auto-Reply Rules (from Company_Handbook)

| Scenario | Auto-Reply | Requires Approval |
|----------|------------|-------------------|
| Known contact + simple question | ✅ Yes | - |
| Known contact + complex request | - | ❌ Draft for review |
| New contact | - | ❌ Always |
| Contains payment terms | - | ❌ Always |
| Emergency/urgent | - | ❌ Flag for immediate human review |

### Draft Response Template

```markdown
# AI_Employee_Vault/Pending_Approval/WHATSAPP_REPLY_contact_20260406.md
---
type: approval_request
action: whatsapp_reply
chat_name: John Doe
created: 2026-04-06T10:35:00Z
status: pending
priority: high
---

## Reply Draft

**To:** John Doe
**Original Message:** "Hey, can you send me the invoice for last month's project?"

**Proposed Reply:**

Hi John! Sure, I'll generate that invoice right away. Let me pull up the details and send it over. You should receive it via email within the next hour.

Thanks!

## Context

- Known contact (in contacts.md)
- Requesting invoice for March 2026
- Invoice amount: $1,500 (from records)
- Will send via email after approval

## To Approve
Move this file to /Approved folder to send reply.

## To Reject
Move this file to /Rejected folder.
```

## Sending Replies via WhatsApp

After approval, use Playwright to send reply:

```bash
# Using Playwright MCP
python .qwen/skills/browsing-with-playwright/scripts/mcp-client.py call \
  -u http://localhost:8808 \
  -t browser_navigate \
  -p '{"url": "https://web.whatsapp.com"}'

# Find and click on chat
# Type message
# Send
```

**Note**: Full WhatsApp send automation requires additional implementation. Current watcher is **read-only** for Bronze/Silver tier.

## Contact Management

### Known Contacts

Store contacts in `AI_Employee_Vault/contacts.md`:

```markdown
# Contacts

## WhatsApp Contacts

| Name | Phone/Identifier | Notes |
|------|------------------|-------|
| John Doe | +1234567890 | Client - Project A |
| Jane Smith | +0987654321 | Vendor - Supplies |
| Team Group | "Team Alpha" | Internal team |

## Email Contacts

| Name | Email | Notes |
|------|-------|-------|
| Client Corp | billing@clientcorp.com | Monthly retainer |
```

**Why it matters:** Known contacts get auto-approved for replies, new contacts require approval.

## Message Extraction

### Complex Multi-Message Conversations

WhatsApp watcher reads last 5 messages per chat. For longer context:

1. Manually export conversation from WhatsApp
2. Save to vault as `WhatsApp/Conversation_contact_date.md`
3. Reference in action file

### Media Messages

Current implementation handles **text only**. For images/documents:

1. Manually download media
2. Save to vault `Inbox/Drop/`
3. FileSystemWatcher will process it

## Safety Rules

**Always require approval:**
- Replying to new contacts
- Sending documents/files
- Sharing any financial information
- Making commitments on behalf of human

**Can auto-reply:**
- Simple acknowledgments to known contacts
- Status updates ("I'll look into this and get back to you")
- Scheduling confirmations

**Never do:**
- Initiate conversations
- Send messages outside business hours (8 AM - 8 PM)
- Share confidential information
- Make promises or commitments

## Error Handling

| Error | Recovery |
|-------|----------|
| Session expired | Re-scan QR code (run with --headed flag) |
| WhatsApp Web not loading | Restart browser, check internet |
| Messages not detected | Increase check interval, verify selectors |
| Browser crash | Auto-restart on next check cycle |

## Troubleshooting

| Issue | Solution |
|-------|----------|
| QR code required every time | Check session folder permissions |
| Missing messages | Verify chat is visible in viewport |
| High CPU usage | Increase check interval (default 30s) |
| False positives | Refine keyword list |

## Integration with Other Skills

### Email Management Skill
- WhatsApp requests for invoices → Use email skill to send
- Payment requests → Create approval, process via email

### HITL Approval Skill
- All replies require approval workflow
- Urgent messages flagged for immediate review

### Briefing Generator Skill
- WhatsApp stats included in daily/weekly briefings
- Message volume trends reported

## Verification

```bash
# Test WhatsApp watcher (dry run)
uv run python watchers/whatsapp_watcher.py --vault "AI_Employee_Vault" --dry-run

# Test with visible browser
uv run python watchers/whatsapp_watcher.py --vault "AI_Employee_Vault" --headed
```
