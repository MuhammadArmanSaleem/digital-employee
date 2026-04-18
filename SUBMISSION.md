# Hackathon submission — Personal AI Employee

## Tier declaration

**Silver Tier**

## Repository

- Remote: `https://github.com/MuhammadArmanSaleem/digital-employee` (update branch after push)
- Primary project path: `bronze tier/` (Python package `ai-employee`)

## Demo video

- **Link:** *(add your 5–10 minute demo URL here)*

## Submission form

- Google Form: https://forms.gle/JR9T1SJq5rmQyGkGA

## Security disclosure

- Secrets live in `.env` (not committed) and `credentials/` (gitignored JSON, tokens, WhatsApp/LinkedIn browser profiles).
- `DRY_RUN` defaults to safe logging for email MCP and LinkedIn publisher until you explicitly disable it.
- Human-in-the-loop: sensitive sends and posts require markdown approvals moved into `Approved/` before the orchestrator executes actions.

## Reasoning engine note

This implementation uses **Qwen Code CLI** in the orchestrator loop. The vault layout, watchers, MCP email server, and approval workflow match the hackathon architecture; **Claude Code** can be substituted as the executor with the same folders and MCP registration if required by course policy.
