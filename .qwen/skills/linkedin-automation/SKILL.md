---
name: linkedin-automation
description: |
  Automate LinkedIn operations: create posts, engage with content, monitor notifications,
  and generate business leads. Uses Playwright MCP for browser automation.
  Use when tasks require LinkedIn posting, networking, or social media management.
---

# LinkedIn Automation

Automate LinkedIn operations using Playwright MCP browser automation.

## Prerequisites

1. **Playwright MCP Server**: Already installed as `browsing-with-playwright` skill
2. **LinkedIn Account**: Valid credentials for authentication
3. **Browser Session**: Saved in `credentials/linkedin_session/`

## Quick Start

### Start Playwright MCP Server

```bash
# Using helper script
bash .qwen/skills/browsing-with-playwright/scripts/start-server.sh

# Verify server is running
python .qwen/skills/browsing-with-playwright/scripts/verify.py
```

### LinkedIn Session Management

First-time setup requires manual login:

```bash
# Start browser and navigate to LinkedIn
python .qwen/skills/browsing-with-playwright/scripts/mcp-client.py call \
  -u http://localhost:8808 \
  -t browser_navigate \
  -p '{"url": "https://www.linkedin.com/login"}'

# After login, session will be saved automatically
```

**Important:** Session is persistent. Only need to login once unless session expires.

## LinkedIn Operations

### 1. Create and Post Content

Create business posts to generate leads and engagement.

#### Post Text Update

```bash
# Navigate to LinkedIn homepage
python .qwen/skills/browsing-with-playwright/scripts/mcp-client.py call \
  -u http://localhost:8808 \
  -t browser_navigate \
  -p '{"url": "https://www.linkedin.com"}'

# Wait for page to load
python .qwen/skills/browsing-with-playwright/scripts/mcp-client.py call \
  -u http://localhost:8808 \
  -t browser_wait_for \
  -p '{"time": 3}'

# Take snapshot to find post creation element
python .qwen/skills/browsing-with-playwright/scripts/mcp-client.py call \
  -u http://localhost:8808 \
  -t browser_snapshot \
  -p '{}'
```

Use the snapshot output to find the "Start a post" element, then:

```bash
# Click on post creation
python .qwen/skills/browsing-with-playwright/scripts/mcp-client.py call \
  -u http://localhost:8808 \
  -t browser_click \
  -p '{"element": "Start a post", "ref": "eXX"}'

# Type post content
python .qwen/skills/browsing-with-playwright/scripts/mcp-client.py call \
  -u http://localhost:8808 \
  -t browser_type \
  -p '{"element": "Post text area", "ref": "eYY", "text": "Your post content here...", "submit": false}'

# Submit post
python .qwen/skills/browsing-with-playwright/scripts/mcp-client.py call \
  -u http://localhost:8808 \
  -t browser_press_key \
  -p '{"key": "Enter"}'
```

#### Automated Post Generation

Generate business posts from vault content:

1. Read `Business_Goals.md` for current objectives
2. Read recent activity from `Dashboard.md`
3. Create engaging post based on:
   - Recent achievements
   - Industry insights
   - Business updates
   - Thought leadership

**Post Templates:**

```markdown
# Achievement Post
🎉 Excited to share that we've [achievement]! 
This milestone represents [impact].
Thank you to [team/clients] for making this possible.
#[Industry] #[Business] #Growth

# Insight Post
💡 Key insight from [experience/project]:
[Insight description]
This approach helped us [result].
What's your experience with [topic]?
#[Industry] #Learning #Innovation

# Business Update
📊 Business Update: [Metric]
• [Key point 1]
• [Key point 2]
• [Key point 3]
Looking forward to [next goal]!
#[Business] #Update
```

### 2. Monitor Notifications

Check LinkedIn notifications for engagement opportunities.

```bash
# Navigate to notifications
python .qwen/skills/browsing-with-playwright/scripts/mcp-client.py call \
  -u http://localhost:8808 \
  -t browser_navigate \
  -p '{"url": "https://www.linkedin.com/notifications"}'

# Take snapshot to see notifications
python .qwen/skills/browsing-with-playwright/scripts/mcp-client.py call \
  -u http://localhost:8808 \
  -t browser_snapshot \
  -p '{}'
```

