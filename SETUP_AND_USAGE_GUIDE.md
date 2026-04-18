# 🚀 Silver Tier - Setup & Usage Guide

> **Your personal step-by-step guide to getting the AI Employee running.**
> No prior experience needed. Follow these steps in order.

---

## 📋 What You'll Build

A personal AI employee that:
- ✅ Monitors your **Gmail** inbox automatically
- ✅ Monitors your **WhatsApp** messages automatically
- ✅ Monitors a **drop folder** for files
- ✅ Creates **LinkedIn posts** from your business data
- ✅ Sends you **daily briefings** at 7 AM
- ✅ Generates a **weekly CEO report** every Sunday
- ✅ **Never acts without your approval** on sensitive actions

---

## ⏱️ Estimated Time

| Step | Activity | Time |
|------|----------|------|
| 1 | Install dependencies | 5 min |
| 2 | Test basic functionality | 5 min |
| 3 | Setup Gmail (optional) | 15 min |
| 4 | Setup WhatsApp (optional) | 5 min |
| 5 | Setup scheduled tasks | 5 min |
| **Total** | **Everything** | **~35 min** |

---

## Step 1: Install Dependencies

Open your terminal and navigate to the project folder:

```bash
cd "C:\Users\Arman Saleem\Desktop\Codes\hack-o\bronze tier"
```

### 1.1 Install Python packages

```bash
uv sync
```

**What this does:**
- Creates a virtual environment (`.venv/`)
- Installs all required Python packages

**Expected output:**
```
Using Python 3.13.x
Resolved X packages in Xms
Installed X packages in Xms
```

**✅ Success check:** You should see "Installed" message with no errors.

### 1.2 Install Playwright browsers

```bash
uv run playwright install
```

**What this does:**
- Downloads Chromium browser for automation (WhatsApp, LinkedIn)

**Expected output:**
```
Downloading Chromium X.X.X ...
Chromium X.X.X downloaded successfully
```

**✅ Success check:** No errors at the end.

---

## Step 2: Test Basic Functionality (No Credentials Needed)

This step proves everything works without any API setup.

### 2.1 Test File Drop (Bronze Tier)

**Terminal 1 - Start File Watcher:**
```bash
uv run python watchers/filesystem_watcher.py --vault "AI_Employee_Vault"
```

**Expected output:**
```
📁 FileSystemWatcher started
📂 Drop folder: ...\AI_Employee_Vault\Inbox\Drop
💡 Drop files here to trigger AI processing
Press Ctrl+C to stop
```

**Leave this terminal running.**

**Terminal 2 - Start Orchestrator:**
```bash
uv run python orchestrator.py --vault "AI_Employee_Vault"
```

**Expected output:**
```
🎯 AI Employee Orchestrator (Bronze Tier)
📁 Vault: ...\AI_Employee_Vault
⏱️  Check interval: 30s
💡 Drop files in: ...\AI_Employee_Vault\Needs_Action
Press Ctrl+C to stop
```

**Leave this terminal running.**

### 2.2 Create a Test File

1. Create a new text file anywhere on your desktop
2. Name it: `test_question.txt`
3. Write this inside:
   ```
   whats 2 plus 2
   ```
4. Save it

### 2.3 Drop the File

Copy or move `test_question.txt` to:
```
C:\Users\Arman Saleem\Desktop\Codes\hack-o\bronze tier\AI_Employee_Vault\Inbox\Drop\
```

### 2.4 Watch It Work

You should see in **Terminal 1** (File Watcher):
```
[FileSystemWatcher] Created action file: FILE_test_question.txt.md
```

You should see in **Terminal 2** (Orchestrator):
```
Found 1 pending file(s)
Triggering Qwen Code for: FILE_test_question.txt.md
```

**✅ Success check:** Both terminals show activity.

### 2.5 Check Results

After Qwen Code processes:

1. Open `AI_Employee_Vault/Dashboard.md` in Obsidian or any text editor
2. Look at "Recent Activity" section - you should see the completed task
3. Check `AI_Employee_Vault/Done/` folder - your test file should be there

