# 📘 AI Employee - User Guide

> **How it works, what it does, and what you need to do.**

---

## Overview

The AI Employee is a system that **watches** your communications (Gmail, WhatsApp, Files) and **automatically processes** them. When it needs your permission, it asks you. When it can act alone, it does.

---

## What Runs Automatically

Once you start the watchers, these run continuously in the background:

| Component | What It Does | How Often |
|-----------|--------------|-----------|
| **File Watcher** | Watches drop folder for new files | Instant (event-driven) |
| **Gmail Watcher** | Checks inbox for new emails | Every 2 minutes |
| **WhatsApp Watcher** | Checks WhatsApp for new messages | Every 30 seconds |
| **Orchestrator** | Processes detected items | Every 30 seconds |

---

## Gmail - How It Works

### What It Does Automatically:

1. **Monitors your inbox** for unread emails
2. **Creates action files** in `AI_Employee_Vault/Needs_Action/`
3. **Detects priority** (urgent keywords flag as high priority)
4. **Checks contacts.md** to see if sender is known

### What Happens Next:

| Situation | What AI Does |
|-----------|--------------|
| Email from known contact | Auto-replies (follows Company_Handbook rules) |
| Email from new contact | Drafts reply, asks for your approval |
| Email contains payment/finance terms | Flags for your review |
| Simple informational email | Marks as read, logs it, moves to Done |

### What You Need To Do:

- **Add contacts** to `AI_Employee_Vault/contacts.md` for auto-approval
- **Check Pending_Approval folder** for drafts needing your review
- **Move approval files** to `/Approved` or `/Rejected`

---

## WhatsApp - How It Works

### What It Does Automatically:

1. **Opens WhatsApp Web** in background browser
2. **Reads unread messages** from all chats
3. **Detects keywords**: urgent, asap, invoice, payment, help, emergency
4. **Creates action files** in `AI_Employee_Vault/Needs_Action/`

### What Happens Next:

| Situation | What AI Does |
|-----------|--------------|
| Message with action keyword from known contact | Drafts reply, asks for approval |
| Message with action keyword from unknown contact | Flags for your review |
| Message without keywords | Logs it, no action needed |

### What You Need To Do:

- **Scan QR code** on first run (once per session, lasts ~14 days)
- **Add WhatsApp contacts** to `contacts.md`
- **Review approval requests** in Pending_Approval folder

---

## LinkedIn - How It Works

### What It Does Automatically:

1. **Reads Business_Goals.md** for your objectives
2. **Reads completed tasks** from Done folder
3. **Reads revenue data** from Logs
4. **Generates post drafts** based on your activity

### What Happens Next:

- **Creates draft posts** in `AI_Employee_Vault/Drafts/LinkedIn/`
- **Moves to Pending_Approval** if you use `--auto-approve` flag

### What You Need To Do:

**Generate posts:**
```bash
uv run python utils/linkedin_post_generator.py --vault "AI_Employee_Vault" --count 3
```

**Review and approve:**
1. Open draft files in Pending_Approval folder
2. Read the content
3. Move to `/Approved` to publish
4. Move to `/Rejected` to discard

**Or schedule automatic generation** (see Scheduling section)

---

## How Approvals Work

### When AI Needs Permission:

- Replying to new contacts (email or WhatsApp)
- Posting to LinkedIn
- Payments over $50
- Any action that can't be undone

### What Happens:

1. **AI creates a file** in `AI_Employee_Vault/Pending_Approval/`
2. **File contains**: what action, why, details, and how to approve
3. **AI waits** for your decision

### What You Do:

**To Approve:**
1. Open the file in Pending_Approval folder
2. Review the details
3. Move file to `AI_Employee_Vault/Approved/` folder
4. AI executes the action automatically

**To Reject:**
1. Move file to `AI_Employee_Vault/Rejected/` folder
2. AI logs the rejection and suggests alternatives

---

## Daily Workflow

### Morning (2 minutes):

1. **Open Dashboard.md** in Obsidian
2. **Check "Quick Stats"** section - see pending items count
3. **Check Pending_Approval folder** - approve or reject items
4. **Check Recent Activity** - see what was completed overnight

