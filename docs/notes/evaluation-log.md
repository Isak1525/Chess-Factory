# Evaluation log

| Issue | Step | What happened | My intervention |
|---|---|---|---|
| #1 | Refine (llama3.2) | Wrong piece count, no "when" in criteria, implementation details as criteria, implementation questions. Output differed between runs. | Rewrote acceptance criteria to concrete squares, fixed count, removed open questions, added back-rank criterion. |
| #1 | Refine (n8n) | Re-running "Execute step" on Update Issue reused old data and overwrote my corrected spec. | Restored spec from file with gh. |
| #1 | Build (Claude Code, manual) | Done in 42 s, no questions. 7/7 criteria met, 8 tests passed. Only files in chess/ changed. Added an extra test for invalid square names. | Reviewed diff, ran tests myself, merged PR #10. |
| #11 (test) | Start builds + Check builds (fake agent) | Start builds sent the job to the runner (202) and set Building. Check builds first got 401 Unauthorized because the credential header name was wrong, and the issue stayed in Building silently. | Fixed header name to X-Runner-Token. Changed Stuck rule to catch all status codes >= 400 so runner errors are never silent. |
| #2 | Refine (llama3.2, scheduled) | Refined automatically by the published workflow. Invented a requirement (pieces "oriented"), vague criteria, nothing on how to start the game or draw pieces. | Rewrote criteria: launch command, a1 dark, white at bottom, pieces as circles with letters, headless pytest rendering. |
| #2 | Build (automatic: n8n + runner + claude -p) | First fully automatic build. Done in ~97 s, no questions. Runner checked changes, ran tests (15 passed), opened PR #12. No protected files touched. | Visual QA: opened the window and checked the board. Ran tests myself. Merged. |
