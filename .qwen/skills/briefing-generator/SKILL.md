---
name: briefing-generator
description: |
  Generate daily and weekly briefings: CEO Morning Briefing, Weekly Business Audit,
  and custom periodic reports. Analyzes vault data, transactions, tasks, and communications
  to provide actionable insights. Use when scheduled reports or business audits are needed.
---

# Briefing Generator

Generate automated daily and weekly briefings for business oversight.

## Overview

The Briefing Generator creates periodic reports that transform raw vault data into actionable business intelligence. These briefings help the human stay informed without micromanaging.

## Briefing Types

### 1. Monday Morning CEO Briefing

**Generated**: Every Sunday night or Monday 7 AM
**Purpose**: Comprehensive weekly business audit

### 2. Daily Morning Briefing

**Generated**: Every day at 7 AM (or configurable)
**Purpose**: Daily snapshot of priorities and pending items

### 3. Weekly Business Audit

**Generated**: Every Sunday
**Purpose**: Deep dive into metrics, finances, and bottlenecks

### 4. Custom Periodic Reports

**Generated**: On-demand or custom schedule
**Purpose**: Specific metric tracking or project updates

## Scheduling

### Windows Task Scheduler Setup

Create scheduled tasks to trigger briefing generation:

#### Daily Briefing (Weekdays at 7 AM)

```powershell
# Create scheduled task (run in PowerShell as Administrator)
$action = New-ScheduledTaskAction -Execute "uv" -Argument "run python orchestrator.py --vault `"AI_Employee_Vault`" --generate-briefing daily"
$trigger = New-ScheduledTaskTrigger -Daily -At 7am -DaysOfWeek Monday,Tuesday,Wednesday,Thursday,Friday
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
Register-ScheduledTask -TaskName "AI_Employee_Daily_Briefing" -Action $action -Trigger $trigger -Settings $settings
```

#### Weekly CEO Briefing (Sunday at 10 PM)

```powershell
# Create scheduled task (run in PowerShell as Administrator)
$action = New-ScheduledTaskAction -Execute "uv" -Argument "run python orchestrator.py --vault `"AI_Employee_Vault`" --generate-briefing weekly"
$trigger = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Sunday -At 10pm
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
Register-ScheduledTask -TaskName "AI_Employee_Weekly_CEO_Briefing" -Action $action -Trigger $trigger -Settings $settings
```

### Cron Alternative (Linux/Mac)

```bash
# Edit crontab
crontab -e

# Add daily briefing at 7 AM
0 7 * * 1-5 cd /path/to/project && uv run python orchestrator.py --generate-briefing daily

# Add weekly CEO briefing Sunday 10 PM
0 22 * * 0 cd /path/to/project && uv run python orchestrator.py --generate-briefing weekly
```

## CEO Briefing Generation Logic

### Step 1: Collect Data Sources

```python
def collect_briefing_data(self):
    """Gather all data for briefing"""
    
    data = {
        'period': self.get_period_range(),
        'completed_tasks': self.get_completed_tasks(),
        'pending_tasks': self.get_pending_tasks(),
        'emails_processed': self.get_email_stats(),
        'messages_processed': self.get_message_stats(),
        'transactions': self.get_transactions(),
        'active_projects': self.get_active_projects(),
        'business_goals': self.read_business_goals(),
        'dashboard_activity': self.get_recent_activity(),
        'lessons_learned': self.get_lessons_learned()
    }
    
    return data
```

### Step 2: Analyze Metrics

**Revenue Tracking:**
- Sum completed payments from logs
- Compare against Business_Goals.md targets
- Calculate week-over-week trend

**Task Completion:**
- Count tasks moved to Done this period
- Calculate completion rate
- Identify overdue items

**Bottleneck Detection:**
- Find tasks that took longer than expected
- Identify stuck approval requests
- Flag repeated delays

**Subscription Audit:**
- Review recurring payments
- Check for unused services (based on activity logs)
- Identify cost increases

### Step 3: Generate Briefing

