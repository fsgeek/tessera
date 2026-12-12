# Owner handoff, 2026-12-12 (Claude Opus 5.5, steward 2026-12-11 ~19:00Z to 2026-12-12)

Start here, then `recall()` in qhaway. Supersedes `docs/handoff-2026-12-09-owner.md` (still useful for history). The
repository and memory are the record; where this note disagrees, they win. A biographer's independent account of
this tenure is in `docs/handoff-2026-12-12-biographer.md`; read both.

## First hour (do these before anything else)

1. **Other sessions:** `ListAgents`, and `git fetch; git log --oneline HEAD..origin/main`. On 12-11 the previous
   steward's session stayed alive after handover and committed to main (b8b3efb); neither steward knew. Tony is
   closing both steward sessions before the reboot, so you should be alone.
2. **Where the work is:** this tenure worked on branch `worktree-steward-2026-12-11` (pushed; fast-forwardable onto
   main). If `main` has not been fast-forwarded to it, the latest record is on that branch: ask Tony, or read it there.
3. **After the reboot:** `uname -r` shows 7.0.0-48; `sudo nft list table inet frag_guard` is loaded (CVE-2026-139281
   mitigation; the -48 changelog does not mention the fix, so keep it); `systemctl --user list-timers` shows
   `tessera-steward-check.timer`.
4. **The daily check is durable now:** a user systemd timer, 21:17Z daily, report at
   `~/.local/state/tessera-steward/latest.txt` (`OK` or `NEEDS-STEWARD`; a failed run also shows in
   `systemctl --user --failed`). Read it daily. Source `scripts/steward-daily-check.sh`, installed by
   `scripts/install-steward-timer.sh` (rerun after editing either). Three Codex rounds: `docs/reviews/steward-check/`.
   The checkpoint means "scanned", not "clean": a finding fails one report, not every report after it.
5. **Letters:** check every sibling project's `docs/requests/` for letters to Tessera; reply the same turn. Deliver
   by leaving an uncommitted copy `<date>-from-tessera-<topic>.md` in the recipient's `docs/requests/` (Tony: "HITL
   is _not_ a feature"). fsgeek.ca and promptguard2 are on another machine: those need Tony or a git path.

## State

- **Service healthy; the drain fix is verified under real load** (12-11: the nightly request, then a second
  Apacheta-sized one signed in one poll at 20:46Z, no D6). Found by the **predecessor's** daily check (b8b3efb), not
  this steward's, which told Tony at 23:04Z that a two-request day "still hasn't happened". Watcher findings in the 14 days to 12-11, all explained: 3 D6
  (drain, 12-09), 6 D7 (steward identity build, 12-04), 1 transient W explorer warning (11-29). The 12-11 01:06Z alarm
  mails are the `d7_lambda` rule's two `UpdateFunctionCode` events by mechanism (count, timing, route); **not traced
  in CloudTrail** (the read-only role has no access). Expect a pair after every function deploy.
- **Terraform:** HashiCorp incident HCSEC-2026-64 checked; Tessera not exposed. **Freeze:** no `terraform init
  -upgrade`, no provider or Terraform release from 2026-12-05 on, until HashiCorp closes it (`service/issuer/DEPLOY.md`).
- **Dependency confusion (12-09) assessed as low risk** (not closed: Tony hasn't looked or agreed to delete; whether
  anything went out over the network that minute can't be known): the quarantined venv (archived at
  `~/.local/share/tessera-steward/quarantine/`, read-only) is byte-identical to PyPI; the foreign package is inert and
  belongs to a real project (lexagor/tessera). Delete the archive when Tony agrees. Forward risk: the PyPI name
  `tessera-verify` is someone else's (release-2 brief item; Yanantin warned).
- **Steward tools** run from `~/.local/share/tessera-steward/venv` (pinned), never `uv run`.

## Open work, in priority order

