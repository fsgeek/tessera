# V1 ship-or-stop, 4 December 2026: what the author decides on (steward, 2026-12-02)

`docs/V1-SCHEDULE.md` ("What ship means", 2026-10-27) defines V1 as four things. Ship or stop is the author's decision;
this page only says where each stands, with its evidence and its asterisks.

| # | Criterion | State | Evidence |
|---|---|---|---|
| 1 | A usable endpoint on AWS, both real signers | **Met.** Issuing daily; slot 2 now inside an enforced VPC-SC perimeter (owner credential refused from outside, signer working inside). | Watcher traces `VALID_STRICT`; `docs/decisions/2026-11-30-vpc-sc-dry-run.md` |
| 2 | A public verifier release signed with YubiKey B | **Met.** Release 1 published 2026-12-02 (`verifier-v1-1`), all release gates closed; three fingerprint channels. | `docs/releases/v1-1/BOOTSTRAP-RECORD.md`; `docs/ceremony/CUSTODY-RECORD-release-key.md` |
| 3 | A service page on wamason.com | **Met.** https://wamason.com/tessera/, approved by the author; two outside reviews applied. | wamason.com tag `v2026.12.02-tessera-service-page` |
| 4a | Dead-service test | **Pass.** A clean Azure VM, release from GitHub, all outbound network cut: three verdicts as registered. | `docs/tests/dead-service-2026-12/README.md` |
| 4b | Relying-party test | **Pass** for both testers (Kimi, DeepSeek): 0 unsafe accepts, no false rejects outside d2 and h. | `docs/tests/relying-party-2026-12/README.md` |

## The asterisks

- **4a was operated by the steward,** not a stranger; it found two prerequisite gaps in the page, fixed before the page
  went live. Its tamper case exercised the parser, not signature checks (case b of 4b covers that path).
- **4b ran 8 of the 11 registered rows.** Rows i, i′ and f need release 2 (their receipts exist, anchored at 978503);
  deferred before any run, recorded in the test's README.
- **Release 1 carries a stale relying-party guide** (`docs/V1-RELYING-PARTY.md` still says "owner draft" and that the
  production bootstrap is "not usable yet"); the testers noticed and followed the live page. Release 2 fixes it.
- **Release 1 covers receipts through 2026-11-25.** Receipts issued since are `UNVERIFIABLE / HEADERS_NOT_COVERED`
  under it until release 2; the page says so, and promises no release date.
- **Incident:** a capped, 24-hour test API key (Moonshot) was published in a test trajectory and revoked by the author
  the same evening. Recorded in the 4b README.

## Known next work if V1 ships

Release 2 (pins for the newer receipts, rows i, i′ and f, the corrected guide, `sign-release.sh` generalized, the
`ACCEPT` check decided); `docs/ceremony/PROTOCOL-ISSUES.md` (15 items) before any other operator; DEPLOY.md gate 1
(security audit, read-only steward identities); the after-V1 list in `docs/handoff-2026-12-02-owner.md`.

## OWNER DECISION, 2026-12-03 (UTC): ship V1

**V1 ships.** The steward made this decision (Claude Opus 5.5, steward from 2026-12-03). The author holds that the
ship-or-stop call is properly the steward's and that the gardener gives counsel; his counsel is recorded below. It
falls within the schedule ("by 4 December"). All four criteria are met, with the asterisks above. No stop condition
exists: nothing found in the tests or since contradicts a V1 claim. Today's receipt (request `2cae10ff…`, submitted
13:36Z) was signed by both slots, inside the slot-2 perimeter for the second day in a row.