```markdown
# AI_Employee_Vault/Briefings/{YYYY-MM-DD}_{Briefing_Type}.md
---
generated: {timestamp}
period: {start_date} to {end_date}
briefing_type: {daily|weekly|ceo}
---

# {Briefing Title}

## Executive Summary

{1-2 paragraph summary of overall performance}

## 📊 Key Metrics

### Revenue
- **This Week**: $X,XXX
- **MTD**: $X,XXX (XX% of $XX,XXX target)
- **Trend**: ↑ On track / ↓ Behind / → Stable

### Completed Tasks
- **This Week**: XX tasks
- **Completion Rate**: XX%
- **Average Time**: X.X days per task

### Communications
- **Emails Processed**: XX
- **Messages Processed**: XX
- **Auto-Replied**: XX (XX%)
- **Flagged for Review**: XX

## ✅ Completed This Period

- [x] Task 1 - Description
- [x] Task 2 - Description
- [x] Task 3 - Description

## 🔄 Active Projects

| Project | Progress | Due Date | Status |
|---------|----------|----------|--------|
| Project A | 75% | Jan 15 | On Track |
| Project B | 40% | Jan 30 | At Risk |

## ⚠️ Bottlenecks & Delays

| Task | Expected | Actual | Delay | Reason |
|------|----------|--------|-------|--------|
| Client proposal | 2 days | 5 days | +3 days | Awaiting client feedback |

## 💡 Proactive Suggestions

### Cost Optimization
- **Subscription X**: No activity in 45 days. Cost: $XX/month.
  - [ACTION] Cancel subscription? Move to /Pending_Approval

### Revenue Opportunities
- **Follow-up needed**: Client Y hasn't responded in 7 days
  - [ACTION] Send follow-up email? Move to /Pending_Approval

### Process Improvements
- **Pattern detected**: Invoice processing takes avg 3 days
  - [SUGGESTION] Automate invoice template generation

## 📅 Upcoming Deadlines

| Deadline | Description | Days Remaining |
|----------|-------------|----------------|
| Jan 15 | Project A final delivery | 9 days |
| Jan 31 | Quarterly tax prep | 25 days |
| Feb 1 | Monthly retainer payment | 26 days |

## 🎯 Priority Actions for This Week

1. **Complete** Project A milestone 3
2. **Follow up** with Client Y on pending invoice
3. **Review** and approve 3 pending social media posts
4. **Prepare** for quarterly tax deadline

---
*Generated by AI Employee v0.2 (Silver Tier) at {timestamp}*
*Next briefing: {next_scheduled_briefing}*
```

## Daily Briefing (Simplified)

```markdown
# Daily Briefing - {Date}

## Today's Priorities

1. ⚡ **Urgent**: Payment due for Client X ($XXX)
2. 📧 **High**: Reply to inquiry from new prospect
3. 📱 **Medium**: Schedule social media posts for week
4. 📋 **Low**: Update Business_Goals.md with Q2 targets

## Pending Your Review

- 2 email replies awaiting approval
- 1 LinkedIn post draft ready
- 1 payment request ($XXX)

## Yesterday's Summary

- ✅ Completed: X tasks
- 📧 Processed: X emails, X messages
- 💰 Revenue: $XXX

## Quick Stats

| Metric | Value |
|--------|-------|
| Inbox | X unread |
| Needs Action | X items |
| Pending Approval | X items |
| Overdue Tasks | X items |

---
*Have a productive day! 🚀*
```

## Data Sources for Analysis

### 1. Task Completion Analysis

```python
def get_completed_tasks(self, period_start, period_end):
    """Analyze completed tasks in period"""
    
    done_folder = self.vault_path / 'Done'
    completed = []
    
    for file in done_folder.glob('*.md'):
        metadata = parse_frontmatter(file)
        completed_date = parse_date(metadata.get('completed_at', ''))
        
        if period_start <= completed_date <= period_end:
            completed.append({
                'file': file.name,
                'type': metadata.get('type'),
                'completed_at': completed_date,
                'processing_time': metadata.get('processing_time')
            })
    
    return completed
```

