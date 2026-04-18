---
name: human-in-the-loop-approval
description: |
  Manage approval workflow for sensitive actions. Creates approval requests,
  monitors for approvals/rejections, and executes approved actions safely.
  Use when any action requires human oversight (payments, emails, posts, etc.).
---

# Human-in-the-Loop (HITL) Approval

Manage approval workflow for all sensitive AI employee actions.

## Overview

The HITL approval system ensures the AI Employee never takes sensitive actions without human oversight. All approval requests follow the same pattern regardless of action type.

## Approval Lifecycle

### 1. Create Approval Request

When AI detects a sensitive action needed:

```markdown
# AI_Employee_Vault/Pending_Approval/{TYPE}_{description}_{timestamp}.md
---
type: approval_request
action: {action_type}
created: {timestamp}
expires: {expiration_timestamp}
status: pending
priority: {critical|high|medium|low}
---

## Action Details

{Detailed description of what will happen}

## Parameters

- **What**: {specific action}
- **Who**: {target/recipient}
- **When**: {scheduled time}
- **Why**: {reason/justification}

## Risk Assessment

- **Impact**: {low|medium|high}
- **Reversible**: {yes|no}
- **Estimated Cost**: {if applicable}

## To Approve
Move this file to /Approved folder.

## To Reject
Move this file to /Rejected folder.

## To Request Changes
Edit this file with comments and move back to /Pending_Approval
```

### 2. Human Reviews

Human reviews the approval request file in Obsidian and decides:

- **Approve** → Move to `/Approved/`
- **Reject** → Move to `/Rejected/`
- **Request Changes** → Edit file with comments, leave in `/Pending_Approval/`

### 3. Orchestrator Processes

Orchestrator monitors folders:

```python
# Check for new approvals
approved_files = list(vault_path / 'Approved').glob('*.md')
for approved_file in approved_files:
    execute_approved_action(approved_file)
    move_to_done(approved_file)

# Check for rejections
rejected_files = list(vault_path / 'Rejected').glob('*.md')
for rejected_file in rejected_files:
    log_rejection(rejected_file)
    notify_ai_of_rejection(rejected_file)
    move_to_done(rejected_file)
```

### 4. Execute or Handle

- **Approved**: Execute the action, log result, move to Done
- **Rejected**: Log rejection, notify AI, suggest alternatives

## Approval Types & Rules

### Email Actions

| Action | Auto-Approve | Requires Approval |
|--------|--------------|-------------------|
| Reply to known contact | ✅ Yes | - |
| Reply to new contact | - | ❌ Always |
| Bulk send (>10) | - | ❌ Always |
| Forward email | - | ❌ Always |
| Delete email | - | ❌ Always |

### Payment Actions

| Action | Auto-Approve | Requires Approval |
|--------|--------------|-------------------|
| Payment < $50 (known payee) | ✅ Yes | - |
| Payment $50-$500 | - | ❌ Always |
| Payment > $500 | - | ❌ Always + escalate |
| New payee setup | - | ❌ Always |

### Social Media Actions

| Action | Auto-Approve | Requires Approval |
|--------|--------------|-------------------|
| Like posts (< 20/day) | ✅ Yes | - |
| Create new post | - | ❌ Always (first time) |
| Comment on posts | - | ❌ Always |
| Send connection request | - | ❌ Always |
| Send InMail | - | ❌ Always |

### File/System Actions

| Action | Auto-Approve | Requires Approval |
|--------|--------------|-------------------|
| Create/read files | ✅ Yes | - |
| Move files within vault | ✅ Yes | - |
| Delete files | - | ❌ Always |
| Move files outside vault | - | ❌ Always |

## Approval Request Examples

### Example 1: Email Reply to New Contact

```markdown
---
type: approval_request
action: email_reply
to: newclient@company.com
subject: Re: Service Inquiry
created: 2026-04-06T10:30:00Z
expires: 2026-04-07T10:30:00Z
status: pending
priority: medium
contact_type: new
---

## Email Reply Draft

**To:** newclient@company.com
**Subject:** Re: Service Inquiry

Hi [Name],

Thank you for your interest in our services. I'd be happy to schedule a consultation...

## Context

- Received inquiry about [service]
- From new contact (not in contacts.md)
- Response drafted per Company_Handbook guidelines

## Risk Assessment

- **Impact**: Low (standard reply)
- **Reversible**: Yes (can follow up)
- **Estimated Cost**: None

## To Approve
Move this file to /Approved folder.

## To Reject
Move this file to /Rejected folder.
```

### Example 2: LinkedIn Post