**To stop:** Press `Ctrl+C` in both terminals.

---

## Step 3: Setup Gmail (Optional but Recommended)

This enables automatic email monitoring.

### 3.1 Create Google Cloud Project (10 min)

1. Go to: https://console.cloud.google.com/
2. Click **"Select a project"** at the top
3. Click **"New Project"**
4. Name it: `AI Employee`
5. Click **"Create"**
6. Wait for project to be created

### 3.2 Enable Gmail API (2 min)

1. In your new project, click the ☰ menu (top left)
2. Go to **"APIs & Services"** → **"Library"**
3. Search for: `Gmail API`
4. Click on **"Gmail API"**
5. Click **"Enable"**

### 3.3 Configure OAuth Consent Screen (3 min)

1. Go to **"APIs & Services"** → **"OAuth consent screen"**
2. Select **"External"** user type
3. Click **"Create"**
4. Fill in:
   - **App name**: `AI Employee`
   - **User support email**: Your email address
   - **Developer contact email**: Your email address
5. Click **"Save and Continue"** (skip scopes for now)
6. Click **"Save and Continue"** (skip test users for now)
7. Click **"Back to Dashboard"**

### 3.4 Create OAuth Credentials (2 min)

1. Go to **"APIs & Services"** → **"Credentials"**
2. Click **"+ CREATE CREDENTIALS"** → **"OAuth client ID"**
3. Application type: **"Desktop app"**
4. Name: `AI Employee Desktop`
5. Click **"Create"**
6. A popup appears - click **"Download JSON"**
7. **Save the file as**: `gmail_credentials.json`

### 3.5 Save Credentials

1. Create the credentials folder if it doesn't exist:
   ```
   C:\Users\Arman Saleem\Desktop\Codes\hack-o\bronze tier\credentials\
   ```
2. Move the downloaded `gmail_credentials.json` file into this folder

**Full path should be:**
```
C:\Users\Arman Saleem\Desktop\Codes\hack-o\bronze tier\credentials\gmail_credentials.json
```

### 3.6 First-Time Authentication

Run this command:

```bash
uv run python watchers/gmail_watcher.py --vault "AI_Employee_Vault" --auth
```

**What happens:**
1. Browser opens to Google login page
2. Login with your Google account
3. Click **"Allow"** to grant permissions
4. Browser shows "Authentication complete"
5. Token saved to `credentials/gmail_token.json`

**✅ Success check:** You see "Gmail authentication successful!" in terminal.

### 3.7 Test Gmail Watcher

```bash
uv run python watchers/gmail_watcher.py --vault "AI_Employee_Vault" --interval 120
```

**Expected output:**
```
📧 Gmail Watcher Started
⏱️  Check interval: 120s
💡 Monitoring for unread emails
```

**✅ Success check:** No errors, watcher is running.

**Test it:** Send yourself an email with subject "Test". After 2 minutes, check `AI_Employee_Vault/Needs_Action/` - you should see a new file created.

**To stop:** Press `Ctrl+C`.

---

## Step 4: Setup WhatsApp (Optional but Recommended)

This enables automatic WhatsApp message monitoring.

### 4.1 First-Time Setup (QR Scan)

Run this command (visible browser):

```bash
uv run python watchers/whatsapp_watcher.py --vault "AI_Employee_Vault" --headed
```

**What happens:**
1. Browser opens to web.whatsapp.com
2. QR code appears on screen

### 4.2 Scan QR Code

**On your phone:**
1. Open WhatsApp
2. **Android**: ⋮ (three dots) → Linked devices → Link a device
3. **iPhone**: Settings → Linked Devices → Link a Device
4. Point your phone camera at the QR code on screen
5. Wait for WhatsApp Web to load

### 4.3 Session Saved

Once logged in:
- Browser shows your WhatsApp chats
- Session is saved automatically to `credentials/whatsapp_session/`
- **You only need to scan QR once** (session lasts ~14 days)

### 4.4 Test WhatsApp Watcher

Keep the watcher running (from step 4.1).

