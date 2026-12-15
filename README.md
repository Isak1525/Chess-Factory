# Chess Factory

A small software factory: I write a task as a GitHub issue, an AI step turns it into a specification, a coding agent (Claude Code) implements it, and I decide what gets accepted. The factory builds a chess game in Python.

Exam project, *AI Agents & Automation*, December 2026.

![Architecture](docs/architecture/architecture.png)

## How it works

Every task is a GitHub issue. Its label is its state:

![Task states](docs/architecture/states.png)

| Part | Role |
|---|---|
| **GitHub** | Issues, labels (state), comments (agent questions and my answers), pull requests |
| **n8n** (Docker) | Orchestrator. Four workflows poll GitHub on a schedule and move tasks between labels |
| **Runner** (`factory/runner/`) | Python/Flask on the host. Creates branch `issue-N`, runs the agent, checks the result (changed files + tests), pushes and opens the PR |
| **Claude Code** | Writes code in `chess/` only. Runs headless (`claude -p`) with restricted permissions and ends with `STATUS: DONE / QUESTION / STUCK` |

Only I approve specifications, answer questions and merge to `main`.

## Repository layout

| Path | Contents |
|---|---|
| `factory/n8n/` | n8n workflows as JSON (Refine issues, Start builds, Check builds, Check answers) |
| `factory/runner/` | The runner |
| `CLAUDE.md` | Fixed rules for the coding agent |
| `docs/spec-template.md` | Specification template |
| `docs/ai-step-prompt.md` | AI step prompt with version history |
| `docs/architecture/` | Diagrams and their sources |
| `docs/notes/evaluation-log.md` | What happened for each task and where I intervened |
| `chess/` | The product built by the factory (engine, pygame UI, pytest tests) |

## Tasks run through the factory

| Issue | Task | Pull request |
|---|---|---|
| #1 | Board and pieces (manual run, Basic A) | #10 |
| #2 | Show the board in a window | #12 |
| #8 | Chess clock (agent asked a question) | #13 |
| #3 | Legal moves for each piece | #14 |
| #5 | Check, checkmate and stalemate | #15 |

## Running it

```bash
python3 -m venv .venv
.venv/bin/pip install -r chess/requirements.txt -r factory/runner/requirements.txt

# the chess game
.venv/bin/python -m chess.ui
.venv/bin/pytest chess/tests -q

# the runner (n8n reaches it at http://host.docker.internal:8765)
export RUNNER_TOKEN=<shared secret, also stored as an n8n credential>
.venv/bin/python factory/runner/runner.py
```

The n8n workflows are imported manually from `factory/n8n/`. They need a GitHub credential (fine-grained token for this repository) and a Header Auth credential with the runner token.