```markdown
---
type: approval_request
action: linkedin_post
content_type: business_update
created: 2026-04-06T08:00:00Z
expires: 2026-04-06T20:00:00Z
status: pending
priority: low
---

## LinkedIn Post Draft

🎉 Exciting milestone! We've just completed our 50th project this quarter.

Key achievements:
• 95% client satisfaction rate
• Average delivery time: 2 days ahead of schedule
• Expanded team by 30%

Thank you to our amazing clients and team!

#Milestone #Business #Growth

## Context

- Based on Q1 achievements from Business_Goals.md
- Generated from recent activity in Dashboard.md
- Scheduled for optimal engagement time (9 AM)

## Risk Assessment

- **Impact**: Low (positive business update)
- **Reversible**: Yes (can edit/delete post)
- **Estimated Cost**: None

## To Approve
Move this file to /Approved folder.

## To Reject
Move this file to /Rejected folder.
```

### Example 3: Payment

```markdown
---
type: approval_request
action: payment
amount: 250.00
currency: USD
recipient: Cloud Services Inc
recipient_account: ****1234
created: 2026-04-06T14:00:00Z
expires: 2026-04-07T14:00:00Z
status: pending
priority: high
---

## Payment Details

- **Amount**: $250.00 USD
- **To**: Cloud Services Inc
- **Account**: ****1234
- **Reference**: Monthly hosting invoice #INV-2026-04
- **Due Date**: April 10, 2026

## Context

- Recurring monthly payment (known payee)
- Amount matches previous months
- Invoice verified in accounting system
- Due in 4 days (flagged as high priority)

## Risk Assessment

- **Impact**: Medium (financial transaction)
- **Reversible**: No (payment is final)
- **Estimated Cost**: $250.00

## To Approve
Move this file to /Approved folder.

## To Reject
Move this file to /Rejected folder.
```

## Approval Monitoring

### Orchestrator Check Cycle

```python
def check_approvals(self):
    """Check for new approvals and rejections"""
    
    # Check approved files
    approved = list(self.approved_folder.glob('*.md'))
    for approval_file in approved:
        self.process_approval(approval_file)
    
    # Check rejected files
    rejected = list(self.rejected_folder.glob('*.md'))
    for rejection_file in rejected:
        self.process_rejection(rejection_file)
```

### Escalation Rules

Automatically escalate to human when:

1. **Expired Approvals**: Approval request older than expiration time
2. **High Priority Unanswered**: High/critical priority pending > 4 hours
3. **Multiple Rejections**: Same action rejected 2+ times
4. **Unusual Patterns**: Unexpected action types or amounts

Escalation creates file in vault and logs to audit trail.

## Execution After Approval

When approval is received:

1. **Validate**: Check approval file is complete and valid
2. **Log**: Record approval in audit log
3. **Execute**: Perform the approved action
4. **Verify**: Confirm action completed successfully
5. **Update Dashboard**: Reflect completed action
6. **Move to Done**: Archive all related files

### Execution Example

```python
def execute_approved_approval(self, approval_file: Path):
    """Execute an action that has been approved"""
    
    # Read approval file
    content = approval_file.read_text()
    metadata = parse_frontmatter(content)
    
    # Validate
    if metadata.get('status') != 'approved':
        return
    
    # Execute based on action type
    action_type = metadata.get('action')
    
    if action_type == 'email_reply':
        result = self.send_email(metadata)
    elif action_type == 'linkedin_post':
        result = self.post_to_linkedin(metadata)
    elif action_type == 'payment':
        result = self.process_payment(metadata)
    
    # Log result
    self.log_action('approval_executed', {
        'file': approval_file.name,
        'result': result,
        'executed_at': datetime.now().isoformat()
    })
    
    # Move to Done
    approval_file.rename(self.done_folder / approval_file.name)
```

## Safety Rules

**Never bypass approval for:**
- Payments to new recipients
- Any action marked irreversible
- Actions involving legal or medical matters
- Bulk communications
- System configuration changes

**Can auto-approve:**
- Routine replies to known contacts
- Liking social media posts (within limits)
- File operations within vault
- Data categorization and organization

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Approval not processed | Check orchestrator is running |
| File stuck in Pending | Verify file format and frontmatter |
| Approval expired | Recreate approval request with new timestamp |
| Action failed after approval | Review error logs, recreate approval if needed |

## Verification

```bash
# Test approval workflow
# 1. Create test approval in Pending_Approval
# 2. Move to Approved manually
# 3. Verify orchestrator processes it
# 4. Check action was executed and file moved to Done
```
