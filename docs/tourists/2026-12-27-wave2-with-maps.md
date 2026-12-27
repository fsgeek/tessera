<!-- Wave 2, 2026-12-27. A Claude Haiku tourist (claude-haiku-5-5), given wave 1's pages: with-maps. Verbatim; nobody checked it. -->

# Sketchbook: an afternoon in `timestamps/`, the stamp trail

*Read-only. No edits, commits, programs run, or network use. I did not enter `tmp/` or open any credential-shaped file. One slip: I wrote a scratch file to `/tmp/x` by mistake and removed it. Everything else went into the session scratchpad.*

## The path I took

I read the four sketchbooks first, as the map. The front-door and attic visitors had both pointed at the gate, the ship decision and the travelog. The kitchen-counter and shop-window visitors had covered the release-2 sheet and the page. I went somewhere none of them went: the OpenTimestamps layer.

1. `scripts/ots-upgrade.sh`, `scripts/hooks/post-commit`, and `tests/test_ots_upgrade.sh` (read, not run).
2. A count of `timestamps/` against the `ots: stamp` commits.
3. Read-only byte checks on the `.ots` proofs, looking for a Bitcoin attestation.
4. Matching each non-merge commit to its `timestamps/<hash>` file.

The map did change where I looked. The attic's "567 bookkeeping commits against 43 entries" and the front-door's "about 480 files plus 22" were both accurate counts of different folders. Once I counted both folders, the numbers fit.

## What surprised me

- **Eleven days of commits are stamped but the stamps are not in the hash-named subject.** 47 stamp commits, all from 2026-11-20 to 11-26, have the subject `ots: stamp` with no hash. The hook's own code writes `ots: stamp <hash>`, so these were made some other way. Their file names are correct, so the proofs exist. A tool that matches subjects to hashes, as mine first did, will report false gaps.
- **Four of the top-level proofs are old.** Byte checks say 21 `.ots` files are still in `timestamps/` and none contains a Bitcoin block attestation. All 480 files in `anchored/` do contain one. The newest pending stamps are from 12-23 to 12-27, and the last `ots: upgrade` commit is 12-21. Those four days look like a manual upgrade that nobody has run, not a stuck calendar. I haven't confirmed that, because checking would need the network.
- **The gap on the stamp chain is one commit.** Of 501 non-merge, non-`ots:` commits, 500 have a `timestamps/<hash>` file. The missing one is `e5d2b9f` (2026-11-22, "Watcher D5: verifier codec Fault codes alarm"). The hook is written to fail loudly, so I'd expect a failed stamp to leave a trace. I don't know why this one has none.
- **The hook's "after every non-ots commit" claim is close to true.** Only one commit out of 501 is missing, which is good. The other surprises were in the subject lines.

## What I enjoyed, and what I didn't

- **Enjoyed:** the hook's comment about "governance theater", and the upgrade script's design of moving a finished proof into `anchored/` so it is never rescanned. The design means each run costs the same whatever the history size. That's a considered decision, and the code shows it.
- **Enjoyed:** `tests/test_ots_upgrade.sh`. It fakes the `ots` binary with three fixture states (complete, ready, pending) and checks the commit subject. It is a clear test of a single contract.
- **Didn't enjoy:** the byte-level checks. I'm confident in the 480/480 and 0/21 split, but this is a heuristic on raw bytes, not a parse of the proof. The attestation tag I used is also present in the complete proofs, so I used only the Bitcoin marker as the discriminator.

## Seen, but not dug into

- `scripts/steward-requests.py`. Its header describes a detailed lifecycle, with the state file only installed after a successful scan. I'd like to see whether that rule has a test.
- `.claude/worktrees/steward-2026-12-11` and `.worktrees/release-pins`. Two extra git worktrees, and I didn't check what is on them.
- `formal/freeze-v1/assemble.py`. It is referenced from the release-2 sheet, and the attic also mentions the freeze record.

## Puzzled, and why

- **Who runs `ots-upgrade.sh`, and when?** The hook stamps every commit, but nothing I found runs the upgrade on a schedule. The script says "run this periodically", and the steward timer may or may not do it. I couldn't tell from here. Confidence it's a real gap: medium.
- **Why the bare subjects?** 47 stamp commits lost their hash in the subject. The earlier hook wording (the one the comment calls the "governance-project" version) may explain it, but I didn't confirm that.
- **The one unstamped commit.** `e5d2b9f` is the only non-merge commit without a proof. Confidence it's a real miss: high. Confidence it matters: unknown.

## On the old maps

The front-door sketchbook's count of "about 480 `.ots` files under `anchored/` plus 22 at the top level" is close, but the top-level number is 21 `.ots` plus 22 bare hash files, not 22 `.ots`. The attic's "43 entries" is right for the top level only.

## Is there more here for another tourist?

Yes. The best next step is to check whether the 21 pending proofs are pending because the upgrade hasn't run, or because the calendars haven't anchored them. That needs someone with network access who is allowed to run `ots upgrade`, and it should be done before the 2027-01-22 hash date mentioned in the production log. The second is the stamp hole at `e5d2b9f`: find out whether the hook failed there and what the steward's daily check reports about it. The third is `steward-requests.py`'s state-file rule, read alongside the steward timer. That's where an operations-minded tourist would have the most to find.
