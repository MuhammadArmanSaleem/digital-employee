# 🥈 Silver Tier - Complete Implementation Guide

> **Personal AI Employee - Silver Tier**
> Tagline: *Your life and business on autopilot. Local-first, agent-driven, human-in-the-loop.*

---

## 📋 Silver Tier Deliverables

All requirements from the hackathon blueprint:

| # | Requirement | Status | Implementation |
|---|-------------|--------|----------------|
| 1 | All Bronze requirements | ✅ Complete | File watcher, orchestrator, Qwen integration |
| 2 | Two or more Watcher scripts | ✅ Complete | Gmail + WhatsApp + FileSystem watchers |
| 3 | LinkedIn auto-posting | ✅ Complete | Playwright-based automation |
| 4 | Claude reasoning loop with Plan.md | ✅ Complete | Enhanced orchestrator |
| 5 | One working MCP server | ✅ Complete | Email MCP server |
| 6 | Human-in-the-loop approval | ✅ Complete | Full workflow system |
| 7 | Basic scheduling | ✅ Complete | Windows Task Scheduler integration |
| 8 | All AI functionality as Agent Skills | ✅ Complete | 6 skills implemented |

---

## 🏗️ Architecture Overview

### System Components

```
┌─────────────────────────────────────────────────────────────────┐
│                    PERSONAL AI EMPLOYEE (Silver Tier)           │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                      EXTERNAL SOURCES                           │
├─────────────────┬─────────────────┬─────────────────────────────┤
│     Gmail       │    WhatsApp     │     Files         │LinkedIn │
└────────┬────────┴────────┬────────┴─────────┬────────┴────┬─────┘
         │                 │                  │             │
         ▼                 ▼                  ▼             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    PERCEPTION LAYER (Watchers)                  │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐            │
│  │ Gmail Watcher│ │WhatsApp Watch│ │File Watcher  │            │
│  │  (Python)    │ │ (Playwright) │ │  (Watchdog)  │            │
│  └──────┬───────┘ └──────┬───────┘ └──────┬───────┘            │
└─────────┼────────────────┼────────────────┼────────────────────┘
          │                │                │
          ▼                ▼                ▼
┌─────────────────────────────────────────────────────────────────┐
│                    OBSIDIAN VAULT (Local)                       │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ /Needs_Action/  │ /Plans/  │ /Done/  │ /Logs/            │  │
│  ├──────────────────────────────────────────────────────────┤  │
│  │ Dashboard.md    │ Company_Handbook.md │ Business_Goals.md │  │
│  ├──────────────────────────────────────────────────────────┤  │
│  │ /Pending_Approval/  │  /Approved/  │  /Briefings/        │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────────────┬────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────┐
│                    REASONING LAYER                              │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │                      QWEN CODE                            │ │
│  │   Read → Think → Plan → Write → Request Approval          │ │
│  └───────────────────────────────────────────────────────────┘ │
└────────────────────────────────┬────────────────────────────────┘
                                 │
              ┌──────────────────┴───────────────────┐
              ▼                                      ▼
┌────────────────────────────┐    ┌────────────────────────────────┐
│    HUMAN-IN-THE-LOOP       │    │         ACTION LAYER           │
│  ┌──────────────────────┐  │    │  ┌─────────────────────────┐   │
│  │ Review Approval Files│──┼───▶│  │    MCP SERVERS          │   │
│  │ Move to /Approved    │  │    │  │  ┌──────┐ ┌──────────┐  │   │
│  └──────────────────────┘  │    │  │  │Email │ │ Browser  │  │   │
│                            │    │  │  │ MCP  │ │Playwright│  │   │
└────────────────────────────┘    │  │  └──┬───┘ └────┬─────┘  │   │
                                  │  └─────┼──────────┼────────┘   │
                                  └────────┼──────────┼────────────┘
                                           │          │
                                           ▼          ▼
                                  ┌────────────────────────────────┐
                                  │     EXTERNAL ACTIONS           │
                                  │  Send Email │ Post to LinkedIn │
                                  │  Reply WA   │ Generate Reports │
                                  └────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                    ORCHESTRATION LAYER                          │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │              Orchestrator.py (Master Process)             │ │
│  │   Scheduling │ Briefings │ Folder Watching │ MCP Calls    │ │
│  └───────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                    AGENT SKILLS (New in Silver)                 │
│  ┌────────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐        │
│  │  Email     │ │ LinkedIn │ │   HITL   │ │ Briefing │        │
│  │Management  │ │Automation│ │Approval  │ │Generator │        │
│  └────────────┘ └──────────┘ └──────────┘ └──────────┘        │
└─────────────────────────────────────────────────────────────────┘
```

