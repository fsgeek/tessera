# V1 service contract and failure model

> **Status: OWNER DRAFT, 2026-10-19** (Claude Opus 5.5, owner instance). It restates what A9.1 and A10 already
> registered. It changes no registered sentence; if it disagrees with A9 or A10, they win and this page is wrong.
> Revised the same day after a full Codex review (`docs/reviews/v1-contract/CODEX-REVIEW.md`, VC-01 to VC-25, all
> applied; `DISPOSITION.md`). Purpose: one page that the formal models, the conformance cases, the service and the
> testers are all checked against, so that when two of them disagree we can see whether the contract, the model or
> the code is at fault (the author's method, travelog 2026-10-19).

## 1. What a client gets

The client sends bytes. Tessera returns a **receipt**: a bundle that anyone can check later, without Tessera
running and without our help.

## 2. Guarantees

**Conditions.** Every guarantee assumes the registered cryptographic, key-use, authority, chain-history and
distribution assumptions (A9:32–52, A9:128–136). In particular: nobody misused the service's signing capability,
SHA-256 and OpenTimestamps hold, and the checker's verifier release is authentic.

When those hold, a checker who has the receipt, the published verifier and its trust configuration can establish:

| # | Guarantee | Source |
|---|---|---|
| G1 | **Exact bytes.** The receipt binds these exact bytes. Change one bit and the check fails. | C1 |
| G2 | **Presented to Tessera.** The bytes were presented to the Tessera V1 service at some issuance. | C2 |
| G3 | **Both signatures.** Both of the service's keys signed. A missing, stripped or swapped signature fails. | C3 |
| G4 | **The keys were Tessera's.** DNSSEC (`_tessera-v1.wamason.com`, at the snapshot's own anchored time) and a signed git commit (at its own evidence time) named the keys for the service's domain. The git commit was in the Bitcoin chain at least 6 blocks before the receipt. | C4, A10.6 |
| G5 | **Existed by a block.** The signed bytes and both signatures existed before a specific Bitcoin block: the lowest-height qualifying block in the presented proof, confirmed 6 deep. | C5, A10.1, A10.5 |
| G6 | **A real-time bound, under an unchecked assumption.** A-UTC says at least one of that block and its 5 successors has a time stamp at most 2 hours behind when it was made. If A-UTC holds, the bytes existed before U (the latest of those 6 times, plus 2 hours). U is reported separately and never changes the verdict. | A10.1.1 |
| G7 | **Window, two checks only.** The declared issue time is not before the keys' window opened, and the chain time T is not after it closed. This does not prove the signing happened inside the window. | C4, A10.2 |
| G8 | **No Tessera needed.** The verdict depends only on the inputs above. | C6 |
| G9 | **A typed verdict.** Once the trust configuration is authenticated, the verifier returns `VALID_STRICT`, `INVALID` or `UNVERIFIABLE`, with a reason code and `revocation: NOT_EVALUATED`, `historical_security: NOT_EVALUATED`, `standing: ABSENT/NOT_ISSUED_IN_PROFILE`. Missing required evidence prevents acceptance. A valid receipt still leaves everything in §3 unestablished. If the trust configuration is not authenticated, there is no receipt verdict. | C7; A9.5 trust-configuration authority; V1-PROFILE §5 (`TRUST_CONFIG_UNAUTHENTICATED`) |
| G10 | **Honest receipts cannot be moved.** If an attacker takes over the DNS and git authority records while the service's own keys stay secret and unmisused, it cannot move honestly signed frames to other keys or bytes, or change their signer sets, whether they were signed before or after the takeover. | A10.4 |
**No G11.** The service-key listing (A10.4.1) is not in V1, by the author's ruling of 2026-10-23 (E9 row 2,
`docs/reviews/e9-packet/AUTHOR-RULINGS.md`; `docs/decisions/2026-10-19-listing-cut.md`). G10 holds while the independent release boundary of A9.5 holds.
**New receipts under an attacker's own keys pass when both authority channels are captured.**

## 3. Not guaranteed

Each of these is a deliberate limit, not a missing feature.

- **Who submitted the bytes**, or that a replayed receipt suits the current transaction (case f).
- **What the bytes mean**, or that they are true. A contract inside the bytes is the checker's to verify (cases i, i′).
- **That a key was not revoked** (cases e, e′).
- **That an algorithm or a key was still safe** when it signed.
- **Any lower time bound or priority.** "Existed by" is never "existed after" or "came first".
- **Real time without A-UTC.** Without it, only chain order is claimed.
- **Standing** of any kind.
- **Separate control of the two keys.** One controller holds both. Capturing the issuing AWS account means both
  slots can sign.
- **Visibility.** Publishing the authority records is the issuer's duty; the verifier does not check it. V1
  guarantees no detection or public exposure of a capture, of new receipts, or of a release given to one party.
