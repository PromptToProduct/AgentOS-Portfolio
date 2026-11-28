# AgentOS

AgentOS is the first PromptToProduct portfolio project. It is a local-first application for running and reviewing AI-assisted workflows. The first workflow will draft an internal IT help-desk triage recommendation from a synthetic ticket so a reviewer can accept or correct it.

The first triage prototype runs from PowerShell. It uses Python 3.12, the local Ollama instance, and a SQLite database stored beside the script. Use only synthetic tickets.

- [Standing project rules](AGENTS.md)
- [Architecture and delivery milestones](docs/architecture.md)

From the repository folder, with Ollama running and `qwen3:4b` available:

```powershell
$python312 = Join-Path $HOME 'AppData\Local\Programs\Python\Python312\python.exe'
& $python312 .\agentos.py submit demo-1 'The demo workstation cannot connect to Wi-Fi.'
& $python312 .\agentos.py show demo-1
& $python312 .\agentos.py correct demo-1 network high 'The workstation cannot get online.'
& $python312 .\agentos.py show demo-1
```

Use `accept demo-1` to keep a draft as written. Each run allows one final decision. If a submission records an Ollama failure, repeat the original `submit` command with `--retry` after restoring Ollama. The web application and PostgreSQL are future milestones. The prototype has no Python package dependencies.

The first request may take longer while Ollama loads the model. AgentOS gives Ollama a 120-second socket timeout.

## Browser demo

From the repository folder, start the browser demo with the same Python 3.12 executable:

```powershell
& $python312 .\agentos_web.py
```

Open [the local AgentOS demo](http://127.0.0.1:8765). Submit a synthetic ticket, or enter `smoke-1` in **Open saved run** to see an existing CLI decision. The browser and CLI share the same SQLite file. Press Ctrl+C in PowerShell to stop the demo. Saved runs remain available after restarting it.
