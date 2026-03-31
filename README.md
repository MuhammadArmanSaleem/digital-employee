# 🤖 Personal AI Employee

> **Your life and business on autopilot. Local-first, agent-driven, human-in-the-loop.**

A hackathon project building a "Digital FTE" (Full-Time Equivalent) — an autonomous AI agent that manages personal and business affairs 24/7 using Qwen Code and Obsidian.

---

## 🏆 Hackathon Tiers

This project is organized into tiers. Select a branch to view that tier's implementation:

| Tier | Branch | Description | Status |
|------|--------|-------------|--------|
| 🥉 **Bronze** | [`bronze`](../../tree/bronze) | File watcher, Qwen Code integration, basic vault | ✅ **Complete** |
| 🥈 **Silver** | `silver` | Gmail/WhatsApp watchers, MCP servers, scheduling | ⏳ Planned |
| 🥇 **Gold** | `gold` | Full integration, Odoo, social media, CEO briefings | ⏳ Planned |
| 🏆 **Platinum** | `platinum` | Cloud deployment, A2A, always-on | ⏳ Planned |

---

## 🚀 Quick Start (Bronze Tier)

### 1. Checkout Bronze Branch

```bash
git clone https://github.com/MuhammadArmanSaleem/digital-employee.git
cd digital-employee
git checkout bronze
```

### 2. Install Dependencies

```bash
# Install uv if you haven't
curl -LsSf https://astral.sh/uv/install.sh | sh  # macOS/Linux
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"  # Windows

# Sync dependencies
uv sync
```

### 3. Run the AI Employee

**Terminal 1 - File Watcher:**
```bash
uv run python watchers/filesystem_watcher.py --vault "AI_Employee_Vault"
```

**Terminal 2 - Orchestrator:**
```bash
uv run python orchestrator.py --vault "AI_Employee_Vault"
```

### 4. Test It

Drop a file in `AI_Employee_Vault/Inbox/Drop/` and watch it get processed automatically!

---

## 📚 Documentation (Bronze Tier)

| Document | Purpose |
|----------|---------|
| **[README.md](../../tree/bronze/README.md)** | Quick start and setup guide |
| **[TESTING.md](../../tree/bronze/TESTING.md)** | How to test the workflow |
| **[TROUBLESHOOTING.md](../../tree/bronze/TROUBLESHOOTING.md)** | Common issues and fixes |
| **[QWEN.md](../../tree/bronze/QWEN.md)** | Architecture context |

---

## 🎯 What It Does

### Bronze Tier Features

- **📁 File System Watcher**: Monitors drop folder for new files
- **🤖 Qwen Code Integration**: Automatically calls Qwen Code CLI to process tasks
- **📊 Obsidian Dashboard**: Real-time status and activity tracking
- **✅ Human-in-the-Loop**: Approval workflow for sensitive actions
- **📝 Audit Logging**: Complete record of all AI actions
- **🔄 Automatic Processing**: Drop a file → AI processes → Dashboard updates

### Example Workflow

1. **You drop:** `whats_2_plus_2.txt` containing "whats 2+2"
2. **File Watcher:** Detects and creates action file
3. **Orchestrator:** Calls Qwen Code CLI automatically
4. **Qwen Code:** Processes and answers "2+2=4"
5. **Dashboard:** Updates with "Answered: 2+2 = 4"
6. **Done:** File moved to `/Done` folder

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|------------|
| **AI Reasoning** | Qwen Code CLI |
| **Language** | Python 3.13+ |
| **Package Manager** | uv |
| **File Watching** | watchdog |
| **Knowledge Base** | Obsidian (Markdown) |
| **Orchestration** | Custom Python orchestrator |

---

## 📁 Project Structure (Bronze Tier)

```
digital-employee/
├── README.md                     # This file
├── pyproject.toml                # Project dependencies
├── orchestrator.py               # Main orchestrator
├── watchers/
│   ├── base_watcher.py           # Base class for watchers
│   └── filesystem_watcher.py     # File system watcher
└── AI_Employee_Vault/            # Obsidian vault
    ├── Dashboard.md              # Real-time summary
    ├── Company_Handbook.md       # Rules of engagement
    ├── Business_Goals.md         # Objectives
    ├── Inbox/Drop/               # Drop files here
    ├── Needs_Action/             # Pending items
    ├── Done/                     # Completed tasks
    └── Logs/                     # Audit logs
```

---

## 🎓 Hackathon Information

**Event:** Personal AI Employee Hackathon 0  
**Tagline:** Building Autonomous FTEs in 2026  
**Research Meetings:** Every Wednesday at 10:00 PM PKT

### Resources

- [Hackathon Blueprint](./Personal%20AI%20Employee%20Hackathon%200_%20Building%20Autonomous%20FTEs%20in%202026.md)
- [Zoom Meeting](https://us06web.zoom.us/j/87188707642?pwd=a9XloCsinvn1JzICbPc2YGUvWTbOTr.1)
- [YouTube Channel](https://www.youtube.com/@panaversity)

---

## 📋 Pre-Hackathon Checklist

- [x] Obsidian vault with Dashboard.md and Company_Handbook.md
- [x] File System Watcher working
- [x] Qwen Code CLI integration
- [x] Basic folder structure
- [x] Orchestrator triggering Qwen Code automatically
- [ ] Gmail Watcher (Silver Tier)
- [ ] WhatsApp Watcher (Silver Tier)
- [ ] MCP Servers (Silver Tier)
- [ ] Odoo Integration (Gold Tier)

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is part of the Personal AI Employee Hackathon.

---

## 📞 Contact

**GitHub:** [@MuhammadArmanSaleem](https://github.com/MuhammadArmanSaleem)

---

*AI Employee v0.1 (Bronze Tier) | Powered by Qwen Code | Local-First | Human-in-the-Loop*