### Throughout The Day:

- **Emails arrive** → AI detects, creates action files
- **WhatsApp messages arrive** → AI detects if keywords found
- **Files dropped** → AI processes automatically
- **AI requests approval** → files appear in Pending_Approval
- **You approve/reject** → AI executes approved items

### Evening (optional):

- Check Dashboard.md for day's summary
- Review any new pending items

---

## Weekly Workflow

### Sunday Night:

**CEO Briefing is generated automatically** (if scheduled):
- Opens `AI_Employee_Vault/Briefings/` folder
- Reads the weekly briefing file
- Reviews: revenue, completed tasks, bottlenecks, subscription alerts

### Monday Morning:

1. **Read the CEO Briefing**
2. **Update Business_Goals.md** if targets changed
3. **Add new contacts** to contacts.md
4. **Plan week** based on AI's priorities

---

## What Each Folder Does

| Folder | Purpose | You Need To |
|--------|---------|-------------|
| **Inbox/Drop/** | Drop files here for processing | Put files you want AI to process here |
| **Needs_Action/** | AI puts items here to process | Nothing - AI manages this |
| **Pending_Approval/** | AI asks permission here | Review, then move to Approved or Rejected |
| **Approved/** | You approve actions here | Move files here to approve (AI executes) |
| **Rejected/** | You reject actions here | Move files here to reject |
| **Done/** | Completed items | Review if needed |
| **Drafts/** | Email/LinkedIn drafts | Review and approve if needed |
| **Briefings/** | Daily/weekly reports | Read these for updates |
| **Logs/** | Audit trail | Review for troubleshooting |

---

## Contacts Database

### Why It Matters:

- **Known contacts** = auto-approved replies
- **Unknown contacts** = require your approval

### How To Add Contacts:

Open `AI_Employee_Vault/contacts.md` and add entries:

```markdown
## WhatsApp Contacts
| John Smith | +15551234567 | Client - Project A |

## Email Contacts
| john@company.com | John Smith | Monthly client |
```

---

## Company Handbook Rules

Located in `AI_Employee_Vault/Company_Handbook.md`

This file tells AI **what it can and cannot do**:

- **Communication rules** (polite, business hours only)
- **Auto-approve thresholds** (<$50 payments ok, >$50 need approval)
- **Operating hours** (8 AM - 8 PM for outbound)
- **Priority levels** (critical, high, medium, low)
- **Escalation rules** (when to alert you immediately)

**You can edit this file** to customize behavior.

---

## Business Goals

Located in `AI_Employee_Vault/Business_Goals.md`

This file tells AI **what you're working toward**:

- Revenue targets
- Key metrics to track
- Active projects
- Subscription list
- Social media goals

**Update this file** when targets change or new projects start.

---

## Dashboard

Located in `AI_Employee_Vault/Dashboard.md`

This is your **status screen** showing:

- Quick stats (pending, completed, awaiting approval)
- Inbox status (files, emails, WhatsApp)
- Financial summary (revenue, expenses)
- Active projects
- Recent activity
- Subscription tracking

**Open this file** to see current status at a glance.

---

## Daily Briefings

### What They Are:

Automated reports generated by AI summarizing:
- What was completed
- What needs your attention
- Revenue updates
- Upcoming deadlines

### When They're Generated:

- **Daily**: 7 AM weekdays (if scheduled)
- **Weekly CEO Briefing**: Sunday 10 PM (if scheduled)

### Where To Find Them:

`AI_Employee_Vault/Briefings/` folder

### How To Generate Manually:

```bash
# Daily briefing
uv run python orchestrator.py --vault "AI_Employee_Vault" --generate-briefing daily

# Weekly CEO briefing
uv run python orchestrator.py --vault "AI_Employee_Vault" --generate-briefing weekly
```

---

## Subscription Audits

### What It Does:

Scans your transactions to find:
- **Unused subscriptions** (no activity in 30 days)
- **Cost increases** (>20% increase detected)
- **Potential savings** (cancel unused services)

### How To Run:

```bash
uv run python utils/audit_logic.py --vault "AI_Employee_Vault"
```

### Where To Find Results:

Report saved to `AI_Employee_Vault/Briefings/` folder

---

## Scheduling

### What Gets Scheduled:

| Task | When | What It Does |
|------|------|--------------|
| Daily Briefing | Mon-Fri 7 AM | Generates morning priorities |
| Weekly CEO Briefing | Sunday 10 PM | Full business audit |
| Monthly Subscription Audit | 1st of month | Reviews subscriptions |

### How To Setup:

```bash
uv run python utils/setup_scheduler.py --setup
```

### How To View:

```bash
uv run python utils/setup_scheduler.py --list
```

Or open Windows Task Scheduler (`taskschd.msc`)

### How To Remove:

```bash
uv run python utils/setup_scheduler.py --remove
```

---

## Common Tasks

### Add a new contact:

1. Open `AI_Employee_Vault/contacts.md`
2. Add entry under appropriate section
3. Save file

### Approve an action:

1. Open file in `AI_Employee_Vault/Pending_Approval/`
2. Review details
3. Move file to `AI_Employee_Vault/Approved/`

### Reject an action:

1. Open file in `AI_Employee_Vault/Pending_Approval/`
2. Move file to `AI_Employee_Vault/Rejected/`

### Check status:

1. Open `AI_Employee_Vault/Dashboard.md`
2. Review Quick Stats and Recent Activity

### Generate LinkedIn posts:

```bash
uv run python utils/linkedin_post_generator.py --vault "AI_Employee_Vault" --count 3
```

### Run subscription audit:

```bash
uv run python utils/audit_logic.py --vault "AI_Employee_Vault"
```

### View audit logs:

Check `AI_Employee_Vault/Logs/` folder for daily JSON files

---

## Starting and Stopping

### Start All Watchers:

**Terminal 1:**
```bash
uv run python watchers/filesystem_watcher.py --vault "AI_Employee_Vault"
```

**Terminal 2:**
```bash
uv run python watchers/gmail_watcher.py --vault "AI_Employee_Vault" --interval 120
```

**Terminal 3:**
```bash
uv run python watchers/whatsapp_watcher.py --vault "AI_Employee_Vault" --interval 30
```

**Terminal 4:**
```bash
uv run python orchestrator.py --vault "AI_Employee_Vault" --interval 30
```

### Stop All Watchers:

Press `Ctrl+C` in each terminal

---

## What You Need To Do vs What AI Does

| Task | You Do It | AI Does It |
|------|-----------|------------|
| Monitor Gmail | ❌ | ✅ |
| Monitor WhatsApp | ❌ | ✅ |
| Monitor drop folder | ❌ | ✅ |
| Create action files | ❌ | ✅ |
| Process files | ❌ | ✅ |
| Update Dashboard | ❌ | ✅ |
| Generate briefings | ❌ | ✅ |
| Add contacts | ✅ | ❌ |
| Update business goals | ✅ | ❌ |
| Approve sensitive actions | ✅ | ❌ |
| Review and reject actions | ✅ | ❌ |
| Edit Company Handbook rules | ✅ | ❌ |
| Review audit logs | Optional | Logs automatically |

---

## Troubleshooting

| Problem | What To Do |
|---------|------------|
| Not detecting emails | Check Gmail credentials, restart watcher |
| WhatsApp needs QR scan | Run with `--headed` flag, scan code |
| No LinkedIn posts generated | Add completed tasks or revenue data to vault |
| Approval not executing | Check orchestrator is running |
| Dashboard not updating | Check orchestrator logs, restart if needed |
| Scheduled tasks not running | Open Task Scheduler, verify tasks are enabled |

---

## Files You Should Know

| File | What It Is | Why It Matters |
|------|------------|----------------|
| `Dashboard.md` | Status screen | Shows current state |
| `Company_Handbook.md` | Rules for AI | Controls AI behavior |
| `Business_Goals.md` | Your targets | AI uses this for priorities |
| `contacts.md` | Known contacts | Determines auto-approval |
| Briefings in `/Briefings/` | Reports | Shows what happened |
| Logs in `/Logs/` | Audit trail | Complete record of actions |

---

*That's the complete guide to using your AI Employee. Everything it does, how to control it, and what you need to manage.*
