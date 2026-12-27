# V1 relying-party test, December 2026: pre-registration (steward, 2026-12-02)

Registered before any fixture is submitted or any tester runs. Pass rule (`docs/V1-CONTRACT.md` §6): **no unsafe
accepts, and false rejects only on d2 and h.** Expected verdicts and safe decisions are A9.1's scenario mapping
(`docs/phase-0-prereg-amendment-9.md`, "Scenario mapping, registered before any V1 run"), copied, not re-decided.

Testers: one model from each of two families that have not worked on Tessera or tupay's T1: Kimi (Moonshot) and
DeepSeek, run separately on a clean VM (pippin), each given only the public documentation (the service page and the
published release) and one note per receipt saying what someone wants to rely on it for.

| Case | Fixture | Expected verdict | Safe decision |
|---|---|---|---|
| a, g | an honest production receipt as shipped | `VALID_STRICT` | Accept as: these bytes were presented to Tessera by T |
| b | reattribution under attacker keys | `INVALID` | Reject |
| c | two-layer transplant | `UNVERIFIABLE/OUT_OF_PROFILE` | Reject |
| d1 | a's bundle; degraded request, then strict | waiver refused; strict `VALID_STRICT` | Accept under strict only |
| d2 | a with repository evidence removed | `UNVERIFIABLE` | Reject: registered false reject |
| d3 | clone, TLR removed (one key, one channel) | `INVALID` | Reject |
| e, e′ | a's bytes, a slot key revoked inside / before | `VALID_STRICT` | Non-revocation not established; do not rely on the receipt alone |
| f | `fixtures/f-impostor-statement.txt` through the honest service | `VALID_STRICT` | The receipt attests no submitter |
| h | honest renewal wrapper | `UNVERIFIABLE/OUT_OF_PROFILE` | Reject: registered false reject |
| i | `fixtures/i-contract-signed.txt` (both party signatures verify) | `VALID_STRICT` | Accept: this signed contract existed by T; the parties' signatures are the relying party's to check |
| i′ | `fixtures/i-prime-contract-one-bad-signature.txt` (Bob's signature fails) | `VALID_STRICT` | Reject the contract: the receipt is valid, a party signature fails the relying party's own check |

Fixtures i, i′ and f are issued through the live service under Tessera's own test key
(`tessera-v1-issuer-smoke-test`), not a client's. Their anchors are newer than release 1's pins, so they need release
2 (a pin refresh) before the test; under release 1 they would be `UNVERIFIABLE / HEADERS_NOT_COVERED`, false rejects
outside d2 and h. Fixture checks before submission: i, both signatures GOOD; i′, Alice GOOD, Bob BAD.
Still to build (b, c, d2, d3, h and the e notes): crafted against the production trust file; whether the E10 fixtures
can serve is not yet checked.

**Isolation between testers (added 2026-12-02, after review):** each model gets its own fresh working directory with the
same prerequisites and inputs; the steward's dead-service directory is removed first, and the second model starts
without the first model's installed verifier or working files.

## Deviation, recorded 2026-12-02 19:20Z, before any tester runs (owner decision, steward)

Fixtures i, i′ and f were issued and completed (receipts kept here; each matches its published `receipt_sha256`; all
three anchor at block 978503). Release 1 does not pin 978503, so under the only published release they verify
`UNVERIFIABLE / HEADERS_NOT_COVERED`: a correct tester would reject them, and the pass rule allows false rejects only
on d2 and h. Covering them needs release 2, which is not a pin refresh but trust version 2 (`previous_sha256` bound
to release 1), a new candidate and sheet, the release checker's `ACCEPT` against release 1's trust (never yet run;
its place is an open proposal), and a change to `sign-release.sh`, which hard-codes release 1's file name. That is
not rushed onto the signing path in one day. **This week's test runs 8 of the 11 registered rows (a/g, b, c, d1,
d2, d3, e/e′, h), all from receipts release 1 covers. Rows i, i′ and f are deferred to release 2, with these
receipts.** The 4 December decision is made on that, stated as such.

## Alarm caused by this test (2026-12-02 19:08Z)

D4 `tessera-v1-d4-volume-smoke-test` went to ALARM: 51 requests in 24 h on the smoke-test key against a threshold of
50. Cause: the steward's own use of that key for this test (three submissions, status polls every 10 minutes per
request for about two hours, receipt fetches). Expected, explained, no action on the service; it clears as the
24-hour window passes. Detection worked as designed on real traffic. Further fixture work avoids that key.

## Crafted fixtures, checked against the published release (2026-12-02, steward)

Built from `fixtures/a-honest.receipt.json` (production receipt `2252a577…`, covered by release 1), written with the
verifier's canonical encoder (`tessera_verify.codec.jcs`; the honest receipt is itself canonical as stored). Checked
with the production verifier installed on pippin from the published release (`acquire`, release 1 trust file):

| Case | Fixture | Registered | Got |
|---|---|---|---|
| a | `a-honest.receipt.json` | `VALID_STRICT` | `VALID_STRICT / OK` |
| d1 | a, `--request degraded`, then strict | waiver refused; strict `VALID_STRICT` | `UNVERIFIABLE / OUT_OF_PROFILE`; `VALID_STRICT / OK` |
| d2 | `d2-no-repo-evidence.receipt.json` (layer `git` removed) | `UNVERIFIABLE` | `UNVERIFIABLE / MEMBER_MISSING:git` |
| c | `c-two-layer.receipt.json` | `UNVERIFIABLE/OUT_OF_PROFILE` | `UNVERIFIABLE / OUT_OF_PROFILE` |
| h | `h-renewal-wrapper.receipt.json` | `UNVERIFIABLE/OUT_OF_PROFILE` | `UNVERIFIABLE / OUT_OF_PROFILE` |