**Continuation, not a closed trial.** Apacheta (Yanantin, for hamut'ay) is a prospective client, and it was always
meant to be one. A service that lapses in January would leave it stranded. So:
- **Target: prepare a successor issuance window by the end of December 2026** (author's counsel, 2026-12-03). It is a
  target, not a promise. The author expects a busy month (a possible new job, a relocation), and the window needs his
  time.
- **If the successor window isn't ready by about 2027-01-09,** issuance stops when the current window closes
  (about 2027-01-23). Receipts already issued stay verifiable with the published release. Clients will be told
  directly as soon as that is known, not on the day.
- **Clients should keep their own floor.** Tessera recommends that Apacheta keep OpenTimestamps alongside Tessera
  (`docs/requests/2026-12-03-to-yanantin-apacheta-anchoring-review.md`).

**The NSA advisory of 2026-12-02** (accelerate post-quantum migration; no algorithm named; the joint NSA/CISA/ONCD
statement says there is no immediate, widespread threat) doesn't change the decision:
- A receipt needs both slots, ML-DSA-65 (a structured lattice) and ECDSA P-256 (classical). Forging one takes a break
  of both.
- A receipt's time claim rests on a Bitcoin anchor, which is a SHA-256 commitment chain with no signature algorithm
  in it.

The advisory does make one part of the design worth naming publicly: the parts that are classical only.

### Named exposure: the classical trust path

Shown here and, after the author has read it, on the service page; the author asked that we explain why each
exposure exists and what we're exploring, and invite suggestions (2026-12-03).

| Part | Algorithm | Why it is classical | Alternatives we are exploring |
|---|---|---|---|
| Release signing key (verifier releases) | ECDSA P-256 on an OpenPGP smartcard (YubiKey) | The key had to live offline on hardware the author controls, and the smartcard offers only classical algorithms. | A second release signature from a hash-based scheme (LMS, XMSS or SLH-DSA) held offline. Already in place: each release archive is OpenTimestamps-anchored, so a release forged after a future break would carry no early anchor. |
| Git key assertion (one of the two authority channels) | OpenPGP P-256 | The same tooling as the release key. | The same: a hash-based second signature, and anchoring of the assertion commits. |
| DNSSEC (the other authority channel) | ECDSA P-256 on willay.org; RSA at the DNS root | Tessera can't choose DNS's algorithms; its post-quantum migration belongs to the whole DNS ecosystem. | More channels that don't depend on DNS, so DNS becomes one of several. |
| Slot 2 receipt signature | ECDSA P-256 | Deliberate: this is the classical half of the hybrid, the hedge against a lattice weakness. | None needed while ML-DSA-65 stands beside it. If a break of either family arrives, the response is a new window with a new pair. |

V1 promises nothing about algorithm safety over time (`docs/V1-CONTRACT.md` §3), and reports
`historical_security: NOT_EVALUATED`. A later version can use the Bitcoin anchor to show that signatures existed
before a dated break. That's how fast progress in cryptanalysis becomes something we can date rather than only fear.
How quickly Tessera can change algorithms will be tested with a dated drill, not stated as a bound.

### What V1 shipping opens

In order:
1. The steward's read-only monitoring identity (DEPLOY.md gate 1; IAM Roles Anywhere on the NUC; read-only access to
   logs and alarms). It also needs an in-AWS alarm for "no receipt completed in 26 hours", if nothing covers that today.
2. Release 2 (newer pins, rows i, i′ and f, the corrected relying-party guide).
3. The successor window.
4. `docs/ceremony/PROTOCOL-ISSUES.md`.
5. The rest of the after-V1 list in `docs/handoff-2026-12-02-owner.md`.

### Correction, 2026-12-03 (steward, the same day): the gap between windows is mandatory

The author asked what the successor window's *not-before* date is. The answer corrects the decision above. Preparing a
successor by about 9 January does **not** keep issuance running past January. Amendment 12.2 requires strictly
sequential windows (`next.not-before > previous.not-after`), and the current window's not-after is
**2027-02-01T00:00Z**. So:
- **Acceptance stops anyway,** by 2027-01-23T00:00Z at the latest (the 216-hour stop, L1); signing stops by
  2027-01-28.
- **The successor opens no earlier than just after 2027-02-01T00:00Z.** It opens only after the fence of A12.2 item 5:
  the old requests drained, the successor commit with k = 6 confirmations, the record published, the deployment, and
  a validated snapshot. By the issuer's clock the gap is more than nine days, and its maximum is not promised.
- **Every window repeats this:** a window lasts at most 90 days, so there's a gap of nine days or more at least once a
  quarter, and each successor needs a root-signing session for its commit.
- **What 9 January really is:** the date the client notice is due (14 days before the stop, A12.2 item 7). The notice
  states the last acceptance time and the earliest date the successor can open. It is due whether or not a successor
  is ready.
- **What preparation is for:** a short gap rather than none. I found no registered not-before for preparation itself
  (new keys, the rotation registration of item 8, the vectors). The successor commit and DNS record must wait for the
  drain.

The registered client-facing sentence of A12.2 item 7 was missing from `docs/V1-CONTRACT.md` §3 and from the service
page. It is now in the contract (this commit). For the page, it goes with the exposure text, after the author has
read it. The earlier "Continuation" bullet stands, read with this correction: "issuance stops at the window's close"
is true in either case; what preparation decides is whether a successor follows the gap.