---

## 📁 Project Structure

```
bronze tier/
├── README.md                          # Quick start guide
├── SILVER_TIER.md                     # This file
├── pyproject.toml                     # Project dependencies
├── orchestrator.py                    # Main orchestrator (enhanced)
├── watchers/
│   ├── base_watcher.py               # Base class for all watchers
│   ├── filesystem_watcher.py         # File system watcher (Bronze)
│   ├── gmail_watcher.py              # Gmail watcher (Silver) ✨ NEW
│   └── whatsapp_watcher.py           # WhatsApp watcher (Silver) ✨ NEW
├── mcp_servers/
│   └── email_mcp.py                  # Email MCP server (Silver) ✨ NEW
├── AI_Employee_Vault/                # Obsidian vault
│   ├── Dashboard.md                  # Real-time summary
│   ├── Company_Handbook.md           # Rules of engagement
│   ├── Business_Goals.md             # Q1 2026 objectives
│   ├── contacts.md                   # Known contacts ✨ NEW
│   ├── Inbox/Drop/                   # Drop files here
│   ├── Needs_Action/                 # Pending items
│   ├── Plans/                        # Task plans
│   ├── Pending_Approval/             # Awaiting human approval
│   ├── Approved/                     # Approved actions
│   ├── Rejected/                     # Rejected actions
│   ├── Drafts/                       # Email drafts ✨ NEW
│   ├── Briefings/                    # CEO briefings ✨ NEW
│   ├── Done/                         # Completed tasks
│   └── Logs/                         # Audit logs
├── credentials/                      # API credentials ✨ NEW
│   ├── gmail_credentials.json        # Gmail API credentials
│   ├── gmail_token.json              # OAuth token
│   └── whatsapp_session/             # WhatsApp browser session
└── .qwen/
    └── skills/
        ├── skills-lock.json          # Skills registry ✨ NEW
        ├── browsing-with-playwright/ # Browser automation (Bronze)
        ├── email-management/         # Email operations ✨ NEW
        ├── linkedin-automation/      # LinkedIn posting ✨ NEW
        ├── human-in-the-loop-approval/ # Approval workflow ✨ NEW
        ├── briefing-generator/       # Report generation ✨ NEW
        └── whatsapp-monitoring/      # WhatsApp handling ✨ NEW
```

---

## 🚀 Quick Start

### 1. Prerequisites

**Software:**
- ✅ Python 3.13+
- ✅ Qwen Code CLI
- ✅ Obsidian
- ✅ uv package manager

**Credentials (Placeholder - Add Later):**
- Gmail API credentials (from Google Cloud Console)
- LinkedIn account (for posting automation)
- WhatsApp (for message monitoring)

### 2. Install Dependencies

```bash
# Navigate to project
cd "bronze tier"

# Install Python dependencies
uv sync

# Install Playwright browsers (for WhatsApp & LinkedIn)
uv run playwright install
```

### 3. Setup Credentials

Create `credentials/` folder and add:

**Gmail API:**
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create new project or select existing
3. Enable Gmail API
4. Create OAuth 2.0 credentials (Desktop app)
5. Download as `credentials/gmail_credentials.json`

**WhatsApp:**
- No credentials needed initially
- First run will require QR code scan
- Session saved automatically

### 4. Start Watchers

**Terminal 1 - File System Watcher:**
```bash
uv run python watchers/filesystem_watcher.py --vault "AI_Employee_Vault"
```

