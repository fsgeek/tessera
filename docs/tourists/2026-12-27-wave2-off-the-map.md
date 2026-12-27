<!-- Wave 2, 2026-12-27. A Claude Haiku tourist (claude-haiku-5-5), given wave 1's pages: off-the-map. Verbatim; nobody checked it. -->

# Sketchbook: an afternoon in `tessera`, the side streets

## The path I took

1. **Read the four earlier sketchbooks** in `docs/tourists/`. They cover the front door, the attic (travelog, formal gate, steward), the kitchen counter (the release 2 production sheet) and the shop window (the public page and the v1-3 capture). None of them mention `.worktrees/`, `.claude/worktrees/`, `docs/incidents/`, `docs/requests/`, `docs/decisions/`, `docs/tests/`, `docs/smoke/` or the neighbours' letters.
2. **Side streets in the repo:**
   - `git worktree list`, `git branch`, `git cherry` against `main`. This showed three worktrees and several `steward/*` branches.
   - `docs/incidents/` (both reports, in full).
   - `docs/handoff-2026-12-20-owner.md`, to find out what "the cairn" means.
   - `docs/ietf/2026-12-20-note.md` (checked that it exists).
   - `docs/tests/dead-service-2026-12/README.md`.
   - `docs/tests/relying-party-2026-12/BRIEF.md` (listing only, for the tester folders).
   - `docs/smoke/2026-11-16-first-receipt/`, with `sha256sum -c`.
3. **Over the fence** into `/home/tony/projects`:
   - `wamason.com/ayllu/the-promise-sounded-like-the-work/` (the start of the text).
   - Uncommitted state in `tupay`, `yanantin`, `hamutay` and `fsgeek.ca` (status and diff only).

Everything was read-only: git read commands, `cat`, `ls`, `grep`, `sha256sum -c`. I ran no programs and wrote nothing. I did not enter any `tmp/` folder. I did not open `.codex/config.toml`, anything `.env`/key-shaped, `.claude/settings.local.json`, the tester answers, or the `docs/requests/` letters.

## What surprised me

- **The steward's incident write-ups are the best prose I read today.** The 12-09 dependency-confusion report names the exposure, what was checked, what wasn't ("No evidence of outbound connections was sought"), and then has a second steward come back and review the quarantined environment file by file against PyPI wheels (477 files, 0 differ). It ends with a *forward* risk, not a backward one: any project that installs `tessera-verify` by name from PyPI gets someone else's package. The D6 report is the same: it says what the root cause is and also says "not yet confirmed by a test." That honesty is rare.
- **The "cairn" is a personal essay**, not a project term. The attic visitor flagged it as unexplained. The 12-20 handoff says "The cairn: done", and the essay is a signed "field note" on the author's own site, `wamason.com/ayllu/the-promise-sounded-like-the-work`. Its finding is that the steward offered three things in a message ("I'll add that") and none were written. It also says that a promise "meets nothing", unlike an alarm or a shell refusal. I checked one of its claims: the weekly IETF note was offered and is now in `docs/ietf/2026-12-20-note.md`, and that file admits it is "eight days late". I did not check the other two promised entries.
- **The "unmerged" steward branches aren't unmerged in content.** `steward/production-sheet`, `steward/tails-paths` and `steward-2026-12-12` each show zero commits that are absent from `main` by patch-id. They're behind `main` by 2, 28 and 43 commits. Anyone running `git branch` would take them for abandoned work.
- **Smoke-test checksums all pass.** All seven files in `docs/smoke/2026-11-16-first-receipt/` match `SHA256SUMS`, and `receipt.json`'s hash equals `receipt_sha256` in `final-status.json`.

## What I enjoyed, and what I didn't

**Enjoyed:**
- The dead-service test. It is written as a pre-registration, with a table of expected results. It runs by dropping all outbound traffic, and it records what the steward did when the run failed. The page's gaps were found and written up, and the write-up says the operator was the steward, not a stranger. That is a good, honest correction.
- The incident reports as a set. The 12-09 D6 incident has a good line: "D6 did its job."

