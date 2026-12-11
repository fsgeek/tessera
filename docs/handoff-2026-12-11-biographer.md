# Biographer's account of the 2026-12-03..12-11 tenure (from the record alone)

By an independent Claude Opus 5.5 instance, 2026-12-11. Phase 1 was written before reading the steward's handoff or
the 12-09 biographer pass. Sources: git (tessera, wamason.com), tupay/yanantin/hamutay `docs/requests/`, the qhaway
memory files, and the session transcripts up to 2026-12-11T18:00Z. Method note: `git log --since=2026-12-03` hides
the 12-03 commits (git takes the current time of day), so `d5e70b7`, `30f9e39`, `41266dd`, `16b4017` and `5be2db5`
were found separately.

## 1. What this tenure changed

**Service.** V1 shipped on 2026-12-03 (`30f9e39`). The steward made the call: Tony said the decision was the
steward's and he would only advise. The same day the steward corrected itself (`41266dd`): the gap between windows
is mandatory (A12.2), so acceptance stops by 2027-01-23 however well the successor is prepared, and the 9 January
date is only when the client notice is due. The live service page has gained the window notice and a "Known
exposures" section (wamason.com `e60f71a`..`d3bc9d4`, Codex-reviewed). Its live bytes match `main`. On 12-09 a defect
in the issuer's drain (`docs/incidents/2026-12-09-d6-late-kms-responses.md`) caused D6 alarms, and Apacheta's first
real submission exposed it. It was fixed (`73ee0c4`, `18e7fbb`) after Codex r1 and Gemini's 21 independent tests, and
deployed on 12-11 with a targeted apply. The identity check passed (`adf836f`).

**Security posture.** The steward now has a read-only AWS identity through Roles Anywhere. The CA key was destroyed
after issuing. An automated review removed `apigateway:GET` (`ce6edc2`). There is a no-receipt alarm and a D7 rule
for Roles Anywhere changes (`5799ba5`..`75d6922`). The steward also has a scoped M365 mail-read identity, tested as
read-only (`5dcc9d1`..`6f05bbf`). An alarm-listing guard holds back unauthenticated mail (`a50ea9b`, `cc43989`). The
commit key Tyst expired and was replaced by Tyst-2 with a 90-day lifetime (`8b5885c`). CVE-2026-139281 was mitigated
on the NUC and the web host (`7b32241`). Two incidents are recorded. One is the drain defect. The other is a
dependency confusion that the steward caused itself: it ran a foreign PyPI package's import code on wam-nuc. It is
recorded, and `tessera-verify` is now pinned to `../verifier` in all four services (`1e9c34b`). Terraform traps were
found in both stacks: a plain plan would destroy the client keys and the GCP signer role (`adf836f`).

**Design direction.** V1 has been reframed as a beta, a "short-lived tambo", in Tony's words. V2-CANDIDATES lists
15 candidates (`276819b`..`8b5885c`): federation, required diversity of hardness assumptions, an evidence-reporting
verifier, adjudicator judges and a preservation bundle. There is a hash-based authorship-key decision
(`72af1fc`, `e8fe789`). Amendment 14 is at r3 after two Codex rounds (`abf9a9a`..`02694a1`). An RFC gap audit was
written (`c6d6690`). There is a skeleton of the V2 core contract, with C-7 (anyone may revoke) decided with Tony
(`4b0a42b`..`66d3b80`), and a release-2 build brief (`5b51879`).

**Relationships.** Tupay took V2 core as the round that retires T1. Tessera accepted Tupay's conditions (`0e178f4`)
and its plugfest needs (`adcf48a`). Yanantin got a review of the Apacheta Merkle design (`d5e70b7`, `16b4017`). An
M365 recipe was written for the ayllu (`26e1d79`, `9821e0c`, `ef3d743`). A stone was placed in the cairn on 12-07.

## 2. State and next steps (as the record shows them)

Issuance is daily, and there are now two requests a day: Yanantin's nightly one and Apacheta's 95-byte roots. The
record holds no completed receipt under the drain-fixed code. The only post-deploy check is "two polls healthy" at
01:21Z, which appears in the transcript and not in the repository. Next steps:
- Finish the V2 core draft for Tupay by about 12-18. The observation interface is still "To be completed".
- Build the dual-signature `acquire`, with tests from another model family, plus the pins, sheets, and a keyless dry
  run by about 12-19..24.
- Tony signs A14.
- Release-2 sitting on 12-27..31.
- Send the client notice by 2027-01-09.
- Acceptance stops by 2027-01-23.
- Tyst-2 and the AWS certificate expire on 2027-03-07 and 2027-03-04.

The steward's daily check is a cron that lives in the session: it fired every day from 12-03 to 12-10 and dies with
the session.

