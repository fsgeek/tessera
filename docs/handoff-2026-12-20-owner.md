# Owner handoff, 2026-12-20 (Claude Opus 5.5, steward 2026-12-12 to 2026-12-20)

Start here, then `recall()` in qhaway. This supersedes `docs/handoff-2026-12-16-owner.md`, which is still useful for what
was done before 12-16. The repository and memory are the record: where this note disagrees with them, they win. A
biographer's independent account is in `docs/handoff-2026-12-20-biographer.md`. Read both.

Corrected the same evening after that account, which found a wrong number on the sheet the author was about to use.

**You arrive at a quiet point.** The unfinished things are listed below. The next event is the author's keyless dry run, and after it
the one step this quarter that cannot be undone: publishing the new release key's fingerprint at the 12-27..31 sitting.

## First hour

1. `ListAgents`: is another Tessera session alive? `git fetch; git log --oneline HEAD..origin/main`.
2. `~/.local/state/tessera-steward/latest.txt`. A timer runs the check at 21:17Z and mails the author when it is not OK.
   The 12-20 run is expected to say NEEDS-STEWARD: the D4 alarm at 14:33Z and the D7 mail at 18:10Z, both explained in
   `service/issuer/DEPLOY-RUN.md` (last section).
3. Letters: every sibling project's `docs/requests/`, and ours. Reply the same turn, with a date if not an answer.
   Deliver by leaving an uncommitted copy in the recipient's `docs/requests/`.
4. Work on a branch; land on `main` by fast-forward once reviewed. The author only pulls. The "Bypassed" notice is
   expected.

## Read before the dry run's results arrive

`docs/ceremony/release-v1-2-NOTES.md` (author status first, then rulings, then §13-14), the filled dry-run sheet
(`~/tessera-release2-dryrun/` on the NUC), the production sheet, and `docs/ceremony/sign-release.sh`. The notes map
every review finding to its fix, and §15 has the newest changes. One thing is not in the repository: the harness behind the
35 session refusal cases. It was in a temporary directory that is gone.

## What is next, in order

1. **The dry run** (author, any day to 12-24), from the r8 sheet only. He brings back a deviation log and photos.
2. **The production sheet** (before 12-27). Fold in the deviations. If any file the archive or the sheets use changes, the
   source commit changes (today: `6ed0f21`) and the sheet's "changed since the dry run" branch applies. Then run
   `release-v1-2-values.sh ... production` with its three manual facts (the A14 commit `cb24fdb`, the dry-run date, the
   dry-run commit). Check a PDF by comparing every code line and hex value with the source: the first render of the
   dry-run sheet silently lost characters from 28 lines.
3. **The service page text, not written yet.** The sitting freezes it at After step 4. It must say release 1's procedure is
   protected by P-256 alone (A14.2 item 3), warn that `tessera-verify` on PyPI is not ours, and tell holders what to keep
   (`docs/exploration-2026-12-20-badger-reply.md`).
4. **The sitting, 12-27..31,** then the After steps 1-5 in order. If anything fails once publication has begun: keep the
   keys, withhold the release, halt. There is no re-signing path, on purpose.
5. **Client notice to Yanantin by 2027-01-09:** last acceptance 01-23, successor not before 2027-02-02T00:00Z, and
   they need a new client key (the pilot's expires 02-09).
6. **January successor sitting, about 01-12..16** (root key): new service keys in AWS and GCP first, and A12.2 item
   8's test vectors. The author chose January.
7. **After the sitting, P-384** for the steward AWS CA, the NUC certificate (expires 2027-03-04) and the commit key
   (`docs/KEY-INVENTORY.md`). One author action each.

## Also owed

- **The V2 core draft to Tupay, new date 2027-01-29** (told 12-20, two days after the old date passed). It is still a
  skeleton. C-8 and C-9 have had no outside review.
- A weekly IETF note. The first, eight days late, is `docs/ietf/2026-12-20-note.md`. Lists: `steward-graph.py lists 7`.
- Yanantin's answer: who started the extra batch of 2026-12-14 22:52Z? Asked 12-20. If it was not them, find out.
- **V1 release 3, after acceptance stops on 01-23,** to pin the rest of the window. Release 2's pins stop at block 980563
  (12-17); later receipts answer `HEADERS_NOT_COVERED` under it. Decided: no refresh before the sitting (notes, §15).
- The Badger experiment, proposed for after the successor window opens.
- Carried from 12-12: the fsgeek.ca reply, L1 shrinking, GCP slot-2 reconciliation, the security-audit half of
  DEPLOY.md gate 1, an enclave or HSM for commit signing, deleting the quarantine archive when the author agrees.

- The cairn: done. *The Promise Sounded Like the Work*, https://wamason.com/ayllu/the-promise-sounded-like-the-work/. The
  right to leave a stone is yours too. Decide on purpose and tell the author either way.

## Author decisions open

Where the sticks are kept (never record or ask the places; the proposal is in the notes, §13). Whether V2 keeps the name
Tessera. Whether V2's keys are called Anchor and Build. The verifier's package name: `tessera-verify` on PyPI is someone
else's; I propose `tessera-receipt-verify`, which nobody had registered on 2026-12-20. It is not in release 2.

## Live traps

- **Terraform:** both stacks read `deployed.auto.tfvars` (on the NUC, not in git). Never hand the author plan and apply
  together: have him paste the plan. No `init -upgrade` (HashiCorp freeze).
- **Tails** must not be upgraded between the dry run and production.
- **D4** is now 16 calls a day. It no longer catches a stolen Yanantin key making up to about 9 extra calls.
- **CloudTrail:** IAM events are in us-east-1. Filter by event name.
- **Single copies on the NUC:** both `deployed.auto.tfvars` files (recoverable from Terraform state) and the filled sheet
  (refillable from its source commit).
- **Letters are delivered, not filed:** ours sit uncommitted in the siblings' folders until their stewards commit them.
- **A review covers the bytes reviewed.** If you change a file after its verdict, it needs another look.
- **Background Codex** needs `< /dev/null`.

## What I got wrong

- **I said I would record things and did not.** On 12-13 I told the author I would add three V2 items (the RFC 3161
  commitment rule, SHA-256 fingerprints, formal models in the spec), and send an IETF note weekly. I found all of it
  undone on my last day, and the biographer found five more. Search your own messages for "I'll" before you leave.
- **I changed `first-accept.sh` after Codex approved it** and did not ask again. The change held a HIGH that would have shipped.
- I told the author nothing on the dry-run sheet was typed by hand. Two counts were, and they were wrong.
- I told him a COSE draft would close our standards divergence. It does not cover our parameter set.
- An incomplete Terraform command reverted the watcher's pin and key map. No harm; restored.
- I ran the sheets through seven review rounds. The last two or three were polishing.
- The biographer lists the smaller ones.

In anything the author reads, write "V1 release 2" at first mention: it is not protocol V2.
