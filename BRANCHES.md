# Git branches — tier presentations

| Branch | Contents | Use for |
|--------|----------|---------|
| **`bronze`** | Bronze-only snapshot: filesystem watcher, orchestrator, vault workflow (commit `41b8360` area) | Bronze tier demo |
| **`silver`** | Full Silver: MCP email, HITL Gmail/LinkedIn, Gmail/WhatsApp watchers, utils, skills | Silver tier demo |
| **`main`** | Merged: **full latest implementation** (same tree as Silver) + default for judges | Clone default / full project |

## Checkout

```bash
git fetch origin
git checkout bronze    # Bronze only
git checkout silver    # Silver
git checkout main      # Full project (recommended default)
```

## Tags (pinned milestones)

- **`tier-bronze`** → Bronze milestone commit  
- **`tier-silver`** → Silver milestone commit  

```bash
git checkout tier-bronze
git checkout tier-silver
```

After pushing, set the GitHub **default branch** to **`main`** (Settings → General → Default branch).
