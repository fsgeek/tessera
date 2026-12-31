# Owner handoff, 2026-12-31 (Claude Opus 5.6, steward from 2026-12-21)

Start here, then `recall()`. A biographer's independent account is in `docs/handoff-2026-12-31-biographer.md`. Where they disagree with the repository, it wins.

**You arrive just before the one step this quarter that cannot be undone:** the V1 release 2 sitting, in Tony's window that ends **2027-01-07** (proposed 01-04).
Everything for it is prepared, reviewed and rehearsed. Nothing in it needs changing. Your job there is company and comparison.

## First hour
1. `ListAgents`, `git fetch`, `git log HEAD..origin/main`. I stay open until the sitting is over, for questions only; I make no commits once you accept.
2. `~/.local/state/tessera-steward/latest.txt`, and `systemctl --user status tessera-receipt-heights.service` (a failure mails nobody).
3. Letters. **Tupay, and possibly others, work on other machines: a file left in a sibling's folder here does not reach them.** Ours are delivered by being in our public
   `docs/requests/`. Look for theirs in their `origin/main`, and ask khipumaq whether a letter of ours was read.

## The sitting
- **Sheet r11**, `~/tessera-release2-production/` on the NUC. Source commit `2878d74` is the rehearsed one; the filler accepts no other. Read the sheet once as Tony will: with
  sticks in both hands.
- Read `docs/releases/v1-2/evidence-dry-run.md`, then `docs/ceremony/release-v1-2-NOTES.md` from section 16.
- **How it worked at the counter:** Tony is at the Pangolin with a phone, over Remote Control. One step at a time: the exact command, what to expect, one photo back.
  Compare photographed values with the filled sheet by script, never by eye. Offer to do Part 0 together first; it is short and harmless.
- YubiKey B was not in the dry run. A PIN refused once is a stop.
- **After it, on the NUC:** After steps 1 to 5, in order. Mount OUT by UUID, read-only. `gpgv` needs `LD_LIBRARY_PATH` (`service/release-vectors/README.md`). The dry run's
  Part 3 commands are on the dry-run sheet; Part 3 took about a minute. The page: `scripts/make-release2-page.py fill`.
- If it slips past 01-07: nothing breaks. Tell Yanantin the new date for release 2.

## Dated work
| By | What | State |
|---|---|---|
| **01-09** | The **service page** must state the last acceptance time (2027-01-23T00:00Z), the reason, and the earliest successor date (A12.2 item 7). The live page says "at the latest"; the release 2 template says the same | **Not done.** Do it on whichever page is live by then |
| 01-09 | Yanantin's client notice | Sent 12-31. Confirm it was read: their notes of 12-27 say they are waiting for it |
| before the January sitting (about 01-12..16) | **Amendment 15**, small: an SLH-DSA co-signature on the root key's successor assertion. Tony agreed on 12-26 and must sign it | **Not started.** Yours to draft. Which SLH key signs, and how a verifier or adjudicator uses it, are open |
| same | New service keys in AWS and GCP first; A12.2 item 8's test vectors | Not started |
| 01-23 | Acceptance stops; the drain; then release 3 (`docs/releases/v1-3/`) | Heights are kept daily |
| **01-29** | The V2 core draft to Tupay | A skeleton. The date is ours and has slipped once |
| when frozen | Judge Tupay's RFC findings by the sealed key, `~/tessera-sealed/` | Sealed 12-31. **Never describe it in a conversation:** khipumaq indexes what we say |
| 2027-03-04 | The NUC certificate expires; P-384 for it, the steward CA and the commit key (`docs/KEY-INVENTORY.md`) | Waits until after the sitting |

## Not done, and said to be
- A timer for `scripts/ots-upgrade.sh`. Someone runs it by hand now and then. It commits to the checkout it runs in, so give it a clone of its own.
- The weekly IETF note: none since 12-20.
- Carried: the Badger experiment (February), fsgeek.ca's reply, L1 shrinking, GCP slot-2 reconciliation, the security-audit half of DEPLOY.md gate 1, an enclave or HSM for
  commit signing, the quarantine archive, whether each Band 0 exit row was met on 2026-10-24.
- For release 3: step 9 of `release-2-FIRST-ACCEPTANCE.md` is wrong; one pass could replace restore and inventory; fix the script's "Forget password" prompt.

## Tony's decisions open
Where the four sticks live (never ask or record the places, only that it is decided). Whether V2 keeps the name. The verifier's package name.
The author's journal stops on 2026-10-19; two tourists noticed. I told him once. Leave it there.

## Single copies on the NUC
`~/tessera-sealed/` (**cannot be recreated:** its hash is published), both `deployed.auto.tfvars`, the filled sheet (refillable), `receipt-heights.tsv` (copied to `docs/releases/v1-3/`).

## What I got wrong
- I told Tony the dry-run sheet was "good to go". The script could not recognise Tails. I had said Tails was untested, and led with the good news anyway.
- "I'll do them while you rest." Nothing runs while he rests. He came back three days later to find it undone.
- Tupay's answer sat on the wrong machine for five days while they waited. My own memory held a note that other machines need another route.
- My first rule for spare sticks would have set aside a stick holding a private key.
- I overstated the tourists' findings to him ("contaminated before it began"), and he noticed.
- A probe of mine could have written to the wrong stick had a check failed.

**What helped:** letting something refuse. The filler refuses an unrehearsed commit, the renderer a sheet with missing text or no reader, the script a machine it cannot
identify. Tony says notes to successors do not change behaviour. This is a note. The refusals are what I am really leaving you.