**Test it:**
1. Ask a friend to send you a WhatsApp message with word: `help`
2. Or send yourself a message from another account

**Expected output in terminal:**
```
💬 Found 1 new message(s)
✅ Created: WHATSAPP_contact_name_20260406_103000.md
```

**Check:** `AI_Employee_Vault/Needs_Action/` - you should see a new file.

### 4.5 Run Headless (After First Setup)

Now that session is saved, you can run without visible browser:

```bash
uv run python watchers/whatsapp_watcher.py --vault "AI_Employee_Vault" --interval 30
```

**✅ Success check:** No browser window opens, watcher runs silently.

**To stop:** Press `Ctrl+C`.

---

## Step 5: Setup Scheduled Tasks (Windows)

This automates daily/weekly briefings so you don't have to run anything manually.

### 5.1 Create Scheduled Tasks

```bash
uv run python utils/setup_scheduler.py --setup
```

**What this creates:**

| Task | Schedule | What it does |
|------|----------|--------------|
| AI_Employee_Daily_Briefing | Mon-Fri at 7:00 AM | Generates morning priority report |
| AI_Employee_Weekly_CEO_Briefing | Sunday at 10:00 PM | Comprehensive weekly business audit |
| AI_Employee_Monthly_Subscription_Audit | 1st of month at 9:00 AM | Reviews subscriptions for optimization |

**Expected output:**
```
✅ Created: AI_Employee_Daily_Briefing
✅ Created: AI_Employee_Weekly_CEO_Briefing
✅ Created: AI_Employee_Monthly_Subscription_Audit
```

### 5.2 View Tasks

```bash
uv run python utils/setup_scheduler.py --list
```

**Expected output:**
```
📅 AI Employee Scheduled Tasks:

  TaskName: AI_Employee_Daily_Briefing
  TaskName: AI_Employee_Weekly_CEO_Briefing
  TaskName: AI_Employee_Monthly_Subscription_Audit
```

### 5.3 Verify in Task Scheduler

1. Press `Win + R`
2. Type: `taskschd.msc`
3. Press Enter
4. Look in the middle pane for tasks starting with `AI_Employee_`
5. Right-click → **Properties** to view/edit

### 5.4 Test a Task Manually

You don't need to wait for 7 AM to test:

```bash
# Trigger daily briefing now
uv run python orchestrator.py --vault "AI_Employee_Vault" --generate-briefing daily
```

**Check:** `AI_Employee_Vault/Briefings/` - you should see a new briefing file.

### 5.5 Remove Tasks (If Needed)

```bash
uv run python utils/setup_scheduler.py --remove
```

---

## Step 6: Generate LinkedIn Posts

### 6.1 Generate Post Drafts

```bash
uv run python utils/linkedin_post_generator.py --vault "AI_Employee_Vault" --count 3
```

**What this does:**
- Reads your Business_Goals.md
- Reads completed tasks from Done/ folder
- Reads revenue data from Logs/
- Generates 3 LinkedIn post drafts

**Expected output:**
```
📱 LinkedIn Post Generator
📁 Vault: ...\AI_Employee_Vault
📝 Generating 3 post(s)

✅ Generated 3 post(s):

--- Post 1: achievement ---
Confidence: high
Basis: 5 file_drop tasks completed

📊 Productivity Update

This week I completed 5 tasks...
```

**Check:** `AI_Employee_Vault/Drafts/LinkedIn/` - you should see 3 draft files.

### 6.2 Create Approval Requests

```bash
uv run python utils/linkedin_post_generator.py --vault "AI_Employee_Vault" --count 3 --auto-approve
```

This creates approval requests in `AI_Employee_Vault/Pending_Approval/`.

**To approve a post:**
1. Open the approval file in Obsidian
2. Review the content
3. Move file to `AI_Employee_Vault/Approved/` folder

**To reject a post:**
1. Move file to `AI_Employee_Vault/Rejected/` folder

---

## Step 7: Run Subscription Audit

### 7.1 Audit Subscriptions

```bash
uv run python utils/audit_logic.py --vault "AI_Employee_Vault"
```

