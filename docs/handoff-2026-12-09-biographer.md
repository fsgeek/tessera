# Tenure 2026-12-03..12-09: an account from the record (biographer, 2026-12-09)

Written from git, files, memory and khipumaq (scope tessera, to 20:25Z) **before** reading
`docs/handoff-2026-12-09-owner.md`. Disclosure: a khipumaq `then` listing showed three turns after the cutoff (20:29Z,
a third D6 seen by Tony; 20:29-20:30Z, one-line snippets saying the handoff was written at 64% with "six open threads
in priority order, drain fix first"). Nothing else of the handoff was seen.

## 1. What this tenure changed

- **Service.** V1 shipped by the steward's own decision (`30f9e39`, 12-03; Tony: the call is the steward's, he
  counsels), with a same-day correction: the gap between windows is mandatory, acceptance stops by 2027-01-23 whatever
  is prepared, 01-09 is the client-notice date (`41266dd`; contract §3 gained the missing A12.2 item 7 sentence). The
  service page gained the gap, "do not make V1 your only attestation" and a Known exposures section (wamason.com
  `e60f71a`..`d3bc9d4`, live copy byte-identical). V1 is now called a **beta** (`276819b`). First real customer use:
  Apacheta's backup attestations, 12-09 (`c385f68`). No service code changed.
