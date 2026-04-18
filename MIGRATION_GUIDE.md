# 🔄 Bronze to Silver Tier Migration Guide

This guide helps you upgrade from Bronze Tier to Silver Tier safely.

---

## What's New in Silver Tier

### 🆕 New Components

| Component | Description | Files |
|-----------|-------------|-------|
| **Gmail Watcher** | Monitor Gmail for new emails | `watchers/gmail_watcher.py` |
| **WhatsApp Watcher** | Monitor WhatsApp Web | `watchers/whatsapp_watcher.py` |
| **Email MCP Server** | Send/draft emails via API | `mcp_servers/email_mcp.py` |
| **6 Agent Skills** | Reusable AI functionality | `.qwen/skills/*/` |

### 📁 New Folders

Create these in your vault:

```bash
# Navigate to project
cd "bronze tier"

# Create new folders in vault
mkdir -p AI_Employee_Vault/Drafts
mkdir -p AI_Employee_Vault/Briefings
mkdir -p credentials
mkdir -p mcp_servers
```

### 📝 New Files in Vault

Create `contacts.md` for known contacts:

```markdown
# AI_Employee_Vault/contacts.md

## WhatsApp Contacts

| Name | Phone/Identifier | Notes |
|------|------------------|-------|
| John Doe | +1234567890 | Client |

## Email Contacts

| Name | Email | Notes |
|------|-------|-------|
| Client Corp | billing@clientcorp.com | Monthly retainer |
```

---

## Step-by-Step Migration

### Step 1: Backup Current State

```bash
# Commit current state
git add .
git commit -m "Backup before Silver Tier migration"

# Create migration branch
git checkout -b migrate-to-silver
```

### Step 2: Update Dependencies

```bash
# Update pyproject.toml (add Playwright)
uv add playwright

# Install all dependencies
uv sync

# Install Playwright browsers
uv run playwright install
```

### Step 3: Add New Files

Copy these files to your project:

**Watchers:**
- `watchers/gmail_watcher.py` ✨ NEW
- `watchers/whatsapp_watcher.py` ✨ NEW

**MCP Servers:**
- `mcp_servers/email_mcp.py` ✨ NEW

**Skills:**
- `.qwen/skills/email-management/SKILL.md` ✨ NEW
- `.qwen/skills/linkedin-automation/SKILL.md` ✨ NEW
- `.qwen/skills/human-in-the-loop-approval/SKILL.md` ✨ NEW
- `.qwen/skills/briefing-generator/SKILL.md` ✨ NEW
- `.qwen/skills/whatsapp-monitoring/SKILL.md` ✨ NEW
- `.qwen/skills/skills-lock.json` ✨ NEW

**Documentation:**
- `SILVER_TIER.md` ✨ NEW
- `MIGRATION_GUIDE.md` ✨ NEW (this file)

### Step 4: Setup Credentials

```bash
# Create credentials folder
mkdir credentials

# Add to .gitignore (if not already)
echo "credentials/" >> .gitignore
echo ".env" >> .gitignore
echo "*.token" >> .gitignore
```

**Gmail API Setup:**
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Enable Gmail API
3. Create OAuth 2.0 credentials
4. Download as `credentials/gmail_credentials.json`

### Step 5: Test New Components

**Test Gmail Watcher:**
```bash
uv run python watchers/gmail_watcher.py --vault "AI_Employee_Vault" --dry-run
```

**Test WhatsApp Watcher:**
```bash
# First run (visible for QR scan)
uv run python watchers/whatsapp_watcher.py --vault "AI_Employee_Vault" --headed
```

**Test Email MCP:**
```bash
uv run python mcp_servers/email_mcp.py --dry-run
```

### Step 6: Update Existing Files

**Update `Company_Handbook.md`:**
Add Silver Tier rules (see handbook updates below)

**Update `Dashboard.md`:**
Add new sections for:
- Email stats
- WhatsApp activity
- LinkedIn posts
- Briefings

### Step 7: Start All Components

**Terminal 1 - File Watcher:**
```bash
uv run python watchers/filesystem_watcher.py --vault "AI_Employee_Vault"
```

**Terminal 2 - Gmail Watcher:**
```bash
uv run python watchers/gmail_watcher.py --vault "AI_Employee_Vault" --interval 120
```

