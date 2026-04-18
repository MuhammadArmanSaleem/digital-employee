# 🥈 AI Employee - Silver Tier

> **Tagline:** Your life and business on autopilot. Local-first, agent-driven, human-in-the-loop.

This is a **Silver Tier implementation** of the Personal AI Employee hackathon. It uses **Qwen Code** as the reasoning engine and **Obsidian** as the dashboard/memory.

---

## Submission and judges

- **[SUBMISSION.md](SUBMISSION.md)** — tier declaration (Silver), demo video placeholder, Google Form link, security disclosure, and note on Qwen vs Claude Code.
- **[BRANCHES.md](BRANCHES.md)** — which Git branch to checkout for **Bronze** vs **Silver** vs full **`main`** (and tags `tier-bronze` / `tier-silver`).
- **Email MCP (stdio):** `uv run python mcp_servers/email_mcp.py` — wire your assistant using [docs/mcp-claude-code.sample.json](docs/mcp-claude-code.sample.json) (set `cwd` to the absolute path of this `bronze tier` folder).
- **Gmail:** `uv sync --extra gmail` for Google API libraries. First OAuth: `uv run python watchers/gmail_watcher.py --auth` (shared token with `utils/gmail_client.py`).
- **Human-in-the-loop:** Markdown files in `AI_Employee_Vault/Approved/` with `action: send_email` (fields `to`, `subject`, body in `## Email Body` or frontmatter) or `action: linkedin_post` trigger the orchestrator (see `orchestrator.py`). Failures land in `Failed_Approvals/`.

### Architecture (Silver)

```text
Watchers (filesystem, Gmail, WhatsApp) → Needs_Action
       → orchestrator (Qwen Code + Plans) → Pending_Approval / Approved
       → execute: Gmail via utils/gmail_client | LinkedIn via utils/linkedin_publish
       → audit JSON in Logs/YYYY-MM-DD.json
```

---

## 📚 Documentation

| Document | Purpose |
|----------|---------|
| **[README.md](README.md)** | Quick start and setup guide |
| **[SUBMISSION.md](SUBMISSION.md)** | Hackathon submission checklist and links |
| **[SILVER_TIER.md](SILVER_TIER.md)** | 🆕 Complete Silver Tier guide |
| **[MIGRATION_GUIDE.md](MIGRATION_GUIDE.md)** | 🆕 Bronze → Silver migration |
| **[TESTING.md](TESTING.md)** | How to test the workflow |
| **[TROUBLESHOOTING.md](TROUBLESHOOTING.md)** | "When X happens, do Y" fixes |
| **[QWEN.md](QWEN.md)** | Detailed architecture context |

**Start here:** [SILVER_TIER.md](SILVER_TIER.md) for complete Silver Tier documentation.

---

## Quick Start

### Prerequisites

**Software:**
- ✅ Python 3.13+
- ✅ Qwen Code CLI
- ✅ Obsidian
- ✅ uv package manager
- ✅ Playwright (for WhatsApp & LinkedIn)

**Credentials (Optional - Can Run in Dry Mode):**
- Gmail API credentials (from Google Cloud Console)
- WhatsApp account (for message monitoring)
- LinkedIn account (for posting automation)

### 1. Install Dependencies

```bash
# Navigate to project directory
cd "bronze tier"

# Install all dependencies
uv sync

# Install Playwright browsers (for WhatsApp & LinkedIn)
uv run playwright install
```

### 2. Start Watchers

**Terminal 1 - File System Watcher:**
```bash
uv run python watchers/filesystem_watcher.py --vault "AI_Employee_Vault"
```

**Terminal 2 - Gmail Watcher (Silver Tier):**
```bash
uv run python watchers/gmail_watcher.py --vault "AI_Employee_Vault" --interval 120
```

**Terminal 3 - WhatsApp Watcher (Silver Tier):**
```bash
# First run (visible browser for QR scan)
uv run python watchers/whatsapp_watcher.py --vault "AI_Employee_Vault" --headed

# Subsequent runs (headless)
uv run python watchers/whatsapp_watcher.py --vault "AI_Employee_Vault" --interval 30
```

**Terminal 4 - Orchestrator:**
```bash
uv run python orchestrator.py --vault "AI_Employee_Vault" --interval 30
```

