# 🔐 Credentials Setup Guide

This guide walks you through setting up API credentials for Silver Tier features.

---

## 📁 Credentials Structure

All credentials are stored in the `credentials/` folder and **NEVER committed to git**.

```
credentials/
├── gmail_credentials.json    # Gmail API OAuth credentials
├── gmail_token.json          # OAuth token (auto-generated)
└── whatsapp_session/         # WhatsApp Web browser session (auto-generated)
```

---

## 1️⃣ Gmail API Setup

### Step 1: Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click **"Select a project"** → **"New Project"**
3. Name it: `AI Employee` (or any name)
4. Click **"Create"**

### Step 2: Enable Gmail API

1. In your project, go to **"APIs & Services"** → **"Library"**
2. Search for **"Gmail API"**
3. Click on it and press **"Enable"**

### Step 3: Configure OAuth Consent Screen

1. Go to **"APIs & Services"** → **"OAuth consent screen"**
2. Select **"External"** user type (unless you have Workspace)
3. Fill in:
   - **App name**: AI Employee
   - **User support email**: Your email
   - **Developer contact email**: Your email
4. Click **"Save and Continue"**
5. **Scopes**: Add `.../auth/gmail.readonly` and `.../auth/gmail.send`
6. **Test users**: Add your Google email address
7. Click **"Save and Continue"**

### Step 4: Create OAuth Credentials

1. Go to **"APIs & Services"** → **"Credentials"**
2. Click **"+ CREATE CREDENTIALS"** → **"OAuth client ID"**
3. Application type: **"Desktop app"**
4. Name: `AI Employee Desktop`
5. Click **"Create"**
6. **Download the JSON file**
7. Save it as: `credentials/gmail_credentials.json`

### Step 5: First-Time Authentication

Run this command to complete OAuth:

```bash
uv run python watchers/gmail_watcher.py --auth
```

This will:
1. Open browser to Google login
2. Ask for permission
3. Save token to `credentials/gmail_token.json`

**Note:** Token expires periodically and auto-refreshes. If refresh fails, re-run the auth command.

---

## 2️⃣ WhatsApp Session Setup

No API credentials needed! WhatsApp uses browser automation.

### First-Time Setup

1. Run watcher with visible browser:
   ```bash
   uv run python watchers/whatsapp_watcher.py --vault "AI_Employee_Vault" --headed
   ```

2. Browser will open to WhatsApp Web with QR code

3. Open WhatsApp on your phone:
   - **Android**: Settings → Linked devices → Link a device
   - **iPhone**: Settings → Linked Devices → Link a Device

4. Scan the QR code

5. Session will be saved to `credentials/whatsapp_session/`

### Subsequent Runs

Session persists, so you can run headless:

```bash
uv run python watchers/whatsapp_watcher.py --vault "AI_Employee_Vault"
```

**Note:** Session expires after ~14 days of inactivity. Re-scan QR if needed.

---

## 3️⃣ Environment Variables

Create `.env` file from template:

```bash
# Copy template
cp .env.example .env
```

Edit `.env` with your paths:

```env
GMAIL_CREDENTIALS_PATH=credentials/gmail_credentials.json
GMAIL_TOKEN_PATH=credentials/gmail_token.json
WHATSAPP_SESSION_PATH=credentials/whatsapp_session
PLAYWRIGHT_HEADLESS=true
DRY_RUN=false
VAULT_PATH=AI_Employee_Vault
```

---

## 4️⃣ Verify Setup

Test each component:

### Gmail

```bash
# Test connection (dry run)
uv run python watchers/gmail_watcher.py --vault "AI_Employee_Vault" --dry-run
```

Expected output:
```
📧 Gmail Watcher Started
⏱️  Check interval: 120s
💡 Monitoring for unread emails
⚠️  DRY RUN MODE
```

### WhatsApp

```bash
# Test connection (visible browser)
uv run python watchers/whatsapp_watcher.py --vault "AI_Employee_Vault" --headed
```

Expected: Browser opens to WhatsApp Web (shows QR if not logged in)

### Email MCP

```bash
# Test MCP server
uv run python mcp_servers/email_mcp.py --dry-run
```

Expected output:
```
📧 Email MCP Server Started
📁 Drafts folder: .../AI_Employee_Vault/Drafts
⚙️  Dry run: True
```

---

## 🔒 Security Best Practices

### ✅ Do:
- Store credentials in `credentials/` folder (gitignored)
- Use `.env` for environment variables (gitignored)
- Rotate OAuth credentials periodically
- Use test/sandbox accounts during development
- Review audit logs regularly

### ❌ Never:
- Commit `credentials/` folder to git
- Commit `.env` file to git
- Share credentials in plain text
- Store tokens in Obsidian vault
- Use production accounts during testing

---

## 🐛 Troubleshooting

### Gmail: "Credentials not found"

```bash
# Check file exists
ls credentials/gmail_credentials.json

# If missing, download from Google Cloud Console
```

### Gmail: "Token expired"

```bash
# Re-authenticate
uv run python watchers/gmail_watcher.py --auth
```

### WhatsApp: "Session expired"

```bash
# Re-scan QR code
uv run python watchers/whatsapp_watcher.py --vault "AI_Employee_Vault" --headed
```

### WhatsApp: "Browser not opening"

```bash
# Install Playwright browsers
uv run playwright install
```

---

## 📝 Checklist

- [ ] Google Cloud project created
- [ ] Gmail API enabled
- [ ] OAuth consent screen configured
- [ ] OAuth credentials downloaded
- [ ] `credentials/gmail_credentials.json` saved
- [ ] First-time OAuth completed (`gmail_token.json` created)
- [ ] WhatsApp session created (QR scanned)
- [ ] `.env` file created from `.env.example`
- [ ] All verification tests passed

---

*Once all credentials are setup, you're ready to run the full Silver Tier AI Employee!*
