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

## Docker Desktop demo

Stop the native browser demo with Ctrl+C to free port 8765. Keep your Windows Ollama instance running with `qwen3:4b` available. Start Docker Desktop and run these commands from the repository folder:

```powershell
docker compose up --build -d
docker compose exec agentos python -c "from urllib.request import urlopen; print(urlopen('http://host.docker.internal:11434/api/tags', timeout=10).status)"
```

An HTTP 200 confirms the container can reach Windows Ollama. If that check fails, use the native browser demo while troubleshooting local Docker networking. The first Docker build may download the free Python base image. Inference uses your existing Windows model.

Open [the Docker demo](http://127.0.0.1:8765), submit a synthetic ticket, and save the decision. Copy the run ID shown in the browser. Run `docker compose down` and then `docker compose up -d`. Reopen the run by ID to verify persistence. The Docker demo starts with its own SQLite database in a named volume. The native CLI and browser keep using the existing repository database, including `smoke-1`.

To run the Docker build, live inference, approval, and persistence checks together, run `& $python312 .\verify_demo.py` from the repository. It creates one synthetic run and recreates the AgentOS container while preserving its volume.

## Local learning and references

`agentos_learning.py evaluate` scores a candidate trained on bundled synthetic examples and reviewed tickets from the selected database. It reports category and priority counts against majority baselines and retrieval recall on six held-out synthetic examples. Use only synthetic reviews. Use `promote VERSION` with the version printed by evaluation to activate a candidate that beats both baselines. Use `predict "synthetic ticket"` to see the active classifier's output and reference IDs. `rollback` restores the previous promoted version when one exists. Prefix these commands with `& $python312 .\agentos_learning.py`, or use `docker compose exec agentos python agentos_learning.py` to work with the Docker database.

New Ollama drafts can use snippets from four bundled reference notes. Reference retrieval uses local word matching. The promoted classifier is exposed through the learning command for evaluation and demonstration. Ollama still generates the browser and CLI drafts.