---

## Full Workflow Test

### Step 1: Setup (First Time Only)

```bash
# Navigate to project directory
cd "C:\Users\Arman Saleem\Desktop\Codes\hack-o\bronze tier"

# Install dependencies
uv sync
```

### Step 2: Start the File Watcher (Terminal 1)

```bash
uv run python watchers/filesystem_watcher.py --vault "AI_Employee_Vault"
```

**What it does:** Monitors `AI_Employee_Vault/Inbox/Drop/` for new files.

### Step 3: Start the Orchestrator (Terminal 2)

```bash
uv run python orchestrator.py --vault "AI_Employee_Vault"
```

**What it does:** Monitors `AI_Employee_Vault/Needs_Action/` and triggers Qwen Code.

### Step 4: Test the Workflow

1. **Drop a file** in `AI_Employee_Vault/Inbox/Drop/`
2. The file watcher detects it and creates an action file in `Needs_Action/`
3. The orchestrator detects the new file and triggers Qwen Code
4. Qwen Code processes the task and updates the vault

**Test file included:** `AI_Employee_Vault/Needs_Action/TEST_TASK.md` is ready to test!

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    AI EMPLOYEE (Bronze Tier)                │
└─────────────────────────────────────────────────────────────┘

┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│  File Watcher   │────▶│   Orchestrator  │────▶│    Qwen Code    │
│  (watchdog)     │     │   (Python)      │     │   (Reasoning)   │
└─────────────────┘     └─────────────────┘     └─────────────────┘
                                │                       │
                                ▼                       ▼
                        ┌─────────────────────────────────────┐
                        │       Obsidian Vault                │
                        │  - Dashboard.md                     │
                        │  - Company_Handbook.md              │
                        │  - Business_Goals.md                │
                        │  - /Needs_Action/                   │
                        │  - /Done/                           │
                        └─────────────────────────────────────┘
```

## Silver Tier Deliverables

- [x] All Bronze tier requirements
- [x] Two or more Watcher scripts (Gmail + WhatsApp + FileSystem)
- [x] LinkedIn auto-posting via Playwright
- [x] Email MCP server for sending/drafting emails
- [x] Human-in-the-loop approval workflow (complete system)
- [x] Agent Skills for all AI functionality (6 skills)
- [x] Briefing generator for daily/weekly reports
- [x] Scheduling support (Windows Task Scheduler / cron)

## Project Structure

```
bronze tier/
├── README.md                     # This file
├── SILVER_TIER.md                # 🆕 Complete Silver Tier guide
├── MIGRATION_GUIDE.md            # 🆕 Bronze → Silver migration
├── TESTING.md                    # Testing instructions
├── QWEN.md                       # Detailed context for AI
├── pyproject.toml                # Project dependencies (uv)
├── uv.lock                       # Locked dependency versions
├── .python-version               # Python version (3.13+)
├── .venv/                        # Virtual environment (created by uv)
├── orchestrator.py               # Main orchestrator
├── watchers/
│   ├── base_watcher.py           # Base class for all watchers
│   ├── filesystem_watcher.py     # File system drop folder watcher
│   ├── gmail_watcher.py          # 🆕 Gmail inbox watcher
│   └── whatsapp_watcher.py       # 🆕 WhatsApp Web monitor
├── mcp_servers/
│   └── email_mcp.py              # 🆕 Email MCP server
├── credentials/                  # 🆕 API credentials (gitignored)
│   ├── gmail_credentials.json
│   ├── gmail_token.json
│   └── whatsapp_session/
└── AI_Employee_Vault/            # Obsidian vault
    ├── Dashboard.md              # Real-time summary
    ├── Company_Handbook.md       # Rules of engagement
    ├── Business_Goals.md         # Q1 2026 objectives
    ├── contacts.md               # 🆕 Known contacts
    ├── Inbox/Drop/               # Drop files here
    ├── Needs_Action/             # Items requiring processing
    ├── Plans/                    # Task plans
    ├── Pending_Approval/         # Awaiting approval
    ├── Approved/                 # Approved actions
    ├── Rejected/                 # Rejected actions
    ├── Drafts/                   # 🆕 Email drafts
    ├── Briefings/                # 🆕 Generated briefings
    ├── Done/                     # Completed tasks
    └── Logs/                     # Audit logs