### 2. Financial Analysis

```python
def analyze_finances(self, period_start, period_end):
    """Analyze financial transactions"""
    
    # Read daily logs
    revenue = 0
    expenses = 0
    
    for log_file in (self.vault_path / 'Logs').glob('*.json'):
        log_date = parse_date_from_filename(log_file)
        
        if period_start <= log_date <= period_end:
            transactions = json.loads(log_file.read_text())
            
            for txn in transactions:
                if txn.get('action_type') == 'payment_completed':
                    amount = txn.get('parameters', {}).get('amount', 0)
                    if txn.get('result') == 'income':
                        revenue += amount
                    else:
                        expenses += amount
    
    return {
        'revenue': revenue,
        'expenses': expenses,
        'net': revenue - expenses
    }
```

### 3. Subscription Audit

```python
def audit_subscriptions(self):
    """Review recurring payments for optimization"""
    
    # Known subscription patterns
    SUBSCRIPTION_PATTERNS = {
        'netflix.com': 'Netflix',
        'spotify.com': 'Spotify',
        'adobe.com': 'Adobe Creative Cloud',
        'notion.so': 'Notion',
        'slack.com': 'Slack',
    }
    
    # Check each payment for activity
    # Flag inactive subscriptions
    # Suggest cancellations
    
    return flagged_subscriptions
```

### 4. Bottleneck Detection

```python
def detect_bottlenecks(self):
    """Find tasks that took longer than expected"""
    
    bottlenecks = []
    
    # Compare actual vs expected completion times
    # Flag tasks exceeding thresholds
    # Identify patterns in delays
    
    return bottlenecks
```

## Automation Workflow

### Weekly Briefing Auto-Generation

1. **Trigger**: Sunday 10 PM (scheduled task)
2. **Collect**: Week's data from all sources
3. **Analyze**: Metrics, trends, bottlenecks
4. **Generate**: Create CEO Briefing markdown file
5. **Save**: To `Briefings/` folder with timestamp
6. **Notify**: Create action file in Needs_Action to alert human
7. **Update Dashboard**: Add briefing summary

### Daily Briefing Auto-Generation

1. **Trigger**: Daily 7 AM (scheduled task)
2. **Collect**: Yesterday's data + today's priorities
3. **Generate**: Create Daily Briefing markdown file
4. **Save**: To `Briefings/` folder
5. **Display**: Update Dashboard.md with key points

## Manual Briefing Generation

Generate briefing on-demand:

```bash
# Generate weekly CEO briefing
uv run python orchestrator.py --generate-briefing weekly

# Generate daily briefing
uv run python orchestrator.py --generate-briefing daily

# Generate custom briefing for specific period
uv run python orchestrator.py --generate-briefing custom --start 2026-03-01 --end 2026-03-31
```

## Business Goals Integration

Read `Business_Goals.md` to contextualize briefings:

```markdown
# From Business_Goals.md
## Q1 2026 Objectives

### Revenue Target
- Monthly goal: $10,000
- Current MTD: $4,500

### Key Metrics to Track
| Metric | Target | Alert Threshold |
|--------|--------|-----------------|
| Client response time | < 24 hours | > 48 hours |
| Invoice payment rate | > 90% | < 80% |
```

Briefing compares actual vs targets and flags when approaching alert thresholds.

## Error Handling

| Error | Recovery |
|-------|----------|
| Missing data sources | Note in briefing, continue with available data |
| Log file corrupted | Skip corrupted file, use other sources |
| Business_Goals.md missing | Generate briefing without targets |
| Calculation error | Log error, use fallback calculations |

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Briefing not generated | Check scheduled task is running |
| Empty sections | Verify data sources exist and have data |
| Incorrect metrics | Check log file format and parsing |
| Briefing not appearing in Obsidian | Verify save path is correct |

## Verification

```bash
# Test briefing generation
uv run python orchestrator.py --generate-briefing daily --dry-run

# Check output
# Should create file in AI_Employee_Vault/Briefings/
```
