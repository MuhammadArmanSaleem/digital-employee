# AI Employee - Bronze Tier

> **Tagline:** Your life and business on autopilot. Local-first, agent-driven, human-in-the-loop.

This is a **Bronze Tier implementation** of the Personal AI Employee hackathon. It uses **Qwen Code** as the reasoning engine and **Obsidian** as the dashboard/memory.

---

## 📚 Documentation

| Document | Purpose |
|----------|---------|
| **[README.md](README.md)** | Quick start and setup guide |
| **[TESTING.md](TESTING.md)** | How to test the workflow |
| **[TROUBLESHOOTING.md](TROUBLESHOOTING.md)** | "When X happens, do Y" fixes |
| **[QWEN.md](QWEN.md)** | Detailed architecture context |

**Start here:** [TROUBLESHOOTING.md](TROUBLESHOOTING.md) for common issues and quick fixes.

---

## Quick Start

### Option 1: Using `uv run` (Recommended - No Activation Needed)

This is the easiest way - `uv run` automatically uses the virtual environment.

```bash
# 1. Install dependencies (creates .venv automatically)
uv sync

# 2. Start the File System Watcher
uv run python watchers/filesystem_watcher.py --vault "AI_Employee_Vault"

# 3. In another terminal, start the Orchestrator
uv run python orchestrator.py --vault "AI_Employee_Vault"
```

---

### Option 2: Activate Virtual Environment First

If you prefer to activate the virtual environment manually:

```bash
# 1. Install dependencies
uv sync

# 2. Activate the virtual environment

# Windows (Command Prompt)
.venv\Scripts\activate

# Windows (PowerShell)
.venv\Scripts\Activate.ps1

# macOS/Linux
source .venv/bin/activate

# 3. Now run commands directly (no need for 'uv run')
python watchers/filesystem_watcher.py --vault "AI_Employee_Vault"
python orchestrator.py --vault "AI_Employee_Vault"
```

**To deactivate:** Type `deactivate` in the terminal.

---

### Option 3: One-Time Test (Dry Run)

```bash
# Test the orchestrator without making changes
uv run python orchestrator.py --vault "AI_Employee_Vault" --dry-run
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

## Project Structure

```
bronze tier/
├── README.md                     # This file
├── TESTING.md                    # Testing instructions
├── QWEN.md                       # Detailed context for AI
├── pyproject.toml                # Project dependencies (uv)
├── uv.lock                       # Locked dependency versions
├── .python-version               # Python version (3.13+)
├── .venv/                        # Virtual environment (created by uv)
├── orchestrator.py               # Main orchestrator
├── watchers/
│   ├── base_watcher.py           # Base class for all watchers
│   └── filesystem_watcher.py     # File system drop folder watcher
└── AI_Employee_Vault/            # Obsidian vault
    ├── Dashboard.md              # Real-time summary
    ├── Company_Handbook.md       # Rules of engagement
    ├── Business_Goals.md         # Q1 2026 objectives
    ├── Inbox/Drop/               # Drop files here
    ├── Needs_Action/             # Items requiring processing
    ├── Plans/                    # Task plans
    ├── Pending_Approval/         # Awaiting approval
    ├── Approved/                 # Approved actions
    ├── Rejected/                 # Rejected actions
    ├── Done/                     # Completed tasks
    └── Logs/                     # Audit logs
```

## Bronze Tier Deliverables

- [x] Obsidian vault with Dashboard.md and Company_Handbook.md
- [x] One working Watcher script (File System monitoring)
- [x] Orchestrator triggering Qwen Code on new files
- [x] Basic folder structure: /Inbox, /Needs_Action, /Done
- [x] Human-in-the-loop approval workflow foundation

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

## Next Steps (Silver Tier)

To upgrade to Silver Tier:

1. Add Gmail Watcher for email monitoring
2. Add WhatsApp Watcher using Playwright
3. Implement MCP servers for external actions
4. Add scheduled tasks (cron/Task Scheduler)

## Resources

- **Hackathon Blueprint**: `Personal AI Employee Hackathon 0_ Building Autonomous FTEs in 2026.md`
- **QWEN.md**: Detailed context and architecture documentation
- **Research Meetings**: Every Wednesday at 10:00 PM PKT

## License

This project is part of the Personal AI Employee Hackathon.

---

*AI Employee v0.1 (Bronze Tier) | Powered by Qwen Code | Local-First | Human-in-the-Loop*

---

## Quick Reference

| Task | Command |
|------|---------|
| Install dependencies | `uv sync` |
| Run watcher | `uv run python watchers/filesystem_watcher.py --vault "AI_Employee_Vault"` |
| Run orchestrator | `uv run python orchestrator.py --vault "AI_Employee_Vault"` |
| Dry run test | `uv run python orchestrator.py --dry-run` |
| Activate venv (Win) | `.venv\Scripts\activate` |
| Activate venv (Mac/Linux) | `source .venv/bin/activate` |

**Having issues?** → See [TROUBLESHOOTING.md](TROUBLESHOOTING.md) for solutions.

---

*AI Employee v0.1 (Bronze Tier) | Powered by Qwen Code | Local-First | Human-in-the-Loop*
