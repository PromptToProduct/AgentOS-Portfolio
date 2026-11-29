# AgentOS

AgentOS is a local-first help-desk triage demo from PromptToProduct. Submit a synthetic ticket, get a draft from Ollama, and accept or correct it in the browser. AgentOS stores the draft and the human decision in SQLite so you can reopen the run later.

- **Local inference** with Ollama and `qwen3:4b`, with no hosted API required.
- **Human review** of drafts across hardware, software, network, security, billing, and other requests.
- **Versioned classifier** with confidence scores, review flags, promotion, and rollback.

## Run the Docker demo

Start Docker Desktop and Ollama on Windows. Make sure `qwen3:4b` is available in Ollama, then run this from the repository root:

```powershell
docker compose up --build -d
```

Open [AgentOS on your computer](http://127.0.0.1:8765) and submit this synthetic ticket:

> The demo Wi-Fi router is offline and the team cannot work.

Review the draft, then select **Accept draft** or save a correction. Copy the run ID for **Open saved run**. Docker keeps decisions in a named SQLite volume so you can reopen the run after restarting the container.

![AgentOS showing a draft recommendation and saved decision for a synthetic Wi-Fi ticket](docs/images/agentos-review.png)

In this demo, the reviewer accepted the draft classifying the Wi-Fi outage as a high-priority network issue.

To verify the build, live inference, review, and persistence in one run, use Python 3.12:

```powershell
$python312 = Join-Path $HOME 'AppData\Local\Programs\Python\Python312\python.exe'
& $python312 .\verify_demo.py
```

The verification script creates a synthetic run and recreates the container while preserving its volume. If the native demo is running, stop it first to free port 8765. If inference fails in Docker, this command checks connectivity to Ollama. Expect HTTP 200:

```powershell
docker compose exec agentos python -c "from urllib.request import urlopen; print(urlopen('http://host.docker.internal:11434/api/tags', timeout=10).status)"
```

## Learning V2 benchmark

The classifier trains on **432 synthetic tickets generated from 144 scenarios** (72 template-style and 72 written in everyday language). A separate set of **18 independently written tickets** is used for evaluation. The reported scores describe this small synthetic benchmark.

| Metric | V2 | Majority baseline |
| --- | ---: | ---: |
| Category correct | 16/18 | 3/18 |
| Priority correct | 17/18 | 6/18 |
| Category macro F1 | 0.887 | |
| Priority macro F1 | 0.944 | |

## Ollama drafts with a classifier cross-check

Ollama writes each draft. The reference lookup ignores filler words, so unrelated notes are not attached. The bundled classifier then cross-checks the draft: a low priority is raised to medium when the classifier detects degraded work, and the rationale carries a review note when the two disagree on the category. The reviewer always makes the final decision.

On 30 newly written synthetic tickets, locked before any tuning and scored once:

| Setup | Category | Priority | Fully correct |
| --- | ---: | ---: | ---: |
| Classifier alone | 16/30 | 18/30 | 6/30 |
| Previous Ollama setup | 19/30 | 22/30 | 14/30 |
| Cross-checked Ollama setup | 27/30 | 25/30 | 23/30 |

All three wrong categories carried a review note. These are small synthetic sets, so treat the numbers as indicative.

The expected reference appeared in the top two for 16 of 18 tickets. The classifier flagged 7 of 18 tickets for review.

```powershell
docker compose exec agentos python agentos_learning.py evaluate
docker compose exec agentos python agentos_learning.py promote VERSION
docker compose exec agentos python agentos_learning.py predict "The vendor invoice shows a duplicate payment."
```

Replace `VERSION` with the identifier printed by evaluation. The report includes per-label precision, recall, and F1, plus confusion matrices with actual labels on rows and predicted labels on columns. Vocabulary and class counts come from the training set. Saved reviews are excluded to prevent benchmark paraphrases from entering training.

Confidence scores are uncalibrated. The classifier flags a prediction for human review if either score is below 0.75, fewer than two training terms match, or the artifact predates V2. The classifier is advisory. Ollama generates browser and CLI drafts, and the reviewer records the final decision. Use `rollback` to restore the previous promoted classifier when one exists. V1 artifacts and existing decisions remain readable.

## Preview learning from human corrections

After saving a category or priority correction on a synthetic ticket, compare the bundled classifier with an experimental classifier trained on those corrections:

```powershell
docker compose exec agentos python agentos_learning.py feedback-preview "The supplier charged us twice for the same subscription."
```

The report shows both predictions and the number of unique corrections used. Accepted drafts and rationale-only changes contribute no labels. If multiple corrections have the same set of normalized words, the latest saved correction wins, with run ID breaking timestamp ties. Exact normalized matches to benchmark tickets are skipped. The preview fits in memory, reads the selected database without writing to it, and stays outside benchmark evaluation and promotion. The preview scores describe model confidence only. Use synthetic tickets and corrections.

For a native database, run `agentos_learning.py feedback-preview` with the same Python executable used to launch the demo.

## Run without Docker

With Python 3.12 and Ollama running, start the browser demo from the repository root:

```powershell
$python312 = Join-Path $HOME 'AppData\Local\Programs\Python\Python312\python.exe'
& $python312 .\agentos_web.py
```

Open [the local browser demo](http://127.0.0.1:8765). The native browser and CLI share a local SQLite database. The Docker demo uses its own volume. Initial inference may take longer while Ollama loads the model.

Use a unique synthetic run ID for the CLI example:

```powershell
& $python312 .\agentos.py submit demo-1 'The demo workstation cannot connect to Wi-Fi.'
& $python312 .\agentos.py show demo-1
& $python312 .\agentos.py correct demo-1 network high 'The workstation cannot get online.'
```

Use `accept demo-1` to keep a draft as written. Each run allows one final decision. If Ollama fails, restore it and rerun the original submission with `--retry`.

Run the learning regressions with `& $python312 -B -m unittest -v`.

- [Architecture and delivery milestones](docs/architecture.md)
- [Project rules](AGENTS.md)