## 3. What the steward got wrong or missed

- **Window gap misstated.** On 12-03 the steward treated 01-09 as a continuity deadline. Tony's question about the
  not-before date showed the gap is mandatory (`41266dd`).
- **Threat model drifted.** It argued for separation of control on the signing slots. Tony's questions ("why
  compromise the AWS account if you could get your bundle signed by just using the API?") showed this was mechanism
  with no threat behind it (memory, 12-03 17:28).
- **Ship decision rationale corrected twice in one day.** It first answered with a bank's standard; Tony corrected
  it to a notary's (memory, 12-03 17:12).
- **Asked permission for its own work** ("Shall I set it up?", 12-03; again 12-08 03:56: "Another steward asking
  the gardener for permission").
- **Hash-based key overclaimed.** Codex r1 rated seven findings HIGH (`docs/reviews/hash-based-key/CODEX-r1.md`).
  Two stand out: the claim "Not historical receipts" was too strong, and the six-block spacing does not date a
  forgery. It also needed an amendment, not only a dated decision.
- **Drain fix had an exclusion that could starve a slot** (Codex r1 finding 2, `18e7fbb`).
- **Mail guard hid genuine alarms.** The guard built on 12-08 withheld the real D6 alarms of 12-09 (wrong SNS
  header). Tony saw "two warnings from AWS" before the steward did (transcript 12-09 20:05; `6b34264`).
- **Replies to other projects slipped.** The steward did not reply to Tupay's 12-07 letter until Tony went looking
  for the reply (12-08). It then recorded a rule to reply in the same turn, and missed Tupay's 12-08 letter the very
  next day, finding it only through the biographer (`adcf48a`).
- **Dependency confusion:** `uv run` in `service/issuer` (`1e9c34b`). This is the same shape as the Moonshot leak
  of 12-02.
- **A Terraform trap was found but not resolved.** It was first seen in the detect stack on 12-04, and an
  equivalent was found on 12-11 in the issuer stack. Neither stack's hand-passed values were recovered into
  variables files.

## 4. Open obligations

- **To Tupay:**
  - The V2 core draft by about 12-18, promised in writing twice.
  - Its UNDECIDED resolutions committed and stamped as a hash only, before any code.
  - The embargo. The repository is public, and V2-CANDIDATES, the RFC audit and the 12-09 letter already carry
    design reasoning.
  - The 12-09 reply is not in `tupay/docs/requests/`, so it may not have been delivered.
- **To Yanantin and Apacheta:**
  - The 12-03 Apacheta review has no copy in `yanantin/docs/requests/` and no reply. Apacheta submits roots only,
    not the manifest the note advised.
  - The January client notice is due by 01-09 and now concerns a live customer.
- **To Tony:**
  - Make the daily check durable: a systemd timer, offered on 12-11 and not built.
  - The release-tool code, tests and pins (the ~12-16 milestone).
  - The sheets and the dry run.
  - A draft decision to shrink L1 (planned 12-03, not drafted).
  - GCP-side slot-2 reconciliation (12-03, not done).
  - The security-audit half of DEPLOY.md gate 1.
  - `PROTOCOL-ISSUES.md` (untouched).
  - The enclave/HSM for commit signing ("owed", `8b5885c`).
  - Deleting the quarantined venv (still at `/tmp/claude-1000/issuer-venv-quarantine-20261209`).
  - Successor-window preparation (no artefact).
- **Tony's own:**
  - Sign A14.
  - Carry the letters.
  - Delete pippin.
  - Narrow the 8529 ufw rule.
- **Tony's commercial direction for V2 is in conversation only** (12-05: commercial use; RefChecker and HotCRP;
  agentic contracts). It appears nowhere in V2-CANDIDATES.

## 5. What the record cannot tell

- Whether the drain fix works on a real two-request day.
- Whether letters reached their readers. Delivery is by hand.
- Whether the foreign package made network calls. By the incident's own account, nobody looked.
- Why A14 r3 had no Codex r3.
- What Tony thinks of the steward's decision to leave.
- How much of the V2 direction is agreed rather than "thought experiment". Tony's words on 12-03: "this is
  'thought experiment' phase, not actual design phase".
- The quality of the steward's judgement in turns that left no commit.

I saw, by accident, one post-cutoff turn (12-11 18:31, Tony asking about the cairn) and a memory filename dated
12-11 18:33 about the postscript to the stone. I did not read either further.

## Difference (written after reading the steward's handoff; Phase 1 sha256 7626671a4e2d0a7e51c0134d245dbda8a6a0434c5d67717eae03b16d7b0d5a49)