```

## Usage Examples

### Drop a File for Processing

1. Save any file to `AI_Employee_Vault/Inbox/Drop/`
2. The watcher automatically creates an action file
3. The orchestrator processes it

### Manual Task Creation

Create a `.md` file directly in `Needs_Action/`:

```markdown
---
type: manual_task
priority: high
created: 2026-03-30T10:00:00Z
---

## Task: Review Q1 Budget

Please analyze the budget and suggest optimizations.
```

### Approval Workflow

1. AI creates file in `Pending_Approval/`
2. Human reviews and moves to `Approved/` or `Rejected/`
3. Orchestrator processes approved files

## Configuration

### File System Watcher

```bash
# Custom vault path
uv run python watchers/filesystem_watcher.py --vault /path/to/vault

# Custom drop folder
uv run python watchers/filesystem_watcher.py --drop-folder /path/to/drop
```

### Orchestrator

```bash
# Custom check interval (seconds)
uv run python orchestrator.py --interval 60

# Dry run mode (log without executing)
uv run python orchestrator.py --dry-run

# Combine options
uv run python orchestrator.py --vault "AI_Employee_Vault" --interval 60 --dry-run
```

## Troubleshooting

### Virtual Environment Issues

**Problem:** `uv` command not found
```bash
# Install uv first
curl -LsSf https://astral.sh/uv/install.sh | sh  # macOS/Linux
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"  # Windows
```

**Problem:** Dependencies not installed
```bash
# Force reinstall
uv sync --reinstall
```

### Watcher not detecting files

1. Ensure drop folder exists: `AI_Employee_Vault/Inbox/Drop/`
2. Check file permissions
3. Verify dependencies are installed: `uv sync`

### Orchestrator not triggering

1. Check that `Needs_Action/` folder has `.md` files
2. Verify vault path is correct
3. Check orchestrator logs for errors

### Activate Virtual Environment Manually

```bash
# Windows Command Prompt
.venv\Scripts\activate

# Windows PowerShell
.venv\Scripts\Activate.ps1

# macOS/Linux
source .venv/bin/activate

# Verify activation (should show .venv in prompt)
# Then run without 'uv run':
python orchestrator.py --vault "AI_Employee_Vault"
```

## Next Steps (Gold Tier)

To upgrade to Gold Tier:

1. Full cross-domain integration (Personal + Business)
2. Odoo accounting system integration
3. Facebook/Instagram integration
4. Twitter (X) integration
5. Multiple MCP servers for different action types
6. Comprehensive audit logging
7. Ralph Wiggum loop for autonomous multi-step completion

## Resources

- **Hackathon Blueprint**: `Personal AI Employee Hackathon 0_ Building Autonomous FTEs in 2026.md`
- **QWEN.md**: Detailed context and architecture documentation
- **Research Meetings**: Every Wednesday at 10:00 PM PKT

## License

This project is part of the Personal AI Employee Hackathon.

---

*AI Employee v0.2 (Silver Tier) | Powered by Qwen Code | Local-First | Human-in-the-Loop*

---

## Quick Reference

| Task | Command |
|------|---------|
| Install dependencies | `uv sync` |
| Install Playwright | `uv run playwright install` |
| Run file watcher | `uv run python watchers/filesystem_watcher.py --vault "AI_Employee_Vault"` |
| Run Gmail watcher | `uv run python watchers/gmail_watcher.py --vault "AI_Employee_Vault" --interval 120` |
| Run WhatsApp watcher | `uv run python watchers/whatsapp_watcher.py --vault "AI_Employee_Vault" --interval 30` |
| Run orchestrator | `uv run python orchestrator.py --vault "AI_Employee_Vault"` |
| Dry run test | `uv run python orchestrator.py --dry-run` |
| Activate venv (Win) | `.venv\Scripts\activate` |
| Activate venv (Mac/Linux) | `source .venv/bin/activate` |

**Having issues?** → See [TROUBLESHOOTING.md](TROUBLESHOOTING.md) for solutions.

---

*AI Employee v0.2 (Silver Tier) | Powered by Qwen Code | Local-First | Human-in-the-Loop*