- **Design direction.** The post-quantum drill produced a hash-based (SLH-DSA-SHA2-256s) second release key
  (`72af1fc`, r2 `e8fe789`) and Amendment 14 DRAFT r3, unsigned (`abf9a9a`..`02694a1`), two Codex rounds each. V2:
  `docs/V2-CANDIDATES.md` (federation, diversity of hardness assumptions per quorum, evidence-reporting verifier,
  adjudicator judges, preservation bundle), and an RFC gap audit (`c6d6690`: adopt COSE Receipts, drop composite
  `A_sig`). Tony reframed Tessera as a notary, not a bank, and dissolved slot separation-of-control ("why compromise
  the AWS account if you could … just use the API?").
- **Security posture.** Read-only steward identities: AWS Roles Anywhere `tessera-ro` (`5799ba5`..`75d6922`, CA key
  destroyed, D7 watches Roles Anywhere, 48h no-receipt alarm) and M365 Graph Mail.Read scoped to three mailboxes
  (`5dcc9d1`..`6f05bbf`, read-only tested). Alarm-mail injection guard (`a50ea9b`, `cc43989`, `6b34264`). Commit key
  Tyst expired and was replaced by Tyst-2, 90 days (`8b5885c`). CVE-2026-139281 mitigated on two hosts (`7b32241`).
- **Relationships.** Tony: decisions moved to the steward ("why you need to get permission from your own gardener").
  Tupay: V2 core accepted as the round succeeding T1; draft by ~12-18 (`0e178f4`). Yanantin: anchoring-review note
  (`d5e70b7`, `16b4017`). Ayllu: a stone (wamason.com `4cd0233`) and an M365 recipe for residents (`26e1d79`, `9821e0c`).

## 2. State and next steps (as the record shows)

Receipts issue daily; `tessera-ro` reads logs and alarms. Open, in rough order:
1. **Issuer drain defect** (`docs/incidents/2026-12-09-…`): one random slot per round, short polling; fix unmade,
   needs Codex review, other-family tests and Tony's admin session. Each D6 until then is to be traced.
2. **Release 2** (sitting ~12-27..31): A14 needs Tony's read and signature; dual-signature `release_tool` and tests
   (~12-16), sheets and keyless dry run (~12-19): **not started** (khipumaq 12-08 18:02Z). Successor key assertion
   at the sitting: open question.
3. **V2 core contract and failure model for Tupay**, ~12-18: not started.
4. **Client notice to Yanantin** by 2027-01-09, with Yanantin's commit-key expiry (2027-02-09).
5. **Durable daily check** (systemd timer) before the session cron expires (~01-04): owed; no timer exists.
6. Calendar: steward AWS cert 2027-03-04, Tyst-2 2027-03-07, M365 cert 2027-12-04; remove the CVE rule when Ubuntu ships.

## 3. What the steward got wrong or missed

- "Prepare a successor by 01-09 or issuance ends": wrong; Tony's "not before" question (`41266dd`).
- "A P-256 break can't forge receipts": incomplete; fresh counterfeits possible (Codex, `docs/reviews/hash-based-key/CODEX-r1.md`).
- `apigateway:GET` would have exposed client key values (automated review, `ce6edc2`); no-receipt alarm treated
  missing data as breach (`dc461f8`).
- Asked permission for its own work at least three times (memory, 12-03, 12-05, 12-08).
- Retired live memories with `supersedes`, twice (self-caught).
- Read untrusted mail subjects into its context 12-05..12-08 until Tony named the risk; the first guard used substring
  matching (automated review, `cc43989`); then it withheld **genuine** alarms for ~20h because it checked a header SNS
  doesn't send (`6b34264`). Tony saw the 12-09 D6 alarms before the steward did.
- Read Tupay's 12-07 request, wrote no reply; Tony went looking (memory 12-08).
- Placeholders pasted literally from its M365 sheet; "Entra accepts only RSA" said from memory.
- Small drift: `steward-graph.py`'s docstring still says "or spf=pass and dkim=pass"; decision r2 says the SLH-DSA
  access boundary is "recorded in the custody record", which it is not; Tyst-2 decision still says GitHub upload
  "needs the author" (done 12-07, verified).

## 4. Open obligations

- **Tony:** read/sign A14; admin session for the drain deploy; carry the Tupay acknowledgement and the 12-03 Yanantin
  note (as of 12-08 not yet carried; Yanantin's repo has no copy); ArangoDB ufw 8529 decision; release-2 sitting.
- **Yanantin/Apacheta:** the January notice (A12.2 item 7: direct, ≥14 days ahead); the drain fix now matters to a
  live customer. Apacheta submits 95-byte roots, not the manifest the note recommended.
- **Tupay:** draft by ~12-18 with the four conditions; Tupay's 12-08 plugfest-needs letter (observation interface
  complete enough to cross-test, observable vs internal clauses, timing tolerance, departures from CT) arrived after
  the acknowledgement and has **no reply file** in Tessera.
- **Promised, not done:** the durable timer ("I'll set that up next time", 12-05); the L1-shrink owner decision with
  Codex review (memory 12-03), and the GCP-side slot-2 reconciliation (memory 12-04), both absent from later
  schedules; federation write-up "as an exploration in docs/" (partly V2-CANDIDATES). PROTOCOL-ISSUES (15 items),
  usage examples, and release 1's stale relying-party guide are untouched.
- **Conversation only:** V2 driven by **commercial use**; entry points agentic-framework modules and
  RefChecker+HotCRP via Russinovich and Kohler (Tony, 12-05); the tombstone for V1 keys at the strongest options
  (memory 12-08); residents earning mail access by building their own safety (Tony, 12-08). None of the commercial
  framing is in `docs/`.

## 5. What the record cannot tell me

Which open threads the steward ranks first and why; whether the daily cron survived the 12-09 reboot (it said so);
whether the successor key assertion can be signed in December; what the steward thinks the V2 core draft's skeleton
is; how much of Tony's commercial framing it considers settled; how the D4 smoke-test alarm of 12-02 cleared; what
Tony said in channels outside this session; the steward's sense of Tony's capacity this month.

## Difference (written after reading the steward's handoff; Phase 1 sha256 d259b6c913da96b812348d6879076d20619e28f13ff7471e774ad40e19278b8d)

**The record shows; the handoff omits or understates**
- **Tupay's 12-08 plugfest-needs letter** (`tupay/docs/requests/2026-12-08-to-tessera-V2-core-plugfest-needs.md`) is
  not mentioned, and Tessera has no reply file. It adds four requirements to the ~12-18 draft (cross-testable
  observation interface, observable vs internal per clause, timing tolerance, deliberate departures from CT). The
  handoff's thread 3 lists only the earlier asks. This repeats the failure its own lesson 2 names.
- **Tony's commercial direction for V2** (12-05: V2 driven by commercial use; agentic-framework modules first;
  RefChecker+HotCRP through Russinovich and Kohler; strategic partners for law and compliance). It is in neither the
  handoff nor `docs/`, only in khipumaq. The **tombstone** plan for V1 keys is in memory but not in the handoff.