**Terminal 2 - Gmail Watcher:**
```bash
uv run python watchers/gmail_watcher.py --vault "AI_Employee_Vault" --interval 120
```

**Terminal 3 - WhatsApp Watcher:**
```bash
# First run (with visible browser for QR scan)
uv run python watchers/whatsapp_watcher.py --vault "AI_Employee_Vault" --headed

# Subsequent runs (headless)
uv run python watchers/whatsapp_watcher.py --vault "AI_Employee_Vault"
```

**Terminal 4 - Orchestrator:**
```bash
uv run python orchestrator.py --vault "AI_Employee_Vault" --interval 30
```

### 5. Test the Workflow

**Test File Processing (Bronze):**
1. Drop a file in `AI_Employee_Vault/Inbox/Drop/`
2. FileSystemWatcher detects it
3. Orchestrator triggers Qwen Code
4. Task processed and moved to Done

**Test Gmail (requires credentials):**
1. Send yourself an email with subject "Test"
2. GmailWatcher creates action file in Needs_Action
3. Orchestrator processes it
4. Check Dashboard.md for update

**Test WhatsApp:**
1. Have someone send you a WhatsApp with "help" or "urgent"
2. WhatsAppWatcher detects keyword
3. Creates action file in Needs_Action
4. Orchestrator picks it up

---

## 🎯 Silver Tier Features

### 1. Multiple Watchers

#### Gmail Watcher
- Monitors inbox for unread emails
- Extracts sender, subject, body
- Determines priority (urgent keywords)
- Creates action files in Needs_Action
- Tracks known contacts

**Usage:**
```bash
uv run python watchers/gmail_watcher.py --vault "AI_Employee_Vault" --interval 120
```

#### WhatsApp Watcher
- Monitors WhatsApp Web via Playwright
- Detects unread messages
- Flags action keywords (urgent, invoice, payment, help)
- Creates action files with message content
- Saves browser session for persistence

**Usage:**
```bash
uv run python watchers/whatsapp_watcher.py --vault "AI_Employee_Vault" --interval 30
```

#### FileSystem Watcher (from Bronze)
- Monitors drop folder for files
- Processes text files, questions, documents
- Creates metadata action files

### 2. LinkedIn Auto-Posting

**Workflow:**
1. AI generates business post from vault data
2. Creates draft in `Drafts/LinkedIn/`
3. Moves to `Pending_Approval/` for human review
4. Human approves (moves to `/Approved/`)
5. Orchestrator uses Playwright to publish
6. Logs action and updates Dashboard

**Example Post Generation:**
```markdown
Based on Business_Goals.md and recent activity:

🎉 Milestone Alert! We've just completed 50 projects this quarter!

Key achievements:
• 95% client satisfaction
• Average delivery: 2 days early
• Team expanded by 30%

Thank you to our amazing clients and team!

#Milestone #Business #Growth
```

### 3. Email MCP Server

**Capabilities:**
- `send_email` - Send via Gmail API
- `draft_email` - Save draft without sending
- `search_emails` - Search inbox
- `mark_as_read` - Mark emails as read

**Usage:**
```bash
# Start MCP server
uv run python mcp_servers/email_mcp.py

# Use mcp-client (from Playwright skill)
python .qwen/skills/email-management/scripts/send-email.py \
  --to "client@example.com" \
  --subject "Invoice" \
  --body "Please find attached..."
```

### 4. Human-in-the-Loop Approval

**Complete Workflow:**

1. **AI Detects Sensitive Action**
   - New contact email reply
   - Payment > $50
   - LinkedIn post draft
   - Any irreversible action

2. **Creates Approval Request**
   ```
   AI_Employee_Vault/Pending_Approval/
   └── EMAIL_REPLY_client_20260406.md
   ```

3. **Human Reviews in Obsidian**
   - Opens file, reads details
   - Decides: Approve / Reject / Request Changes

4. **Moves File**
   - Approve → `/Approved/`
   - Reject → `/Rejected/`
   - Changes → Edit and leave in place

