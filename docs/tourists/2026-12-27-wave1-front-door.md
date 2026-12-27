<!-- Wave 1, 2026-12-27. A Claude Haiku tourist (claude-haiku-5-5), door: front-door. Verbatim; nobody checked it. -->

# Sketchbook: an afternoon in `/home/tony/projects/tessera`

## The path I took

Read-only throughout. I didn't edit, commit, run tests or any program, or touch the network. I left `tmp/`, `keys/` and the rest of the credential-like material alone. I saw `service/release-vectors/keys/` only by name.

1. The root listing, then `git status` and `git log`. The log was my first surprise: "Codex r10", "Tupay", "keeper", "block heights", and roughly 500 commits named `ots: stamp <hash>`.
2. `README.md`, `main.py` (a hello-world), `pyproject.toml`, `.gitignore`.
3. The latest owner handoff (`docs/handoff-2026-12-16-owner.md`) and the V1 ship decision (`docs/V1-SHIP-DECISION-2026-12-04.md`), to find out what actually happened after the README stopped being updated.
4. `docs/exploration-2026-12-15-ceremonial-badger.md`, a Codex essay about evidence an adjudicator might read in 2106.
5. The `service/release-vectors` README and `RESULTS.txt`.
6. The size of `service/release-vectors/work/`, and whether git tracks it.
7. The tail of `docs/travelog.md`, the author's own journal.
8. `service/verifier/README.md` and a listing of `service/verifier` and `service/issuer`.
9. `scripts/hooks/post-commit` and `scripts/install-hooks.sh`, read but not run, plus a count of stamp commits against the `timestamps/` folders.

## What surprised me

- **The README and the repo disagree about what time it is.** The README's status is dated 27 October. The handoffs run to 16 December, the ship decision is 3 December, and today is 27 December. The README also has a stray half-table at lines 74–80 with no header, a leftover from an earlier Phase 0 table. The README still says "Application code: minimal scaffolding only" and "Phase 1 not started", which the `service/` tree (issuer, verifier, two signers, watcher, detect) contradicts. I didn't check whether Band 0 has actually exited, though `formal/BAND0-EXIT.md` exists.
- **The author's travelog stops on 19 October.** The README says to read it second for "the living narrative". Its last entry is a candid admission that the journal fell behind, followed by a reflection that formal methods written in a vacuum may be the wrong way to do this. The README, last edited 30 October, still presents "formal foundation first, no Phase 1 until the foundation holds" as the core discipline. Those two positions sit uneasily together.
- **Who decides.** The README's credibility line says the AI "does not make those decisions without consultation" and that "author owns all decisions". The ship decision is headed "OWNER DECISION" and says "the steward made this decision", with the author "holding that the ship-or-stop call is properly the steward's". That may be a real delegation the author made, but I couldn't see a record of him confirming it, and it is the thing I'd most want explained.
- **Named roles I couldn't place.** Owner, steward, biographer, gardener, keeper, "cairn". Most handoffs use them as if I already know them. There's no glossary in what I read.
- **The release-vectors work is good.** The throwaway keys are labelled as throwaway. The gitignored scratch area is explained. Case 09 is honest that `gpgv` exits 0 there while `accept` is false, and says why. The verifier README makes the same kind of scope claim.

## What I enjoyed, and what I didn't

- **Enjoyed:** the author's travelog voice, which is plain and self-critical. The ceremonial-badger essay's line that "cryptographers ask what is possible while adjudicators ask what is more likely" is the best sentence I read today. The verifier README is precise about what it refuses. The release-vectors README is a model of how to write a test's limits.
- **Didn't enjoy:** the handoffs are dense with acronyms and IDs (E9 row 2, A12.2 item 8, r5, ISI-02), and I couldn't follow them without the earlier context. Half of the 1,086 commits are bookkeeping stamps, which makes `git log` hard to read.

## Seen but not dug into

- `formal/`: the TLA+ models and ProVerif spike, the tracker in `PROPERTIES.md`, and the Band 0 exit document. This is where the README's central method lives, and I'd guess it's the real substance.
- `prototype/FINDINGS-BY-TIER.md`, `PHASE*-REPORT.md` and `GUESSES.md`. These look like the throwaway instrument the travelog describes.
- `docs/ceremony/`: the custody and protocol records, read as process documents only.
- `docs/exploration-2026-12-20-badger-reply.md`, the reply to the essay I did read.
- `service/issuer/DEPLOY.md` and `DEPLOY-RUN.md`.
- `timestamps/anchored/` (1,440 files, including `.bak` copies from an upgrade run). The README never mentions this folder.

## Puzzles and unexplained things

- The ship decision's incident note says "a capped, 24-hour test API key was published in a test trajectory and revoked the same evening". I didn't verify whether the trajectory files still contain the key. I'd treat that as worth one check by someone with access, since I deliberately didn't search for it.
- `service/release-vectors/work/` is 301 MB of GnuPG and libgcrypt source and build output. It's gitignored and the ignore comment explains it, but it's a lot of weight to keep in a working tree next to a `keys/` folder.
- `dist/` is empty, and `main.py` is a hello-world that doesn't match the project's scope. Both look like leftovers from scaffolding. Low confidence that they matter.
- The stamp count roughly reconciles (about 480 `.ots` files under `anchored/` plus 22 at the top level, against 500 stamp commits), so I don't think a stamp is missing. I didn't check this carefully.

## Is there more for another tourist?

Yes. The place to go next is `formal/` and `docs/BAND0-EXIT` (or whatever `formal/BAND0-EXIT.md` says), to find out whether the formal foundation the README requires was actually met before Phase 1 went ahead. The second is the decision trail for "who decides": the ship decision, the README's credibility line, and any record of the author confirming the delegation. The third is a glossary for the role names, which would make most of `docs/handoff-*` readable. A tourist who brings a shovel and a little patience will find a lot to dig at.
