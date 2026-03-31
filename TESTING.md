# Testing the Bronze Tier AI Employee

## Quick Test (3 Steps)

### 1. Install Dependencies
```bash
uv sync
```

### 2. Run the Orchestrator (Dry Run First)
```bash
uv run python orchestrator.py --vault "AI_Employee_Vault" --dry-run
```

### 3. Run in Full Mode
```bash
uv run python orchestrator.py --vault "AI_Employee_Vault"
```

---

## Complete Workflow Test

### Terminal 1: Start the File Watcher

```bash
uv run python watchers/filesystem_watcher.py --vault "AI_Employee_Vault"
```

**Expected Output:**
```
📁 FileSystemWatcher started
📂 Drop folder: AI_Employee_Vault\Inbox\Drop
💡 Drop files here to trigger AI processing
Press Ctrl+C to stop
```

### Terminal 2: Start the Orchestrator

```bash
uv run python orchestrator.py --vault "AI_Employee_Vault"
```

**Expected Output:**
```
🎯 AI Employee Orchestrator (Bronze Tier)
📁 Vault: AI_Employee_Vault
⏱️  Check interval: 30s
💡 Drop files in: AI_Employee_Vault\Needs_Action

Press Ctrl+C to stop

2026-03-30 12:00:00 - Orchestrator - INFO - Found 1 pending file(s)
2026-03-30 12:00:00 - Orchestrator - INFO - Triggering Qwen Code for: TEST_TASK.md
```

### Terminal 3: Drop a Test File

In a new terminal or file explorer:

```bash
# Create a test file
echo "Test content" > "AI_Employee_Vault\Inbox\Drop\test.txt"
```

Or simply copy any file to `AI_Employee_Vault\Inbox\Drop\`

**Expected Output in Terminal 1:**
```
[FileSystemWatcher] Created action file: FILE_test.txt.md
```

**Expected Output in Terminal 2:**
```
2026-03-30 12:01:00 - Orchestrator - INFO - Found 1 pending file(s)
2026-03-30 12:01:00 - Orchestrator - INFO - Triggering Qwen Code for: FILE_test.txt.md
```

---

## Pre-Created Test File

A test file already exists for you:

**Location:** `AI_Employee_Vault/Needs_Action/TEST_TASK.md`

**What it does:** When you run the orchestrator, it will automatically detect this file and process it.

**To test:**
1. Run `uv run python orchestrator.py --vault "AI_Employee_Vault"`
2. Watch it detect and process `TEST_TASK.md`
3. Check output for Qwen Code instructions

---

## Verify It Worked

After running the orchestrator, check these folders:

| Folder | What to Look For |
|--------|------------------|
| `Plans/` | New `PLAN_*.md` file created |
| `Logs/` | New `YYYY-MM-DD.json` log file |
| `Dashboard.md` | Updated with recent activity |
| `Done/` | Task file moved here when complete |

---

## Common Test Scenarios

### Test 1: File Drop Detection
```bash
# Drop a file
echo "Process this!" > "AI_Employee_Vault\Inbox\Drop\document.txt"

# Watch Terminal 1 for detection
# Watch Terminal 2 for processing
```

### Test 2: Manual Task Creation
```bash
# Create a task directly in Needs_Action
cat > "AI_Employee_Vault\Needs_Action\MANUAL_TASK.md" << EOF
---
type: manual_task
priority: high
---

## Task: Review Business Goals

Please analyze the Business_Goals.md and suggest improvements.
EOF

# Watch Terminal 2 for processing
```

### Test 3: Approval Workflow
```bash
# Create an approval request file
cat > "AI_Employee_Vault\Pending_Approval\TEST_APPROVAL.md" << EOF
---
type: approval_request
action: test
status: pending
---

Move this file to /Approved to test the workflow.
EOF

# Move to Approved
mv "AI_Employee_Vault\Pending_Approval\TEST_APPROVAL.md" "AI_Employee_Vault\Approved/"

# Watch Terminal 2 for processing
```

---

## Troubleshooting Tests

### Problem: Watcher doesn't detect files

```bash
# Check if drop folder exists
dir "AI_Employee_Vault\Inbox\Drop"

# Create if missing
mkdir "AI_Employee_Vault\Inbox\Drop"

# Reinstall dependencies
uv sync --reinstall
```

### Problem: Orchestrator doesn't process

```bash
# Check Needs_Action folder
dir "AI_Employee_Vault\Needs_Action\*.md"

# Run with verbose logging
uv run python orchestrator.py --vault "AI_Employee_Vault" --dry-run
```

### Problem: Import errors

```bash
# Activate virtual environment and check
.venv\Scripts\activate  # Windows
python -c "import watchdog; print('OK')"
```

---

## Clean Up After Testing

```bash
# Remove test files from Done folder
del "AI_Employee_Vault\Done\*.md"

# Remove test logs
del "AI_Employee_Vault\Logs\*.json"

# Reset Dashboard (optional - restore from backup)
```

---

*AI Employee v0.1 (Bronze Tier) | Testing Guide*