5. **Orchestrator Processes**
   - Detects file in `/Approved/`
   - Executes action
   - Logs result
   - Moves to `/Done/`

**Auto-Approve Thresholds:**

| Action | Auto | Approve? |
|--------|------|----------|
| Reply to known contact | ✅ | Yes |
| Reply to new contact | ❌ | Requires approval |
| Payment < $50 (known) | ✅ | Yes |
| Payment > $50 | ❌ | Requires approval |
| LinkedIn like (< 20/day) | ✅ | Yes |
| LinkedIn post | ❌ | Requires approval |
| File operations (vault) | ✅ | Yes |

### 5. Scheduling & Briefings

#### Daily Briefing (7 AM Weekdays)

Generates morning priority report:
- Today's urgent tasks
- Pending approvals
- Yesterday's summary
- Quick stats

#### Weekly CEO Briefing (Sunday 10 PM)

Comprehensive business audit:
- Revenue this week vs target
- Completed tasks
- Bottlenecks identified
- Subscription audit
- Proactive suggestions
- Upcoming deadlines

**Setup Windows Task Scheduler:**

```powershell
# Daily briefing
$action = New-ScheduledTaskAction -Execute "uv" -Argument "run python orchestrator.py --vault `"AI_Employee_Vault`" --generate-briefing daily"
$trigger = New-ScheduledTaskTrigger -Daily -At 7am -DaysOfWeek Monday,Tuesday,Wednesday,Thursday,Friday
Register-ScheduledTask -TaskName "AI_Employee_Daily_Briefing" -Action $action -Trigger $trigger

# Weekly CEO briefing
$action = New-ScheduledTaskAction -Execute "uv" -Argument "run python orchestrator.py --vault `"AI_Employee_Vault`" --generate-briefing weekly"
$trigger = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Sunday -At 10pm
Register-ScheduledTask -TaskName "AI_Employee_Weekly_CEO_Briefing" -Action $action -Trigger $trigger
```

### 6. Agent Skills

All AI functionality is implemented as reusable skills:

| Skill | Purpose | Dependencies |
|-------|---------|--------------|
| `browsing-with-playwright` | Browser automation | Playwright |
| `email-management` | Gmail operations | Gmail API creds |
| `linkedin-automation` | LinkedIn posting | Playwright |
| `human-in-the-loop-approval` | Approval workflow | None |
| `briefing-generator` | Report generation | None |
| `whatsapp-monitoring` | WhatsApp monitoring | Playwright |

**Skills are located in:** `.qwen/skills/*/SKILL.md`

---

## 📊 Example Workflows

### Workflow 1: Email Triage → Reply

1. **Client sends email**: "Can we schedule a meeting next week?"
2. **GmailWatcher detects** → Creates `EMAIL_subject_line.md` in Needs_Action
3. **Orchestrator triggers** → Qwen Code processes
4. **Qwen Code**:
   - Reads email content
   - Checks Company_Handbook (known contact? → auto-approve)
   - Drafts reply
   - Updates Dashboard
   - Moves to Done
5. **Dashboard updates**: "Replied to client meeting request"

### Workflow 2: WhatsApp Invoice Request → Email Invoice

1. **Client WhatsApp**: "Hey, can you send me the invoice?"
2. **WhatsAppWatcher detects** keyword "invoice" → Creates action file
3. **Orchestrator triggers** → Qwen Code processes
4. **Qwen Code**:
   - Identifies client and amount
   - Generates invoice details
   - Creates approval request: "Send invoice via email?"
5. **Human approves** → Moves to Approved
6. **Orchestrator executes** → Email MCP sends invoice
7. **Logs action** → Moves to Done
8. **Dashboard**: "Invoice sent to Client X ($1,500)"

### Workflow 3: LinkedIn Post Generation

1. **Sunday night**: Weekly briefing generator runs
2. **Analyzes** Business_Goals.md + recent achievements
3. **Generates post**: "Exciting Q1 update with metrics"
4. **Creates approval** → Pending_Approval/LINKEDIN_POST_Q1_update.md
5. **Human reviews** Monday morning → Approves
6. **Playwright publishes** post to LinkedIn
7. **Logs and updates** Dashboard

