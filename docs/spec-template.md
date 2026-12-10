# Specification Template (v2)

Every task is rewritten into this format before approval.
The coding agent receives only this spec, so everything it needs must be here.

The first six sections are written by the AI step in n8n.
The Constraints section is added automatically by n8n (not by the AI),
so the fixed rules can never be forgotten or rewritten by the model.

---

## What to build
1-3 sentences describing the behaviour from the player's point of view.

## Why
1-2 sentences. The value it adds.

## Dependencies
Other GitHub issues that must be Done first, e.g. #2. "None" if none.

## Acceptance criteria
2-5 checkboxes: "- [ ] Given ..., when ..., then ...". Must be checkable as yes/no.

## Out of scope
What must NOT be built in this task.

## Open questions
Decisions about the requirements that the user must make before approval.
Not implementation questions. "None" if none.

## Constraints (added by n8n)
- All game code lives in `chess/`. Do not modify `factory/`, `docs/` or `.github/`.
- Language: Python 3. Tests: pytest. UI: pygame.
- Game logic lives in `chess/engine/` and must not import pygame. UI lives in `chess/ui/`.
- Do not use external chess libraries (e.g. python-chess).
- Do not modify or delete existing tests. Add new tests in `chess/tests/`.
- If anything is unclear, ask instead of guessing.