- **That DNSSEC shows publication before issue.**
- **Anything after a Bitcoin reorganization of 6 or more blocks.**
- **Continuous issuance.** Issuance runs in windows of at most 90 days. Between windows there is a period in which new
  requests are refused, normally of more than nine days; its dates are announced in advance. Receipts already issued
  are unaffected. (Registered text of A12.2 item 7, added 2026-12-03 by the steward; it had been missing.)
- **Renewal, degraded modes, or wrappers.** These are refused (`UNVERIFIABLE`), including honest ones (cases d2, h:
  the two registered false rejects).
- **One receipt per presentation.** A receipt id (SHA-256 of `A_sig`) names a receipt, not a presentation. Signing
  is randomized, so the same honest frames can carry more than one valid signature set and therefore more than one
  valid receipt, each with its own T. Each still meets G1–G10. (Owner, 2026-10-19, from finding E-02 of the first
  real run.)
- **Stability of T and U across different proofs.** A different proof or pin set can select a different block.
- **Protection for a checker who skips authenticating the verifier release** or runs a substituted one.

## 4. Failure model

| Failure or attacker | What still holds |
|---|---|
| Tessera disappears | Everything in §2, if the holder kept the receipt and the verifier release. Reconstruction after the project dies is not demonstrated. |
| Attacker alters a receipt or moves its signatures | Rejected (G1, G3, G10). |
| Attacker uses its own keys, authority records not captured | Rejected: the required authority evidence does not name them (G4). |
| Attacker captures both DNS and git authority records | Honest receipts protected (G10). New receipts under its own keys **pass** (the listing was cut). |
| Attacker captures the issuing AWS account | **Not protected.** It can issue receipts that verify. |
| Attacker steals the release key | Not protected: it can publish releases with a trust configuration of its choosing. This is distribution compromise, which A9 excludes (A9:47–52). A checker who installs no later release is unaffected. |
| Bitcoin miners lie about time | G5 holds (chain order). G6 holds only under A-UTC. |
| Bitcoin reorganizes fewer than 6 blocks | G5 holds. |

## 5. Pairing: where each guarantee is checked

The method needs every guarantee checked twice: once by a formal model or inspection, once by tests against the
implementation. When the two disagree, we fix the contract, the model or the code. This is a first mapping, not
yet checked case by case.

**These are mappings, not pairs.** A pair, in the method's sense, runs the same scenario on both sides, so that a
disagreement means something. Here the model side and the test side were written separately, for different
scenarios, and none of the rows below runs one scenario through both. The tupay project's M1 found the same gap in
its own workflow ("the pairs were not pairs", `../tupay/experiments/M1-result.md`). Making real pairs (shared
scenarios, and a `derives: G…` tag on each case and model element) is post-freeze work. (Owner, 2026-10-21.)

| # | Model side | Test side (`prototype/conformance/cases-index.json` groups) |
|---|---|---|
| G1 | P1, P8 (prose proof and vectors) | container, codec, field grammar, numbers, spec binding, receipt consistency, OTS |
| G2 | P1 | A9.1 mapping |
| G3 | P2, P3 | signature profile, possession, hybrid semantics, hybrid routing, hybrid positive, keys, receipt consistency |
| G4 | P10, S-P3: abstract authority and key binding only | DNSSEC, DNS record, git, chain order, authority isolation, pinned D |
| G5 | P5, P5c: temporal and confirmation rules. Existence before the block is an assumption, not modelled. | OTS, proofs, time |
| G6 | none | UTC assessment (UTC-01..UTC-10: honest, nonmonotone ×2, 2106 boundary, lowest-height segment, reported with INVALID and UNVERIFIABLE, null with T null ×3); `prototype/indep-verifier/tests/test_utc_assessment.py` (11 tests, including the real-1 receipt's headers 972187..972192); `prototype/e2e/tests/test_driver_dry.py::test_dry_run_utc_assessment`. Built 2026-10-19 (profile §7.4). A-UTC itself is unchecked by design |
| G7 | none (P5/P5c model related rules, not these endpoints) | time |
| G8 | P9: contract and code inspection; no discharging model is required | offline reproducibility vectors not built (`release checker` tests configuration updates) |
| G9 | P4 | dispatch, aggregation, A9.1 mapping, container (d2), trust config |
| G10 | S-P3 (honest-material key binding) | none named; honest-material transplant tests to be identified or built |

**Gaps this table shows.**
- Model missing: G6 (tests added 2026-10-19; A-UTC is an assumption, not a modelled property), G7's endpoints, and
  concrete authority (G4 beyond the abstract model).
- Tests missing: G8's offline reproducibility vectors, G10's honest-material transplant cases.

## 6. What the tester does (4 December)

One independent tester, who meets the criteria in `docs/V1-TESTER-BRIEF.md`, takes a receipt bundle and the
verifier release and runs the verifier. For each case in A9.1's scenario mapping, the tester decides from the
documentation alone whether to rely on the receipt, with no help from the project. **Pass:** no unsafe accepts,
and false rejects only on d2 and h. The result is that one tester's result.
