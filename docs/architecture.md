# AgentOS architecture

## First workflow

A reviewer submits a synthetic IT help-desk ticket describing a routine equipment or software issue. The backend validates the ticket, creates a run record, and sends a bounded prompt to the local Ollama model. It validates the model response against a triage schema with category, priority, and rationale. The reviewer accepts or corrects those fields. The system records the final decision and review history. The workflow has no ticketing integration.

## Component boundaries

The first implementation uses a Python CLI, a loopback-only browser demo, and a shared SQLite file. The prototype stores the current draft, final decision, timestamps, and latest failure. The table below describes the target application.

| Component | Responsibility and planned technology |
| --- | --- |
| Web interface | React and TypeScript for ticket entry, run status, and reviewer decisions. |
| Application service | Python 3.12 and FastAPI for input validation, run orchestration, review decisions, and application-enforced permissions. |
| Inference adapter | Ollama with qwen3:4b. Use bounded requests and timeouts. Validate every response before displaying it as a recommendation. |
| Persistence | Local PostgreSQL for tickets, runs, decisions, and audit events. Add pgvector when there are approved reference documents and a retrieval evaluation. |
| Learning and evaluation | Establish a scikit-learn baseline from reviewed labels. Evaluate River for incremental learning against the same baseline once enough feedback exists. |
| Delivery and testing | Docker for local service packaging, pytest for backend coverage, and Playwright for the browser workflow. |

The application service owns the run state and data writes. Draft generation can finish in a reviewable state or fail with a recorded reason. A bounded retry must avoid duplicate runs or decisions. A review changes the record only through an explicit reviewer action. Persist run IDs, timestamps, state transitions, model identifier, prompt version, and decisions for traceability. Keep raw ticket content and prompts out of operational logs.

## Learning and safety

The demo implements a small dependency-free text classifier with two prediction heads and a majority baseline. Promotions are versioned in SQLite and can be rolled back. Learning V2 trains on 432 synthetic tickets generated from 144 scenarios (72 template-style and 72 in everyday language) and evaluates on 18 separately written synthetic tickets. The benchmark measures performance on this synthetic set. Saved human reviews are excluded from V2 training to keep benchmark paraphrases out of the training data. The first retrieval adapter searches bundled text notes, ignoring filler words, and adds relevant excerpts to the Ollama prompt. The bundled classifier cross-checks each Ollama draft: it raises a low priority to medium when it detects degraded work and adds a review note to the rationale when the categories disagree. The reviewer still decides.

A future feedback-training workflow can use reviewer corrections as labeled examples. Keep evaluation examples separate from training and compare category and priority performance against the baseline. Assign a version to each candidate model and require review of evaluation results before promotion. Preserve the prior version for rollback.

Run the prototype on loopback with synthetic data. Treat model output as data and use schema validation before presenting it. Keep shell execution, filesystem access, outbound actions, and credentials outside model control. A future external integration requires its own permission checks and explicit human approval before side effects. Multi-user or network exposure requires a separate access-control and data-handling design.

## Milestones and acceptance

1. **Foundation.** Initialize the separate local repository and verify the project rules and architecture are present.
2. **Local triage.** Submit a synthetic ticket, receive a schema-valid Ollama recommendation, correct or accept it, and confirm the decision persists. Test timeout, invalid output, and duplicate submissions.
3. **Local demo.** Package and verify the services with Docker. Run the browser flow and verify a stored decision remains available after a restart.
4. **Adaptive learning.** Evaluate reviewed labels against a baseline with held-out data. Demonstrate versioned promotion and rollback using synthetic examples.
5. **Knowledge retrieval.** Evaluate answers grounded in approved reference documents before adding pgvector to the demo workflow.