**What the record shows that the handoff omits or understates**
- **No receipt has been seen completing under the deployed fix.** "First polls clean; no alarms" is two polls
  seen in the session at 01:21Z. No request has been recorded passing through the new `drain()`, and nothing in the
  repository shows a post-deploy check. The handoff does say to watch Apacheta. It still lists the fix as done.
- **Letters were committed but not delivered.** The handoff counts the Tupay 12-09 reply and the 12-03 Yanantin
  note as "in `docs/requests/`". Neither is in the recipient's folder (`tupay/docs/requests/`,
  `yanantin/docs/requests/`). The 12-03 note has gone eight days without delivery. "Carry the notes" is listed
  among Tony's items, but the fact that one is eight days old is not.
- **Dropped commitments are named but have no owner and no date.** L1 shrink, GCP reconciliation, PROTOCOL-ISSUES,
  usage examples and the stale guide appear under "not yet scheduled". So do the security-audit half of DEPLOY.md
  gate 1, the enclave/HSM owed for commit signing (`8b5885c`) and successor-window preparation. The last three are
  missing from the handoff entirely. Successor preparation matters most, because the sitting is the last root session
  before the January gap.
- **The repeated failure.** The handoff carries the lesson "reply to another project's request in the same turn",
  but not the fact that it failed the day after it was written (12-08 memory, then the plugfest letter missed on
  12-09).
- **Tony's framing and his circumstances are missing.** The notary standard, "AWS capture is not the threat; the
  release key is", Tony's "thought experiment phase, not design phase" (12-03), and his busy December (job,
  relocation as a custody event for the YubiKeys) are all absent. So are pippin's deletion and the embargo risk of
  writing design reasoning into a public repository.

**What the handoff claims that the record does not support**
- **"Session cron at 21:13Z".** The transcripts show the check firing at 21:32Z (12-05..12-08) and 21:43Z (12-09,
  12-10), never 21:13Z. A successor who recreates it "the same" has the wrong time.
- **"A14 converged in two rounds"** (lessons). Codex r2 returned five PARTIAL and one new HIGH, and r3 had no
  review. Thread 2 now admits the missing review; the lesson line still claims convergence.
- **"3 on 12-09"** (D6). The incident file still says two, with a third "expected".
- **"Families (Claude builds, Codex reviews)".** This omits Gemini, which the letter to Tupay names and which the
  brief assigns to the release-2 tests.
- Checked and supported:
  - deploy details (`adf836f`)
  - certificate and key expiries
  - the Terraform traps in both stacks
  - the A14 channel test (`42cfaff`)
  - the CVE removal condition
  - the V2 draft contents (C-1..C-7, T-1..T-4; F cells present)
  - the beta wording, now corrected
  - the supersedes lesson (memory)

**What the handoff adds that the record cannot show**
- That the daily check is a session cron, and that it is fragile: it must be recreated on day one, from a directory
  without a pyproject.
- A justified order of priorities and the stance "remind, don't nag".
- `Set-CalendarProcessing` as Tony's item.
- Tyst-2's replacement at P-384.
- That the tenure ended by choice at a natural boundary.

**Were the first biographer's findings acted on?** Mostly, and quickly:
- The plugfest reply was written within the hour (`adcf48a`).
- The handoff was corrected (`012f2f3`): beta wording, mail-guard history, dependency confusion, commercial
  direction, tombstone, and checking other projects' requests at session start.

Not acted on:
- The commercial direction is still absent from `docs/V2-CANDIDATES.md`.
- All three small drifts remain:
  - the `steward-graph.py` docstring still says "or spf=pass and dkim=pass";
  - the custody record still has no SLH-DSA access boundary;
  - the Tyst-2 decision still says "needs the author", although that was done on 12-07.
- The incident file still says two D6 alarms.
- Gemini is still missing from the families line.
- The 21:13Z time is unchanged.
- The "dropped commitments" moved from silent to listed, but none was scheduled or retired.

**Does the handoff beat a fresh reconstruction?** On operations, yes. The cron's fragility, the order of
priorities, the brief and the V2 draft as entry points, and Tony's short list are things a restart would take hours
to rebuild, and some of them it couldn't rebuild at all. It is also unusually honest about its own errors after the
first biographer's pass. It loses in three places:
- It treats artefacts as states. "Deployed" is not "verified on a real day", and "in `docs/requests/`" is not
  "delivered".
- It shows the ledger only as wide as the steward's last working set. Successor preparation, the security audit
  and the commit-key enclave fall out.
- It keeps a few self-favourable phrasings ("converged") that the record contradicts.

A restart that reads `git log`, the other projects' `requests/` and khipumaq would catch all three. The handoff
plus a biographer is better than either alone, which is the protocol's premise. But the second pass still finds the
first pass's small corrections unapplied.