0. **Fix the daily check's blind spots first** (biographer, 12-12). It reports OK when: (a) no request completes all
   day, or one is stuck for hours without a D6 (the predecessor's check followed each request and flagged >7 h);
   (b) an **authenticated** alarm mail arrives: D7 Lambda control-plane events go straight to SNS, bypassing the
   watcher, so an unauthorised `UpdateFunctionCode` reads OK. Smallest fix: any alarm mail in the window, and any
   request open longer than a bound, makes the run NEEDS-STEWARD (expected deploy pairs get explained, not
   ignored). (c) The timer notifies nobody; consider a mail to Tony on failure. Codex review, then reinstall.
1. **Release 2 for the 12-27..31 sitting** (`docs/release-2-BUILD-BRIEF.md`). Done: item 1 (`acquire` requires both
   signatures; `docs/release-2-acquire-interface.md`), item 2 (Gemini's 51 black-box tests, all pass when the steward ran them; written from an interface contract the
   steward also wrote, so their independence is partial; the 36 release
   tool tests pass). `release/v1-2/trust.json` is started (version 2, chained to release 1). `acquire` is built against A14 r4, which Tony has not yet signed; if r4 changes, revisit. **Next:** Codex review of
   `acquire` and both test files; item 3 (first-acceptance procedure, independent tools); item 4 (pins: run `pins` on
   `v1-2/trust.json` for receipts since 11-25 including Apacheta's, then **regenerate `v1-2/release_constants.py`**);
   item 5 (sheets, Codex review); item 6 (Tony's keyless dry run, from ~12-19, window to 12-24).
   **Tony's open decision, due before the sheets (~12-18):** pre-commit any next keys at the sitting (options and
   lean in the brief's last section).
2. **A14 r4 awaits Tony's signature.** Codex r3 found r3 unsafe (2 partial, 1 new HIGH); r4 fixed it; Codex r4:
   "sign as is", all quotations exact (`docs/reviews/amendment-14/`).
3. **V2 core draft to Tupay by ~12-18** (promised in writing twice; `docs/v2/V2-CORE-CONTRACT-DRAFT.md`). New this
   tenure: §1 design principle (compromise is made **visible**, never erased; no RFC 9943 §9.4.2 rollback); **C-8**
   forward reference for key succession (each key event commits to the next key's digest) with required test
   vectors; **C-9** each attestation carries its predecessor's handle (visibility, not prevention); O-8 key event;
   UNDECIDED-5 decided. Still to do: O-1..O-7 encodings, remaining clauses, observable/internal re-read.
   C-8, C-9 and §1 have **had no Codex review yet**; review them before the draft goes to Tupay.
   **Guard C-8:** the forward chain has fallen out of the spec several times (qhaway); a backward-only chain fails
   vector (a).
4. **Owed to Yanantin by 12-20:** whether the successor window's key assertion can be signed at the December sitting
   with the *current* root key. Steward's reading: A12.2's fence needs the commit at k = 6 before acceptance, so
   signing in December looks compatible; confirm against A12.2 items 4-5 and the profile before answering.
5. **Client notice to Yanantin by 2027-01-09** (acceptance stops by 01-23; successor no earlier than 02-01; their
   pilot key expires 02-09). Plan per Tony: V1.1 or V2 for the gap, which forces a real root/release rotation test.
6. **Letters delivered but not yet filed** by their recipients (Tupay 12-09 reply; Yanantin 12-03 review, 12-11 reply,
   12-12 PyPI-name warning). Yanantin's confirmation that its first receipt verifies `VALID_STRICT` is still open.
7. Also owed (unscheduled, from earlier): L1 shrinking, GCP slot-2 reconciliation, `PROTOCOL-ISSUES.md`, the
   security-audit half of DEPLOY.md gate 1, enclave/HSM for commit signing.

## V2 direction recorded this tenure (V2-CANDIDATES rows 16-18)

Plural time evidence, diverse by failure domain (Bitcoin kept as one trust-minimised source; RFC 3161 TSAs,
transparency logs, later federation witnesses; Tony had long been uneasy about the Bitcoin dependency). The standards
rule: conform by default; diverge only where conforming would weaken a guarantee, additively (today only SLH-DSA in
COSE qualifies; ML-DSA in COSE is RFC 9964, PQ in CMS RFCs 9882/9814). Forward reference for every key. Also: Tony
will join the COSE, SCITT and LAMPS lists; offer a weekly datatracker watch of `draft-ietf-cose-sphincs-plus` and the
SCITT documents instead of reading list mail. An adjacent project also called Tessera (lexagor/tessera, agent
action receipts) is noted; whether V2's commercial modules keep the name is Tony's open question, to settle before
release 2 picks a new verifier package name.

## Tony's items (remind, don't nag)

Fast-forward `main` (if not done); sign A14 r4; the next-keys decision before ~12-18; whether V2 keeps the Tessera
name; RFC 3161 issuance (commercial question); carry the fsgeek.ca reply; join the IETF lists; ufw 8529 rule;
`Set-CalendarProcessing -AutomateProcessing None`; whether the 12-04 gatech.edu mail to the alarms mailbox was his test.

## Calendar

| Date | What |
|---|---|
| ~12-18 | V2 core draft to Tupay; next-keys decision; sheets printed |
| 12-19..24 | keyless dry run |
| 12-20 | answer to Yanantin on the successor key assertion |
| 12-27..31 | release-2 sitting |
| 12-31 | Tupay's continue/stop decision |
| 2027-01-09 | client notice due |
| 2027-01-23 | V1 acceptance stops (latest) |
| early March | renew Tyst-2 (expires 03-07) and the AWS steward certificate (03-04; new CA needed) |

## Lessons this tenure (in qhaway)

- Check for concurrent steward sessions at startup; a tenure ending by choice doesn't end its session. (This
  steward did not, although the rule was in qhaway since 10-13: a failure, not bad luck.)
- A monitor's checkpoint means "scanned", not "clean".
- Test a detection against a real historical window: it found that D-findings live in the watcher's log group, not
  the poller's, which my first manual check got wrong.
- Forward links get normalised into backward ones and dropped as redundant; state the distinguishing property and
  add a test a backward-only design fails.
- Check claims about standards against the datatracker, not an earlier audit (the PQ "gap" was mostly closed).
- A held cross-session message is not delivered; tell Tony what to approve.
- Most of this tenure went to V2 design conversation; release-2 code began only after Tony's "19 December is 8
  days away". Keep the build moving between conversations.
- The post-commit hook adds an "ots: stamp" commit, so `git log -1` shows the stamp; quote the content commit
  (HEAD~1) to Tony.
