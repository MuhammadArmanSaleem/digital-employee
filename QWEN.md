# Project Context: Personal AI Employee (Bronze Tier)

## Project Overview

This is a **Bronze Tier hackathon project** for building a "Digital FTE" (Full-Time Equivalent) — an autonomous AI agent that manages personal and business affairs 24/7. The project uses a local-first, agent-driven architecture with human-in-the-loop oversight.

**Tagline:** *Your life and business on autopilot. Local-first, agent-driven, human-in-the-loop.*

### Core Architecture

| Layer | Component | Purpose |
|-------|-----------|---------|
| **The Brain** | **Qwen Code** | Reasoning engine for decision-making |
| **The Memory/GUI** | Obsidian (Markdown vault) | Dashboard and long-term memory |
| **The Senses** | Python Watcher scripts | Monitor Gmail, WhatsApp, filesystems |
| **The Hands** | MCP Servers | External actions (email, browser, payments) |

### Key Concepts

- **Watcher Pattern**: Lightweight Python scripts run continuously, monitoring inputs and creating `.md` files in `/Needs_Action` folder
- **Ralph Wiggum Loop**: A pattern that keeps the AI iterating until multi-step tasks are complete
- **Human-in-the-Loop (HITL)**: Sensitive actions require approval via file movement (`/Pending_Approval` → `/Approved`)
- **Agent Skills**: All AI functionality should be implemented as reusable agent skills

### Qwen Code Integration

This project uses **Qwen Code** instead of Claude Code as the primary reasoning engine. All prompts and workflows are designed for Qwen Code's capabilities.

## Directory Structure

```
bronze tier/
├── Personal AI Employee Hackathon 0_ Building Autonomous FTEs in 2026.md  # Full hackathon blueprint
├── skills-lock.json              # Installed agent skills registry
├── QWEN.md                       # This context file
├── orchestrator.py               # Main orchestrator triggering Qwen Code
├── watchers/
│   ├── base_watcher.py           # Abstract base class for all watchers
│   ├── filesystem_watcher.py     # File system drop folder watcher
│   └── requirements.txt          # Python dependencies
├── AI_Employee_Vault/            # Obsidian vault
│   ├── Dashboard.md              # Real-time summary
│   ├── Company_Handbook.md       # Rules of engagement
│   ├── Business_Goals.md         # Q1 2026 objectives
│   ├── Inbox/
│   │   └── Drop/                 # Drop folder for file watcher
│   ├── Needs_Action/             # Items requiring processing
│   ├── Plans/                    # Task plans
│   ├── Pending_Approval/         # Awaiting human approval
│   ├── Approved/                 # Approved actions ready for execution
│   ├── Rejected/                 # Rejected actions
│   ├── Done/                     # Completed tasks
│   ├── Logs/                     # Audit logs
│   └── Briefings/                # Monday Morning CEO Briefings
└── .qwen/
    └── skills/
        └── browsing-with-playwright/   # Playwright automation skill
```

## Bronze Tier Deliverables (Scope)

Estimated time: 8-12 hours

- [x] Obsidian vault with `Dashboard.md` and `Company_Handbook.md`
- [x] One working Watcher script (File System monitoring)
- [x] Qwen Code successfully reading from and writing to the vault
- [x] Basic folder structure: `/Inbox`, `/Needs_Action`, `/Done`
- [x] Orchestrator to trigger Qwen Code on new files

## Required Software

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| **Qwen Code** | Active subscription | Primary reasoning engine |
| Obsidian | v1.10.6+ (free) | Knowledge base & dashboard |
| Python | 3.13 or higher | Sentinel scripts & orchestration |
| Node.js | v24+ LTS | MCP servers & automation |
| Github Desktop | Latest stable | Version control for vault |

## Quick Start

### 1. Install Python Dependencies (using uv)

```bash
uv sync
```

### 2. Start the File System Watcher

```bash
uv run python watchers/filesystem_watcher.py --vault "AI_Employee_Vault"
```

This monitors `AI_Employee_Vault/Inbox/Drop/` for new files.

### 3. Start the Orchestrator

```bash
uv run python orchestrator.py --vault "AI_Employee_Vault"
```

The orchestrator monitors `Needs_Action/` and triggers Qwen Code.

### 4. Test the Workflow