**What this does:**
- Scans your transaction logs
- Identifies subscriptions (Netflix, Spotify, etc.)
- Flags unused subscriptions (>30 days inactive)
- Detects cost increases (>20%)
- Generates optimization report

**Expected output:**
```
💳 Subscription Auditor
📁 Vault: ...\AI_Employee_Vault

📊 Total Subscriptions: X
💰 Monthly Cost: $X.XX
🚨 Flagged: X
💡 Potential Monthly Savings: $X.XX

📄 Full report saved: SUBSCRIPTION_AUDIT_20260406.md
```

**Check:** `AI_Employee_Vault/Briefings/` - you should see the audit report.

---

## Step 8: Full System Test (All Watchers Running)

This tests everything together.

### 8.1 Open 4 Terminals

Navigate to project folder in each:
```bash
cd "C:\Users\Arman Saleem\Desktop\Codes\hack-o\bronze tier"
```

### 8.2 Terminal 1: File Watcher

```bash
uv run python watchers/filesystem_watcher.py --vault "AI_Employee_Vault"
```

### 8.3 Terminal 2: Gmail Watcher

```bash
uv run python watchers/gmail_watcher.py --vault "AI_Employee_Vault" --interval 120
```

### 8.4 Terminal 3: WhatsApp Watcher

```bash
uv run python watchers/whatsapp_watcher.py --vault "AI_Employee_Vault" --interval 30
```

### 8.5 Terminal 4: Orchestrator

```bash
uv run python orchestrator.py --vault "AI_Employee_Vault" --interval 30
```

### 8.6 Test All Sources

**Test File Drop:**
1. Create file `whats_10_plus_5.txt` in `AI_Employee_Vault/Inbox/Drop/`
2. Write `whats 10 plus 5` inside
3. Watch Terminal 1 & 4 for activity

**Test Gmail:**
1. Send yourself an email with subject `Urgent help needed`
2. Wait 2 minutes
3. Watch Terminal 2 & 4 for activity

**Test WhatsApp:**
1. Send yourself a WhatsApp message with word `invoice`
2. Wait 30 seconds
3. Watch Terminal 3 & 4 for activity

### 8.7 Check Results

1. Open `AI_Employee_Vault/Dashboard.md`
2. Check "Recent Activity" section
3. All three tests should be listed there
4. Check `AI_Employee_Vault/Done/` folder for completed files

---

## 📊 Monitoring Your AI Employee

### Daily Check (2 minutes)

1. Open `AI_Employee_Vault/Dashboard.md` in Obsidian
2. Check "Quick Stats" section
3. Review "Recent Activity"
4. Check `AI_Employee_Vault/Pending_Approval/` for items needing your attention

### Weekly Review (15 minutes)

1. Read the latest file in `AI_Employee_Vault/Briefings/`
2. Review `AI_Employee_Vault/Logs/` for the week
3. Update `AI_Employee_Vault/contacts.md` with new contacts
4. Update `AI_Employee_Vault/Business_Goals.md` with new targets

### Monthly Audit (1 hour)

1. Run subscription audit: `uv run python utils/audit_logic.py --vault "AI_Employee_Vault"`
2. Review flagged subscriptions
3. Cancel unused services
4. Rotate API credentials if needed

---

## 🐛 Common Issues & Quick Fixes

### Issue: "Module not found" error

**Fix:**
```bash
uv sync
```

### Issue: "Playwright not installed" error

**Fix:**
```bash
uv run playwright install
```

### Issue: Gmail watcher says "Credentials not found"

**Fix:**
1. Check file exists: `credentials/gmail_credentials.json`
2. If missing, follow Step 3 to download from Google Cloud Console

### Issue: Gmail watcher says "Token expired"

**Fix:**
```bash
uv run python watchers/gmail_watcher.py --vault "AI_Employee_Vault" --auth
```

### Issue: WhatsApp watcher needs QR scan again

**Fix:**
```bash
uv run python watchers/whatsapp_watcher.py --vault "AI_Employee_Vault" --headed
```
Then scan QR code again.