**Process notifications:**
1. Read each notification
2. If requires response → Create action file in Needs_Action
3. If informational only → Log and continue
4. Create engagement opportunities for comments/messages

### 3. Engage with Content

Like, comment on, or share relevant posts from network.

```bash
# Find and interact with posts
# 1. Navigate to feed
# 2. Snapshot to find posts
# 3. Like/comment on relevant content
```

**Engagement Rules:**
- Only engage with posts related to business topics
- Comments should be thoughtful and relevant
- Like max 20 posts per session (avoid spam detection)
- Comment max 5 posts per session

### 4. Generate Business Leads

Search for and connect with potential clients/partners.

```bash
# Search for people/companies
python .qwen/skills/browsing-with-playwright/scripts/mcp-client.py call \
  -u http://localhost:8808 \
  -t browser_navigate \
  -p '{"url": "https://www.linkedin.com/search/results/people/?keywords=CEO%20tech%20startup"}'

# Extract search results
python .qwen/skills/browsing-with-playwright/scripts/mcp-client.py call \
  -u http://localhost:8808 \
  -t browser_snapshot \
  -p '{}'
```

## Human-in-the-Loop Approval

**Always requires approval:**
- Sending connection requests to new people
- Posting content for the first time
- Commenting on posts (review content)
- Sending InMail messages

**Auto-approved:**
- Liking posts (within limits)
- Reading notifications
- Extracting public information

### Approval Request Template

```markdown
# AI_Employee_Vault/Pending_Approval/LINKEDIN_POST_draft_20260406.md
---
type: approval_request
action: linkedin_post
content_type: post
scheduled_time: 2026-04-06T09:00:00Z
status: pending
---

## LinkedIn Post Draft

📊 Business Update: Q1 Progress

• Completed 3 major projects
• Expanded client base by 25%
• Launched new service offering

Looking forward to continued growth!

#Business #Growth #Q1

## Preview
[Screenshot or text preview]

## To Approve
Move this file to /Approved folder.

## To Reject
Move this file to /Rejected folder.
```

## Safety Rules

| Action | Limit | Notes |
|--------|-------|-------|
| Posts per day | 2 max | Space out by 4+ hours |
| Likes per session | 20 max | Avoid spam detection |
| Comments per session | 5 max | Quality over quantity |
| Connection requests | 10/day | Personalize each request |
| Profile views | 30/day | Track in vault |

## Content Guidelines

**Do:**
- Share business updates and achievements
- Post industry insights and lessons learned
- Celebrate team/client successes
- Share educational content related to expertise

**Don't:**
- Post controversial topics
- Share client information without permission
- Automate personal messages
- Engage in political discussions

## Workflow: Auto-Post from Vault

1. **Generate Post**: Read `Business_Goals.md` and recent achievements
2. **Create Draft**: Write post content, save to `Drafts/LinkedIn/`
3. **Request Approval**: Move to `Pending_Approval/`
4. **Wait for Approval**: Monitor `/Approved/` folder
5. **Post**: Use Playwright to publish approved content
6. **Log**: Record post in audit log
7. **Update Dashboard**: Reflect new post in activity

## Error Handling

| Error | Recovery |
|-------|----------|
| Session expired | Re-authenticate manually, save session |
| Page not loading | Retry navigation, check internet |
| Element not found | Refresh snapshot, try again |
| Rate limited | Wait 1 hour, reduce automation speed |
| Account restriction | Stop all automation, alert human |

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Can't find elements | Run `browser_snapshot` again to get fresh refs |
| Post not submitting | Check for LinkedIn session validity |
| Browser not opening | Verify Playwright server is running |
| Session lost | Re-login and save new session |

## Verification

```bash
# Verify Playwright server
python .qwen/skills/browsing-with-playwright/scripts/verify.py

# Test LinkedIn navigation
python .qwen/skills/browsing-with-playwright/scripts/mcp-client.py call \
  -u http://localhost:8808 \
  -t browser_navigate \
  -p '{"url": "https://www.linkedin.com"}'
```