### Workflow 4: CEO Briefing

1. **Sunday 10 PM**: Scheduled task triggers briefing
2. **Collects data**:
   - Completed tasks from Done/
   - Revenue from Logs/
   - Active projects from Business_Goals.md
   - Pending items from Needs_Action/
3. **Analyzes**:
   - Week vs target performance
   - Bottlenecks (tasks taking too long)
   - Subscription costs
4. **Generates** `Briefings/2026-04-06_CEO_Briefing.md`
5. **Human reads** Monday morning → Knows exact priorities

---

## 🔐 Security & Safety

### Credential Management

**Never store in vault or git:**
```bash
# .gitignore
credentials/
.env
*.token
*session*/
```

**Use environment variables:**
```bash
# .env file
GMAIL_CLIENT_ID=your_client_id
GMAIL_CLIENT_SECRET=your_client_secret
DRY_RUN=false
```

### Dry Run Mode

Test without executing:

```bash
# All watchers support --dry-run
uv run python watchers/gmail_watcher.py --dry-run
uv run python watchers/whatsapp_watcher.py --dry-run

# MCP server supports DRY_RUN env var
DRY_RUN=true uv run python mcp_servers/email_mcp.py
```

### Audit Logging

Every action logged to:
```
AI_Employee_Vault/Logs/YYYY-MM-DD.json
```

**Log format:**
```json
{
  "timestamp": "2026-04-06T10:30:00",
  "action_type": "email_sent",
  "actor": "email_mcp_server",
  "target": "client@example.com",
  "parameters": {"subject": "Invoice"},
  "result": "success"
}
```

### Permission Boundaries

| Category | Auto | Always Approve |
|----------|------|----------------|
| Email replies | Known contacts | New contacts, bulk |
| Payments | < $50 recurring | New payees, > $50 |
| Social media | Likes (< 20/day) | Posts, comments, DMs |
| Files | Create, read, move | Delete, external move |

---

## 🧪 Testing

### Test Individual Components

```bash
# Test Gmail watcher (dry run)
uv run python watchers/gmail_watcher.py --vault "AI_Employee_Vault" --dry-run

# Test WhatsApp watcher (visible browser)
uv run python watchers/whatsapp_watcher.py --vault "AI_Employee_Vault" --headed

# Test Email MCP server
uv run python mcp_servers/email_mcp.py --dry-run

# Test orchestrator
uv run python orchestrator.py --vault "AI_Employee_Vault" --dry-run
```

### Test Full Workflow