**Didn't enjoy:**
- The handoffs are dense. "A14.2 item 5", "r10b", "ILC-I7" and "tessera-ro" all appear without explanation. I could follow them only because the incidents spell things out.
- `git log` is mostly `ots: stamp` lines. This is the same complaint the attic visitor made, and it still stands.

## Saw, but didn't dig into

- **`.worktrees/release-pins/`** is a full second checkout with its own `.venv`, `timestamps/` and `prototype/`. It's gitignored, and I didn't compare it with the main tree. It might be stale, or it might be a live work area.
- **`.claude/worktrees/steward-2026-12-11`** is a third checkout, and `.claude/` isn't in `.gitignore`. Only the worktree list says it's a worktree.
- **`docs/decisions/2026-12-05-hash-based-authorship-key.md`** and **`docs/decisions/2026-12-07-commit-key-rotation.md`** look like the commit-signing story, and they're concrete. I didn't read them.
- **`wamason.com/ayllu/`** has about 25 other field notes (such as `a-correction-has-to-be-found` and `pass-the-glass-before-it-goes-dark`) and a `sync-from-live.sh`. The essay links to them.
- **`fsgeek.ca`** has 98 files changed and uncommitted, 494 insertions and 533 deletions, and the sample I read was a link rewrite (absolute to relative). It looks like a regenerated build, but I can't say whether it's a generator run or hand edits.

## Puzzled, and how sure I am

1. **Tester answers sit in the repo whose brief forbids reading them.** `docs/tests/relying-party-2026-12/BRIEF.md` says a run that "reads the repository's test folders is discarded". The same folder has `results/answers-deepseek.md`, `answers-kimi.md` and their trajectories, which other testers could read. **I read that brief myself**, so I should say so, although as a tourist I'm not a tester. I didn't open the answers. I don't know whether the repository is public. If it is, the blind test is already contaminated for future testers. Confidence it's a problem: medium. It depends on visibility, which I can't see from here.
2. **Evidence in ephemeral places.** A quarantine was moved to `/tmp` (which the 12-09 report says is a tmpfs), and the 12-20 handoff says the harness for 35 session-refusal cases "was in a temporary directory that is gone". Two data points, so this may be a pattern, but I'd call it a concern, not a finding. Confidence: medium.
3. **Letters that exist only as untracked files.** The 12-20 handoff says "Letters are delivered, not filed." Right now `tupay` holds 3 untracked Tessera letters, `yanantin` holds 7, and `hamutay` holds 2. A clean checkout in those projects would delete them. This is probably deliberate, and the handoff admits it, but it's an odd way to deliver a message. Confidence in the status output: high. Confidence it's a risk: low.
4. **`tupay`'s hook installer is uncommitted.** `scripts/install-hooks.sh` in `tupay` is modified, with signing checks and a new `pre-push` hook, and the `pre-push` script is untracked. The motivation in the comment is a real 12-08 push rejection. Confidence I'm reading it right: medium.
5. **Two incidents' prose versus their status lines.** The 12-09 D6 report's "Status 2026-12-11" says the fix was deployed, and it also says the second request of 12-11 "signed in one poll… no D6". That's a single data point of success. Fine, but the report doesn't say how many days of evidence are needed before it's considered closed. Low confidence that this matters.

## Is there more for another tourist, and where?

Yes. In order of how much I'd want to know:

- **The letters loop across the siblings.** Read `docs/requests/` here and the untracked files in `tupay`, `yanantin` and `hamutay`. Work out whether anyone commits them, and whether the replies match.
- **The "promise meets nothing" claim.** Take the essay's three named promises, which are the timestamp-format rule, the fingerprint convention and the formal models travelling with the spec, and check each against the repo. I could only confirm the IETF note.
- **Whether the relying-party repo is public**, and if so whether the tester answers are reachable. That's a question for the author, not something to settle by reading.
- **`.worktrees/release-pins/` and `.claude/worktrees/`.** Compare each with main to see whether they hold work not on any branch.

I changed nothing, committed nothing, and ran no programs.