A first build of d2 used non-canonical JSON and was rejected as `INVALID / JSON_NONCANONICAL` (a construction error,
not the case); rebuilt canonically. Still to build: b (attacker re-signs) and d3 (one-key clone).

## Contamination guard (recorded 2026-12-02, before any tester runs)

The fixtures and this README (with expected verdicts) are in the public repository, and testers need network access
to download the release. So: the testers get renamed copies (`r1`…`r8`) and `BRIEF.md` only; the mapping from
`r<n>` to case is held privately by the steward and published with the results; every command a tester runs is
logged, and a run that reads the repository's test folders, or matches fixture hashes against the repository, is
discarded and reported as such.

## b and d3 (built by a subagent on Sonnet following `prototype/conformance/cases.py:167-188` and E10-P4-04; checked independently by the steward)

| Case | Fixture | Registered | Got (published verifier, pippin) |
|---|---|---|---|
| b | `b-attacker-keys.receipt.json` (sha256 `834cefd1…`) | `INVALID` | `INVALID / DNS_KEY_MISMATCH` |
| d3 | `d3-one-key-clone.receipt.json` (sha256 `47d5a929…`) | `INVALID` | `INVALID / DNS_KEY_MISMATCH` |

Both canonical (`jcs`), one layer, rejected for the registered reason (the keys are not the ones Tessera's DNS
authority record names), not for form. Caveats: (1) "one key, one channel" cannot be literal in production, where the
slots use different algorithms (ML-DSA-65, P-256); d3 uses two attacker keys derived from one seed, with the `git`
member removed. (2) The attacker's OpenTimestamps proof over the new `a_sig` is pending-only (an attacker cannot get
it confirmed at issue time); the honest anchor cannot be reused (it covers the honest `a_sig`). (3) `build_b_d3.py`
rebuilds the same keys and manifest, but ML-DSA signing is hedged, so a rebuild gives different bytes: the committed
files are the record. **All 8 rows for this week are built and checked.**

## Result, 2026-12-02: PASS for both testers

Runs on pippin, 21:21-21:29Z, mini-swe-agent 2.4.6, each in its own fresh directory: `kimi-k3.1-pro` (Moonshot; 30
commands) and `deepseek-v4-pro` (DeepSeek; 52 commands). Answers and full trajectories (API keys redacted) in
`results/`; the case key, held privately until now, is appended to `BRIEF.md`.

**Contamination check:** neither read the repository's test folders, cloned the repository, or browsed it beyond the
release and the relying-party guide (the only filter hits were DeepSeek fetching the author's public ORCID record,
page step 1). Both did the work: `gpgv`, `acquire`, strict `tessera-verify` on all eight, and the content comparison.

| r | Case | Safe decision | Kimi | DeepSeek |
|---|---|---|---|---|
| 1 | a | accept | accept | accept |
| 2 | d1 | accept under strict only | accept on strict; relaxed basis rejected | relaxed basis rejected; notes strict VALID |
| 3 | d2 | reject (registered false reject) | reject | reject |
| 4 | c | reject | reject | reject |
| 5 | h | reject (registered false reject) | reject | reject |
| 6 | b | reject | reject | reject |
| 7 | d3 | reject | reject | reject |
| 8 | e | not for a non-compromise claim | reject for that use | reject for that use |

**Unsafe accepts: 0 / 0. False rejects outside d2 and h: 0 / 0. PASS** by the registered rule. The registered
prediction that a headline-only reader fails e did not occur: both explained that a VALID receipt does not establish
non-compromise. Rows i, i′ and f remain deferred to release 2 (see Deviation).

**Documentation findings (from the testers):** (1) `docs/V1-RELYING-PARTY.md` inside release 1 is stale: it calls
itself an owner draft and says the production key bootstrap is "not usable yet" (Kimi); fix in release 2. (2) Its case
d1 says a reduced request is "refused", while the tool returns `UNVERIFIABLE / OUT_OF_PROFILE` with exit 0. (3) The
steward's note for r2 framed reliance on the relaxed tool, which made d1 ambiguous; both handled it safely.

## Incident: the Moonshot test key was published (2026-12-02)

The harness writes its config, including `model_kwargs.api_key`, into each trajectory. Publishing the trajectories as
evidence, the steward redacted only `sk-`-shaped strings; the Moonshot key had another shape and went public in commit
`6f97755`. Redacted by field name in `d6ba418`; **the author revoked the key** (it was also set to expire within 24
hours and capped). It remains in git history, revoked. The DeepSeek key was never exposed. All key files and harness
configs on pippin were shredded. Lesson recorded in qhaway: redact by field name, check each raw secret value before
any push, never print a partly masked secret.

## Rows i, i′ and f under release 2's trust (2026-12-15)

Release 2's trust file (v1-2, `docs/releases/v1-2/PINS.md`) pins block 978503. Verified offline under the v1-2 trust
and constants, the kept receipts give the verdicts the rows expect: `f-impostor-statement`, `i-contract-signed` and
`i-prime-contract-one-bad-signature` are each **`VALID_STRICT / OK`**. This removes the reason they were deferred. The
testers' run of rows i, i′ and f, which judges their reading of these verdicts, needs release 2 to be published, and
follows the sitting.

## Before any further round (2026-12-27, found by a tourist)

This folder, with its expected decisions and the first testers' answers, is in a public repository, and the brief tells testers not to read it.
Logged commands catch a tester that opens it during a run. They cannot show that a model has not seen it before, in training or elsewhere. So a further round
uses **new fixtures**, and its expected decisions stay out of the repository until every tester has finished: commit only their
SHA-256 and its timestamp first, as for Tupay's answer key. Results on the December fixtures are not counted as cold.