**Terminal 3 - WhatsApp Watcher:**
```bash
uv run python watchers/whatsapp_watcher.py --vault "AI_Employee_Vault" --interval 30
```

**Terminal 4 - Orchestrator:**
```bash
uv run python orchestrator.py --vault "AI_Employee_Vault" --interval 30
```

---

## Company Handbook Updates

Add these rules to `Company_Handbook.md`:

### New Communication Rules

```markdown
### Email Rules (Silver Tier)

10. **Auto-reply to known contacts** without approval
11. **Draft replies to new contacts** and request approval
12. **Never bulk send** (>10 emails) without explicit approval
13. **Flag emails with financial terms** for human review

### WhatsApp Rules (Silver Tier)

14. **Monitor for action keywords**: urgent, asap, invoice, payment, help
15. **Create action files** for messages containing keywords
16. **Never initiate conversations** via WhatsApp
17. **Only operate during business hours** (8 AM - 8 PM)

### Social Media Rules (Silver Tier)

18. **Generate posts** from Business_Goals.md and achievements
19. **All posts require approval** before publishing
20. **Limit activity**: 2 posts/day, 20 likes/session, 5 comments/session
21. **Never share client info** without permission
```

### Updated Auto-Approve Table

```markdown
| Action Type | Auto-Approve | Requires Approval |
|-------------|--------------|-------------------|
| Email replies | Known contacts | New contacts, bulk sends (>10) |
| Payments | < $50 recurring | All new payees, > $50 |
| Social media likes | < 20/day | - |
| Social media posts | - | Always (first time) |
| WhatsApp replies | Simple acknowledgments | Complex responses |
| File operations | Create, read, move | Delete, external move |
```

---

## Verification Checklist

After migration, verify:

- [ ] All dependencies installed (`uv sync`)
- [ ] Playwright browsers installed (`uv run playwright install`)
- [ ] New folders created (Drafts, Briefings, credentials)
- [ ] contacts.md created with at least one contact
- [ ] Gmail credentials added (if using Gmail watcher)
- [ ] All watchers can start (test with `--dry-run`)
- [ ] Email MCP server starts without errors
- [ ] Skills are in `.qwen/skills/` folder
- [ ] Company_Handbook.md updated with Silver rules
- [ ] Dashboard.md has new sections
- [ ] .gitignore includes credentials/

---

## Rollback Plan

If something goes wrong:

```bash
# Stop all watchers and orchestrator (Ctrl+C)

# Rollback to Bronze state
git checkout bronze

# Or restore from migration branch
git checkout migrate-to-silver
git revert --no-edit <migration-commit>
```

---

## Common Issues

### Issue: Playwright import error

```bash
# Solution: Install Playwright
uv add playwright
uv run playwright install
```

### Issue: Gmail credentials not found

```bash
# Solution: Download credentials from Google Cloud Console
# Save as: credentials/gmail_credentials.json
```

### Issue: WhatsApp requires QR every time

```bash
# Solution: Check session folder is writable
# Session saves to: credentials/whatsapp_session/
```

### Issue: Orchestrator doesn't detect new files

```bash
# Solution: Restart orchestrator
# Check Needs_Action/ folder has .md files
```

---

## Performance Tips

### Optimize Check Intervals

```bash
# File watcher (event-driven, no interval needed)
uv run python watchers/filesystem_watcher.py

# Gmail (API rate limited, 2 min interval)
uv run python watchers/gmail_watcher.py --interval 120

# WhatsApp (browser-based, 30 sec interval)
uv run python watchers/whatsapp_watcher.py --interval 30

# Orchestrator (fast response, 30 sec interval)
uv run python orchestrator.py --interval 30
```

### Reduce Resource Usage

- Run WhatsApp watcher headless (after first setup)
- Increase Gmail interval to 300s if API quota concern
- Use `--dry-run` for testing without API calls

---

## Next Steps After Migration

1. **Test all workflows** end-to-end
2. **Setup scheduled tasks** for briefings
3. **Add real contacts** to contacts.md
4. **Configure Gmail API** credentials
5. **Test approval workflow** with mock files
6. **Read all skills** in `.qwen/skills/*/SKILL.md`
7. **Plan Gold tier** features

---

*Migration complete! Welcome to Silver Tier 🥈*