### Issue: No posts generated by LinkedIn generator

**Fix:**
1. Add completed tasks to `AI_Employee_Vault/Done/` folder
2. Add revenue data to transaction logs
3. Update `AI_Employee_Vault/Business_Goals.md` with active projects

### Issue: Scheduled tasks not running

**Fix:**
1. Open Task Scheduler (`taskschd.msc`)
2. Find `AI_Employee_*` tasks
3. Right-click → **Properties**
4. Check "Conditions" tab - uncheck "Start only on AC power" if on laptop
5. Check "Settings" tab - ensure "Allow task to be run on demand" is checked
6. Right-click → **Run** to test manually

---

## 🎯 Quick Commands Reference

| What You Want | Command |
|---------------|---------|
| Install dependencies | `uv sync` |
| Install Playwright | `uv run playwright install` |
| Start file watcher | `uv run python watchers/filesystem_watcher.py --vault "AI_Employee_Vault"` |
| Start Gmail watcher | `uv run python watchers/gmail_watcher.py --vault "AI_Employee_Vault" --interval 120` |
| Start WhatsApp watcher | `uv run python watchers/whatsapp_watcher.py --vault "AI_Employee_Vault" --interval 30` |
| Start orchestrator | `uv run python orchestrator.py --vault "AI_Employee_Vault" --interval 30` |
| Gmail OAuth setup | `uv run python watchers/gmail_watcher.py --vault "AI_Employee_Vault" --auth` |
| Generate LinkedIn posts | `uv run python utils/linkedin_post_generator.py --vault "AI_Employee_Vault" --count 3` |
| Audit subscriptions | `uv run python utils/audit_logic.py --vault "AI_Employee_Vault"` |
| Setup scheduled tasks | `uv run python utils/setup_scheduler.py --setup` |
| List scheduled tasks | `uv run python utils/setup_scheduler.py --list` |
| Remove scheduled tasks | `uv run python utils/setup_scheduler.py --remove` |
| Test everything (dry run) | Add `--dry-run` to any command |

---

## ✅ Success Checklist

- [ ] Dependencies installed (`uv sync`)
- [ ] Playwright browsers installed (`uv run playwright install`)
- [ ] File watcher tested (drop file test works)
- [ ] Orchestrator tested (processes files)
- [ ] Gmail credentials setup (optional)
- [ ] Gmail watcher tested (optional)
- [ ] WhatsApp QR scanned (optional)
- [ ] WhatsApp watcher tested (optional)
- [ ] Scheduled tasks created (optional)
- [ ] LinkedIn post generator tested
- [ ] Subscription audit tested
- [ ] Dashboard.md shows activity

---

## 📚 Next Steps After Testing

1. **Read the full documentation:**
   - `SILVER_TIER.md` - Complete implementation details
   - `MIGRATION_GUIDE.md` - If migrating from Bronze
   - `CREDENTIALS_SETUP.md` - Detailed credentials setup

2. **Customize for your needs:**
   - Edit `AI_Employee_Vault/Company_Handbook.md` with your rules
   - Edit `AI_Employee_Vault/Business_Goals.md` with your targets
   - Edit `AI_Employee_Vault/contacts.md` with your contacts

3. **Prepare for hackathon demo:**
   - Record a 5-10 minute demo video
   - Show file drop → detection → processing → completion
   - Show email detection → action file creation
   - Show WhatsApp detection → action file creation
   - Show LinkedIn post generation
   - Show daily/weekly briefing generation
   - Show approval workflow

---

## 🆘 Need Help?

- **Hackathon Meetings:** Wednesdays at 10:00 PM PKT
- **Zoom:** https://us06web.zoom.us/j/87188707642?pwd=a9XloCsinvn1JzICbPc2YGUvWTbOTr.1
- **YouTube:** https://www.youtube.com/@panaversity
- **Troubleshooting:** See `TROUBLESHOOTING.md`

---

*That's it! Follow these steps in order and you'll have a fully working Silver Tier AI Employee.* 🎉