1. **Drop test file**: Create `test_question.txt` in Inbox/Drop/
2. **Watch logs**: Should see FileSystemWatcher detect it
3. **Check Needs_Action**: Should see action file created
4. **Watch orchestrator**: Should trigger Qwen Code
5. **Check Dashboard**: Should show completed activity
6. **Check Done/**: Test file should be moved there

### Test Approval Workflow

1. **Create test approval**:
   ```markdown
   # AI_Employee_Vault/Pending_Approval/TEST_APPROVAL.md
   ---
   type: approval_request
   action: test
   status: pending
   ---
   Test approval request.
   Move to /Approved to test workflow.
   ```

2. **Move to Approved**: Manually move file
3. **Watch orchestrator**: Should detect and process
4. **Check Logs/**: Should see approval logged

---

## 🐛 Troubleshooting

### Watcher Issues

**Gmail watcher not detecting emails:**
```bash
# Check credentials exist
ls credentials/gmail_credentials.json
ls credentials/gmail_token.json

# Re-authenticate if token expired
uv run python watchers/gmail_watcher.py --auth

# Test in dry run mode
uv run python watchers/gmail_watcher.py --dry-run
```

**WhatsApp watcher needs QR scan:**
```bash
# Run with visible browser
uv run python watchers/whatsapp_watcher.py --vault "AI_Employee_Vault" --headed

# After scan, session saved - can use headless next time
```

**FileSystem watcher not detecting:**
```bash
# Check drop folder exists
ls AI_Employee_Vault/Inbox/Drop/

# Check watchdog installed
uv run pip list | grep watchdog
```

### Orchestrator Issues

**Not triggering Qwen Code:**
```bash
# Check Needs_Action has files
ls AI_Employee_Vault/Needs_Action/

# Check orchestrator logs
# Look for errors in console output

# Test dry run
uv run python orchestrator.py --vault "AI_Employee_Vault" --dry-run
```

**Approval workflow stuck:**
```bash
# Check Approved folder
ls AI_Employee_Vault/Approved/

# Verify orchestrator is running
# Check console for "Processing approved file"
```

### MCP Server Issues

**Email MCP not connecting:**
```bash
# Test server starts
uv run python mcp_servers/email_mcp.py --dry-run

# Check credentials
ls credentials/gmail_credentials.json
```

**Playwright errors:**
```bash
# Install browsers
uv run playwright install

# Verify server
python .qwen/skills/browsing-with-playwright/scripts/verify.py
```

### Common Errors

| Error | Solution |
|-------|----------|
| "Module not found" | Run `uv sync` |
| "Credentials not found" | Check `credentials/` folder |
| "Qwen not found" | Install Qwen Code CLI |
| "Permission denied" | Check file permissions |
| "Session expired" (WhatsApp) | Re-scan QR code |
| "Token expired" (Gmail) | Re-authenticate with `--auth` |

---

## 📈 Monitoring & Maintenance

### Daily Checks (2 minutes)

1. Open Obsidian vault
2. Check Dashboard.md
3. Review Recent Activity
4. Approve/reject pending items

### Weekly Review (15 minutes)

1. Read CEO Briefing
2. Review audit logs in Logs/
3. Check for patterns or issues
4. Update Business_Goals.md if needed

### Monthly Audit (1 hour)

1. Review all completed tasks
2. Check subscription costs
3. Rotate API credentials
4. Update Company_Handbook.md with new rules

---

## 🎓 Next Steps: Gold Tier

After completing Silver Tier, move to Gold:

1. **Full cross-domain integration** - Personal + Business
2. **Odoo accounting** - Self-hosted ERP integration
3. **Facebook/Instagram** - Social media posting & summaries
4. **Twitter (X)** - Tweet posting and analytics
5. **Multiple MCP servers** - Different action types
6. **Weekly audit with CEO briefing** - Enhanced reporting
7. **Error recovery** - Graceful degradation
8. **Comprehensive audit logging** - Extended logging
9. **Ralph Wiggum loop** - Autonomous multi-step completion

---

## 📚 Resources

### Documentation

- [Agent Skills Overview](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview)
- [Playwright Python](https://playwright.dev/python/docs/intro)
- [Gmail API Quickstart](https://developers.google.com/gmail/api/quickstart)
- [MCP Protocol](https://modelcontextprotocol.io/introduction)

### Hackathon Resources

- [Blueprint Document](./Personal%20AI%20Employee%20Hackathon%200_%20Building%20Autonomous%20FTEs%20in%202026.md)
- [Zoom Meetings](https://us06web.zoom.us/j/87188707642?pwd=a9XloCsinvn1JzICbPc2YGUvWTbOTr.1)
- [YouTube Channel](https://www.youtube.com/@panaversity)

### Skills Documentation

Each skill has detailed SKILL.md with:
- Prerequisites
- Quick start guide
- Usage examples
- Troubleshooting
- Safety rules

Located in: `.qwen/skills/{skill-name}/SKILL.md`

---

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Implement skill or watcher
4. Add documentation
5. Test thoroughly
6. Submit Pull Request

---

## 📄 License

This project is part of the Personal AI Employee Hackathon.

---

## 📞 Contact

**GitHub:** [@MuhammadArmanSaleem](https://github.com/MuhammadArmanSaleem)

---

*AI Employee v0.2 (Silver Tier) | Powered by Qwen Code | Local-First | Human-in-the-Loop*

**Built with ❤️ for the hackathon community**
