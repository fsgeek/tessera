# Drain fix (incident 2026-12-09): reviews and disposition

- **Codex r1** (`CODEX-r1.md`): deploy after fixes.
  - **Finding 1** (logs don't prove every missed poll chose the empty slot): accepted as a stated residual. The SQS
    metrics show no KMS receives in the missed polls, which supports the root cause. Short-poll misses remain possible
    and are not claimed fixed.
  - **Finding 2** (a slot seen empty stayed excluded for the rest of the drain): **fixed.** The empty marks are
    cleared after any round that makes progress.
  - **Finding 3** (a retry after an empty read can overrun the drain's share): **narrowed, not mechanised.** A
    worst-case reservation (73 s per receive) would have refused the retry whenever receives are slow, and Gemini's
    slow-SQS test showed that cost. The docstring now states the bound instead: at most one extra receive per slot
    before every slot has been seen empty. The first message of a round could already overrun (ILC-I7).
  - **Findings 4 and 5**: addressed by the receive-order test and the eligible-again test in
    `tests/test_incident_2026_12_09.py`.
- **Gemini 4 Neon High** (`tests/test_drain_independent.py`, written from `GEMINI-brief-1.txt` without reading the
  steward's test or git history): 21 tests, all passing on the first fix. After Codex's finding 2 changed the design,
  three tests asserted the old exclusion. Gemini revised only those itself (`GEMINI-brief-2.txt`,
  `GEMINI-revision-report.txt`; the first headless attempt was denied shell access, so the second ran under
  `--sandbox --dangerously-skip-permissions`). Its changes were confined to its own file, checked by `git status`.
- **Result:** full issuer suite **287 passed** (2026-12-10). Not deployed yet.