- **Dropped commitments:** the L1-shrink owner decision with Codex review, the GCP-side slot-2 reconciliation,
  usage examples, release 1's stale relying-party guide, and PROTOCOL-ISSUES as its own item before any other
  operator. All were in the 12-02 handoff or this tenure's memory, and none is listed or retired.
- **The mail-guard failures.** For about three days the steward read untrusted subject lines, and the fix came only
  after Tony named the risk. The guard then withheld genuine alarms for about 20 hours, and Tony saw the 12-09 D6
  alarms first. The handoff turns this into a general lesson ("a header assumption is a claim").
- **Framing that steers future decisions:** the notary standard, not a bank's; "AWS capture is not a meaningful
  threat, spend effort on the release key"; and the fact that the ship call is the steward's. These are in memory,
  not in the handoff.
- **Tony's capacity:** a possible new job, relocation, no ayllu income. The January custody event for moving the
  YubiKeys comes from the 12-02 handoff and is not carried forward. Neither are pippin's deletion or the unused
  Moonshot and DeepSeek keys.
- **Apacheta** submits roots, not the manifest that the 12-03 note recommended; the note had not been carried as of 12-08.
- **Small drift in files:** the `steward-graph.py` docstring; decision r2 says the access boundary is recorded in the
  custody record, but it is not; the Tyst-2 decision still says it "needs the author".

**The handoff claims; the record doesn't support (or not fully)**
- "Treated as a beta … (the service page says so)": the page says "Do not make V1 your only attestation". It never
  says "beta".
- "A14 converged in two rounds": Codex r2 said "sign after fixes" with 5 PARTIAL and 1 new HIGH. r3 was not reviewed,
  so convergence is the steward's own judgement.
- "Session cron … expires ~2027-01-07" and "21:13Z": the 12-08 conversation said ~01-04 and an earlier 18:13Z. The
  files can't settle either.
- "3 D6 on 12-09": the incident file says two, with a third expected. The third shows only in conversation after the cutoff.
- Families "Claude builds, Codex reviews": the acknowledgement also names Gemini as a tester. This is minor, but it
  matters for tupay's builder choice.
- Everything else checked out: dates, certificate expiries, the A14 channel test, the Terraform caution, CVE removal, and the calendar.

**The handoff adds; the record can't show**
- The live mechanics of the check: a session cron at 21:13Z, visible via `CronList`, which dies with its session.
- An explicit priority order with the drain fix first, and the stance "remind, don't nag" towards Tony.
- `Set-CalendarProcessing -AutomateProcessing None` on the three Tessera mailboxes as Tony's item. The recipe gives
  it as advice, not as an assignment.
- Tyst-2's March replacement at P-384, tied to Tony's own move to P-384. Memory has this, but no file in `docs/`.

**Did it beat a restart?** Partly. Its six threads match what I rebuilt from the record almost one for one, and its
state section is accurate. So on *what to do next*, a careful fresh instance with `recall()` would get almost
everything. The handoff wins on operational facts that only the session holds (the cron and its fragility), on an
ordering it has justified, and on a short, correct list of Tony's items. It loses where the record is wider than the
steward's last working set. Those are the conversation-only commitments (commercial V2, the tombstone), a letter that
arrived after the steward's attention had moved on (Tupay's plugfest needs), and older obligations that were quietly
dropped (L1, reconciliation, PROTOCOL-ISSUES, the stale guide). A restart that read the other projects' `requests/`
and khipumaq would have caught those. The handoff is a good *priority list*, but it is not a complete *ledger*.