1. Drop a file in `AI_Employee_Vault/Inbox/Drop/`
2. File watcher creates action file in `Needs_Action/`
3. Orchestrator detects the new file and triggers Qwen Code
4. Qwen Code processes the task and updates the vault

## Obsidian Vault Structure

```
AI_Employee_Vault/
├── Dashboard.md              # Real-time summary (bank balance, pending messages, projects)
├── Company_Handbook.md       # Rules of engagement
├── Business_Goals.md         # Q1 2026 objectives and metrics
├── Inbox/
│   └── Drop/                 # Drop files here to trigger processing
├── Needs_Action/             # Items requiring processing
├── Plans/                    # Task plans created by AI
├── Pending_Approval/         # Awaiting human approval
├── Approved/                 # Approved actions ready for execution
├── Rejected/                 # Rejected actions
├── Done/                     # Completed tasks
├── Logs/                     # Audit logs (YYYY-MM-DD.json)
└── Briefings/                # Monday Morning CEO Briefings
```

## Key Patterns

### 1. Watcher Pattern (Base Template)

```python
# All watchers inherit from this pattern
class BaseWatcher(ABC):
    def check_for_updates() -> list:      # Return new items to process
    def create_action_file(item) -> Path: # Create .md file in Needs_Action
    def run():                            # Main loop with check_interval
```

### 2. Human-in-the-Loop Approval

For sensitive actions, AI writes an approval request file instead of acting directly:

```markdown
---
type: approval_request
action: payment
amount: 500.00
status: pending
---

## To Approve
Move this file to /Approved folder.

## To Reject
Move this file to /Rejected folder.
```

### 3. Ralph Wiggum Loop (Persistence)

A pattern that keeps the AI working until the task file is moved to `/Done`.

## Development Conventions

- **Local-first**: All data stored locally in Obsidian Markdown vault
- **File-based communication**: Agents communicate by writing/moving `.md` files
- **Single-writer rule**: Prevent race conditions (e.g., only Local writes `Dashboard.md`)
- **Claim-by-move rule**: First agent to move item from `/Needs_Action` to `/Done` owns it
- **Security**: Secrets never sync (`.env`, tokens, banking credentials stay local)

## Testing Practices

- Test Watcher scripts individually before integration
- Verify Qwen Code can read/write vault files
- Test HITL workflow with mock approval files
- Validate Ralph Wiggum loop termination conditions

## Commands Reference

### File System Watcher

```bash
# Start watcher with default vault
uv run python watchers/filesystem_watcher.py

# Custom vault path
uv run python watchers/filesystem_watcher.py --vault /path/to/vault

# Custom drop folder
uv run python watchers/filesystem_watcher.py --drop-folder /path/to/drop
```

### Orchestrator

```bash
# Start orchestrator with default settings
uv run python orchestrator.py

# Custom vault and interval
uv run python orchestrator.py --vault /path/to/vault --interval 60

# Dry run mode (log without executing)
uv run python orchestrator.py --dry-run
```

## Resources

- **Hackathon Blueprint**: `Personal AI Employee Hackathon 0_ Building Autonomous FTEs in 2026.md`
- **Agent Skills Docs**: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview
- **Ralph Wiggum Reference**: https://github.com/anthropics/claude-code/tree/main/.claude/plugins/ralph-wiggum
- **MCP Servers**: Custom Model Context Protocol servers for external actions
- **Watchdog Library**: https://pypi.org/project/watchdog/

## Wednesday Research Meetings

- **When**: Every Wednesday at 10:00 PM PKT
- **Zoom**: https://us06web.zoom.us/j/87188707642?pwd=a9XloCsinvn1JzICbPc2YGUvWTbOTr.1
- **YouTube**: https://www.youtube.com/@panaversity

## Troubleshooting

### Watcher not detecting files

1. Ensure the drop folder exists: `AI_Employee_Vault/Inbox/Drop/`
2. Check file permissions
3. Verify dependencies are installed: `uv sync`

### Orchestrator not triggering

1. Check that `Needs_Action/` folder has `.md` files
2. Verify vault path is correct
3. Check orchestrator logs for errors

### Qwen Code not processing

1. Ensure prompt file is created in vault
2. Verify Qwen Code has access to vault files
3. Check Company_Handbook rules for auto-approve thresholds

---

*AI Employee v0.1 (Bronze Tier) | Powered by Qwen Code | Local-First | Human-in-the-Loop*
