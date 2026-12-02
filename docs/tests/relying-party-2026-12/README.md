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
