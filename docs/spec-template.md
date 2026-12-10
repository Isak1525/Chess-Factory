# Specification Template

Every task is rewritten into this format by the AI step in n8n before approval.
The coding agent receives only this spec, so everything it needs must be here.

---

## What to build
<!-- 1-3 sentences. Concrete behaviour from the player's point of view. -->

## Why
<!-- 1-2 sentences. The value it adds. Helps the agent make small decisions correctly. -->

## Dependencies
<!-- Issues that must be Done first, e.g. #2. Write "None" if none. -->

## Constraints
- All game code lives in `chess/`. Do not modify `factory/`, `docs/` or `.github/`.
- Language: Python 3. Tests: pytest. UI: pygame.
- Game logic lives in `chess/engine/` and must not import pygame. UI lives in `chess/ui/`.
- Do not use external chess libraries (e.g. python-chess).
- Do not modify or delete existing tests. Add new tests in `chess/tests/`.
- If anything is unclear, ask instead of guessing.
<!-- + task-specific constraints -->

## Acceptance criteria
<!-- Each criterion must be checkable as yes/no, preferably by a pytest test. -->
- [ ] Given ..., when ..., then ...

## Out of scope
<!-- What the agent must NOT build in this task. -->

## Open questions
<!-- Ambiguities the AI step could not resolve. Answered by you before Approved.
     Write "None" if the spec is unambiguous. -->
